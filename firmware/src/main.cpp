/**
 * EspTicino v2 - BTicino MyHome SCS Hardware RMT Transceiver Firmware
 * Target: Integrated ESP32-S3-WROOM-1-N8R2 on Isolated USB-C Bridge v2
 *
 * Pinout (aligned with EspTicino/main.py & pcb/index.tsx):
 *   GPIO1  (Pin 39) : SCS_TX   (Output -> ISO7731 INA -> AC-coupled CJ2310 MOSFET)
 *   GPIO2  (Pin 38) : VREF_PWM (100 kHz PWM -> ISO7731 INB -> RC filter -> TLV3201 IN-)
 *   GPIO38 (Pin 31) : SCS_RX   (Input  <- ISO7731 OUTC <- TLV3201; Idle=HIGH, Pulse=LOW)
 *   GPIO21 (Pin 23) : LED_RX   (Green activity LED)
 *   GPIO47 (Pin 24) : LED_TX   (Red activity LED)
 *   GPIO19 / GPIO20 : Native USB Serial/JTAG (D- / D+ directly to USB-C -> /dev/ttyACM0)
 *
 * USB Serial Protocol (Native USB CDC to enderhub Linux server):
 *   TX frame from server : "W:A83200120121A3\n"  (hex bytes of SCS telegram)
 *   Set Vref threshold   : "T:2500\n"            (millivolts 400..3100, default 2500 mV)
 *   Self-echo reporting  : "E:0\n" / "E:1\n"     (0=pause RX during TX, 1=keep RX active to see own echo on R:...)
 *   Ping / Version       : "V\n"                 -> "OK:ESPTICINO_S3_RMT_V2:VREF=...\n"
 *   RX frame to server   : "R:A83200120121A3\n"
 */

#include <Arduino.h>
#include "driver/rmt.h"

static constexpr gpio_num_t PIN_SCS_TX   = GPIO_NUM_1;
static constexpr int        PIN_VREF_PWM = 2;
static constexpr gpio_num_t PIN_SCS_RX   = GPIO_NUM_38;
static constexpr int        PIN_LED_RX   = 21;
static constexpr int        PIN_LED_TX   = 47;

// ESP32-S3 RMT architecture: Channels 0..3 are TX-only, Channels 4..7 are RX-only!
static constexpr rmt_channel_t RMT_TX_CH = RMT_CHANNEL_0;
static constexpr rmt_channel_t RMT_RX_CH = RMT_CHANNEL_4;

// BTicino SCS physical timing (9600 bps RZ: 104 us bit period, 34 us dominant LOW pulse)
static constexpr uint32_t SCS_BIT_US        = 104;
static constexpr uint32_t SCS_PULSE_US      = 34;
static constexpr uint32_t SCS_IDLE_US       = SCS_BIT_US - SCS_PULSE_US; // 70 us
// Must exceed worst-case intra-byte idle (0xFF = start '0' + 8x '1' + stop '1' = 1006 us)
static constexpr uint32_t SCS_IDLE_THRESH   = 1500; // >14 bit times = end of telegram

// PWM Vref settings (100 kHz, 9-bit resolution on 80 MHz APB -> 0..511 maps to 0..3300 mV)
// Note: 80 MHz / 100 kHz = 800 steps -> max clean resolution at 100 kHz is 9-bit (512 steps, ~6.4 mV/step)
static constexpr int      PWM_CHANNEL       = 0;
static constexpr int      PWM_FREQ_HZ       = 100000;
static constexpr int      PWM_RES_BITS      = 9;
static constexpr uint32_t PWM_MAX_DUTY      = (1UL << PWM_RES_BITS) - 1;
// v2 MB10S bridge (~1.2V drop) + 11.5k:1.5k divider -> ~2.98V idle, ~2.05V pulse -> 2500 mV midpoint
static uint16_t           currentVrefMv     = 2500;
static bool               reportTxEcho      = false;

static RingbufHandle_t rxRingbuf = nullptr;

void setComparatorThresholdMv(uint16_t mv) {
    if (mv < 400) mv = 400;
    if (mv > 3100) mv = 3100;
    currentVrefMv = mv;
    uint32_t duty = (static_cast<uint32_t>(mv) * PWM_MAX_DUTY) / 3300UL;
    ledcWrite(PWM_CHANNEL, duty);
}

void setupRmt() {
    // Configure RMT TX on Channel 0 (1 tick = 1 us using APB 80 MHz / 80)
    rmt_config_t tx_cfg = RMT_DEFAULT_CONFIG_TX(PIN_SCS_TX, RMT_TX_CH);
    tx_cfg.clk_div = 80;
    tx_cfg.mem_block_num = 2; // 96 symbols on ESP32-S3 -> handles long frames smoothly
    tx_cfg.tx_config.idle_level = RMT_IDLE_LEVEL_LOW;
    tx_cfg.tx_config.idle_output_en = true;
    rmt_config(&tx_cfg);
    rmt_driver_install(RMT_TX_CH, 0, 0);

    // Configure RMT RX on Channel 4 (ESP32-S3 RX-only bank; bus idle=HIGH, pulse=LOW)
    rmt_config_t rx_cfg = RMT_DEFAULT_CONFIG_RX(PIN_SCS_RX, RMT_RX_CH);
    rx_cfg.clk_div = 80;
    rx_cfg.mem_block_num = 2;
    rx_cfg.rx_config.filter_en = true;
    rx_cfg.rx_config.filter_ticks_thresh = 250; // ~3.1 us hardware glitch filter @ 80 MHz APB
    rx_cfg.rx_config.idle_threshold = SCS_IDLE_THRESH;
    rmt_config(&rx_cfg);
    rmt_driver_install(RMT_RX_CH, 4096, 0);
    rmt_get_ringbuf_handle(RMT_RX_CH, &rxRingbuf);
    rmt_rx_start(RMT_RX_CH, true);
}

// Encode one SCS byte (1 start bit '0' + 8 data bits LSB-first + 1 stop bit '1') into RMT items
size_t encodeScsByte(uint8_t b, rmt_item32_t *items) {
    size_t idx = 0;
    // Start bit = '0' (34 us HIGH on GPIO1 -> MOSFET ON -> bus pulled LOW, then 70 us LOW)
    items[idx].level0 = 1;
    items[idx].duration0 = SCS_PULSE_US;
    items[idx].level1 = 0;
    items[idx].duration1 = SCS_IDLE_US;
    idx++;

    for (int bit = 0; bit < 8; bit++) {
        bool val = (b >> bit) & 0x01;
        if (!val) {
            // Dominant '0' bit -> 34 us pulse
            items[idx].level0 = 1;
            items[idx].duration0 = SCS_PULSE_US;
            items[idx].level1 = 0;
            items[idx].duration1 = SCS_IDLE_US;
            idx++;
        } else {
            // Recessive '1' bit -> append 104 us idle to previous item
            items[idx - 1].duration1 += SCS_BIT_US;
        }
    }
    // Stop bit = '1' -> append 104 us idle
    items[idx - 1].duration1 += SCS_BIT_US;
    return idx;
}

bool sendScsTelegram(const uint8_t *data, size_t len) {
    if (len == 0 || len > 32) return false;
    // Basic CSMA carrier sense: ensure bus RX is idle HIGH for at least 1.5 ms
    uint32_t t0 = micros();
    while (micros() - t0 < SCS_IDLE_THRESH) {
        if (gpio_get_level(PIN_SCS_RX) == 0) return false;
    }

    rmt_item32_t items[32 * 10];
    size_t totalItems = 0;
    for (size_t i = 0; i < len; i++) {
        totalItems += encodeScsByte(data[i], &items[totalItems]);
    }

    digitalWrite(PIN_LED_TX, HIGH);
    if (!reportTxEcho) {
        // Hardware-pause RX during own TX so we suppress self-echo without missing fast 0xA5 ACKs
        rmt_rx_stop(RMT_RX_CH);
    }
    esp_err_t err = rmt_write_items(RMT_TX_CH, items, totalItems, true);
    if (!reportTxEcho) {
        delayMicroseconds(100); // wait for final bus rising edge to settle
        rmt_rx_start(RMT_RX_CH, true);
    }
    digitalWrite(PIN_LED_TX, LOW);
    return (err == ESP_OK);
}

// Decode RMT pulse train back into SCS bytes
size_t decodeRmtTelegram(const rmt_item32_t *items, size_t numItems, uint8_t *outBytes, size_t maxBytes) {
    uint32_t pulseStarts[320];
    size_t pulseCount = 0;
    uint32_t t = 0;

    for (size_t i = 0; i < numItems && pulseCount < 320; i++) {
        if (items[i].level0 == 0 && items[i].duration0 >= 15 && items[i].duration0 <= 70) {
            pulseStarts[pulseCount++] = t;
        }
        t += items[i].duration0;
        if (items[i].level1 == 0 && items[i].duration1 >= 15 && items[i].duration1 <= 70) {
            pulseStarts[pulseCount++] = t;
        }
        t += items[i].duration1;
    }

    size_t byteIdx = 0;
    size_t p = 0;
    while (p < pulseCount && byteIdx < maxBytes) {
        uint32_t tStart = pulseStarts[p++]; // Start bit ('0') timestamp
        uint8_t val = 0xFF;                 // Default all '1's (recessive)

        while (p < pulseCount) {
            uint32_t dt = pulseStarts[p] - tStart;
            int bitPos = static_cast<int>((dt + (SCS_BIT_US / 2)) / SCS_BIT_US);
            if (bitPos >= 1 && bitPos <= 8) {
                val &= ~(1U << (bitPos - 1)); // Dominant pulse clears bit to '0'
                p++;
            } else if (bitPos == 9) {
                p++; // Stop bit slot (recessive, ignore glitch)
            } else {
                break; // Next byte's start bit
            }
        }
        outBytes[byteIdx++] = val;
    }
    return byteIdx;
}

void processRxRingbuf() {
    if (!rxRingbuf) return;
    size_t rxSize = 0;
    rmt_item32_t *items = static_cast<rmt_item32_t *>(xRingbufferReceive(rxRingbuf, &rxSize, 0));
    if (items) {
        size_t numItems = rxSize / sizeof(rmt_item32_t);
        uint8_t telegram[32];
        size_t len = decodeRmtTelegram(items, numItems, telegram, sizeof(telegram));
        vRingbufferReturnItem(rxRingbuf, items);

        if (len > 0) {
            digitalWrite(PIN_LED_RX, HIGH);
            Serial.print("R:");
            for (size_t i = 0; i < len; i++) {
                if (telegram[i] < 0x10) Serial.print('0');
                Serial.print(telegram[i], HEX);
            }
            Serial.println();
            digitalWrite(PIN_LED_RX, LOW);
        }
    }
}

void processSerialCommands() {
    static String line;
    while (Serial.available()) {
        char c = static_cast<char>(Serial.read());
        if (c == '\r') continue;
        if (c == '\n') {
            line.trim();
            if (line == "V") {
                Serial.printf("OK:ESPTICINO_S3_RMT_V2:VREF=%u:ECHO=%u\n", currentVrefMv, reportTxEcho ? 1 : 0);
            } else if (line.startsWith("T:")) {
                uint16_t mv = static_cast<uint16_t>(line.substring(2).toInt());
                setComparatorThresholdMv(mv);
                Serial.printf("OK:VREF=%u\n", currentVrefMv);
            } else if (line.startsWith("E:")) {
                reportTxEcho = (line.substring(2).toInt() != 0);
                Serial.printf("OK:ECHO=%u\n", reportTxEcho ? 1 : 0);
            } else if (line.startsWith("W:")) {
                String hex = line.substring(2);
                uint8_t buf[32];
                size_t count = 0;
                for (size_t i = 0; i + 1 < hex.length() && count < sizeof(buf); i += 2) {
                    buf[count++] = static_cast<uint8_t>(strtoul(hex.substring(i, i + 2).c_str(), nullptr, 16));
                }
                if (sendScsTelegram(buf, count)) {
                    Serial.println("OK:SENT");
                } else {
                    Serial.println("ERR:TX_BUSY_OR_INVALID");
                }
            }
            line = "";
        } else if (line.length() < 128) {
            line += c;
        }
    }
}

void setup() {
    pinMode(PIN_LED_RX, OUTPUT);
    pinMode(PIN_LED_TX, OUTPUT);
    digitalWrite(PIN_LED_RX, LOW);
    digitalWrite(PIN_LED_TX, LOW);

    Serial.begin(115200);
    ledcSetup(PWM_CHANNEL, PWM_FREQ_HZ, PWM_RES_BITS);
    ledcAttachPin(PIN_VREF_PWM, PWM_CHANNEL);
    setComparatorThresholdMv(currentVrefMv);

    setupRmt();
    Serial.println("READY:ESPTICINO_S3_RMT_V2");
}

void loop() {
    processRxRingbuf();
    processSerialCommands();
}
