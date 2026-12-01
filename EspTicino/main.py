"""
EspTicino/main.py
Verified v2 hardware architecture for the BTicino MyHome SCS Isolated USB Bridge
with integrated ESP32-S3-WROOM-1-N8R2 (native USB-C, Wi-Fi/BLE, -40..+85C)
and polarity-independent SMD bridge rectifier on the BTicino SCS bus.

Run with: python3 -m EspTicino.main
"""
import csv
from collections import defaultdict
from pathlib import Path
from EspTicino.components.scs_primitives import CircuitDesign, Component


def build_espticino_isolated_bridge() -> CircuitDesign:
    board = CircuitDesign("EspTicino_SCS_USB_Isolated_v2_ESP32S3", width_mm=88.0, height_mm=56.0)

    # =========================================================================
    # 1. ISOLATION BARRIER COMPONENTS (Bridge the 4.0mm copper-free moat)
    # =========================================================================
    board.add_component(Component(
        "U_DCDC", "B0505XT-1WR3", "SMD_13.2x11.4mm", "C19188495",
        "ISOLATION_BARRIER", mpn="B0505XT-1WR3", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "U_ISO", "ISO7731FDWR", "SOIC-16_W7.5mm", "C2865127",
        "ISOLATION_BARRIER", mpn="ISO7731FDWR", jlcpcb_basic=False,
    ))

    # =========================================================================
    # 2. HOST / USB-C / ESP32-S3 DOMAIN (GND_ESP - Powered by enderhub USB 5V)
    # =========================================================================
    board.add_component(Component(
        "J_USB", "TYPE-C-31-M-12", "USB-C-SMD_16P", "C165948",
        "ESP_USB", mpn="TYPE-C-31-M-12", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "F_USB", "SMD1812B110TF/33 1.1A 33V PTC", "F1812", "C269134",
        "ESP_USB", mpn="SMD1812B110TF/33", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "U_ESD", "USBLC6-2SC6", "SOT-23-6L", "C7519",
        "ESP_USB", mpn="USBLC6-2SC6", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "R_CC1", "5.1k 1%", "R0805", "C27834",
        "ESP_USB", mpn="0805W8F5101T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_CC2", "5.1k 1%", "R0805", "C27834",
        "ESP_USB", mpn="0805W8F5101T5E", jlcpcb_basic=True,
    ))

    # 5V USB -> 3.3V 1.2A Ceramic-Stable Ultra-Low-Dropout LDO (ST LDL1117S33R: 350mV@1.2A, SOT-223)
    board.add_component(Component(
        "U_REG", "LDL1117S33R", "SOT-223", "C435835",
        "ESP_USB", mpn="LDL1117S33R", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "C_USB1", "10uF 25V X5R", "C0805", "C15850",
        "ESP_USB", mpn="CL21A106KAYNNNE", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_USB2", "100nF 50V X7R", "C0805", "C49678",
        "ESP_USB", mpn="CC0805KRX7R9BB104", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_REG1", "10uF 25V X5R", "C0805", "C15850",
        "ESP_USB", mpn="CL21A106KAYNNNE", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_REG2", "10uF 25V X5R", "C0805", "C15850",
        "ESP_USB", mpn="CL21A106KAYNNNE", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_ESP1", "100nF 50V X7R", "C0805", "C49678",
        "ESP_USB", mpn="CC0805KRX7R9BB104", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_ISO1", "100nF 50V X7R", "C0805", "C49678",
        "ESP_USB", mpn="CC0805KRX7R9BB104", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_DCDC_IN", "10uF 25V X5R", "C0805", "C15850",
        "ESP_USB", mpn="CL21A106KAYNNNE", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_TX_BOOT_PD", "10k 1%", "R0805", "C17414",
        "ESP_USB", mpn="0805W8F1002T5E", jlcpcb_basic=True,
    ))

    # Integrated ESP32-S3 Module (-40..+85C industrial temp rating for attic!)
    board.add_component(Component(
        "U_ESP", "ESP32-S3-WROOM-1-N8R2", "ESP32-S3-WROOM-1", "C2913204",
        "ESP_USB", mpn="ESP32-S3-WROOM-1-N8R2", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "R_EN", "10k 1%", "R0805", "C17414",
        "ESP_USB", mpn="0805W8F1002T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_BOOT", "10k 1%", "R0805", "C17414",
        "ESP_USB", mpn="0805W8F1002T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_EN", "1uF 50V X5R", "C0603", "C15849",
        "ESP_USB", mpn="CL10A105KB8NNNC", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "SW_RST", "TS-1187A-B-A-B", "SW-SMD_5.1x5.1mm", "C318884",
        "ESP_USB", mpn="TS-1187A-B-A-B", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "SW_BOOT", "TS-1187A-B-A-B", "SW-SMD_5.1x5.1mm", "C318884",
        "ESP_USB", mpn="TS-1187A-B-A-B", jlcpcb_basic=True,
    ))

    # Activity LEDs (0805 Basic)
    board.add_component(Component(
        "LED_RX", "Green LED", "LED0805", "C2297",
        "ESP_USB", mpn="KT-0805G", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_LED1", "470R 1%", "R0805", "C17710",
        "ESP_USB", mpn="0805W8F4700T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "LED_TX", "Red LED", "LED0805", "C84256",
        "ESP_USB", mpn="NCD0805R1", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_LED2", "1k 1%", "R0805", "C17513",
        "ESP_USB", mpn="0805W8F1001T5E", jlcpcb_basic=True,
    ))

    # =========================================================================
    # 3. BTICINO SCS BUS SIDE (GND_SCS - Floating Unpolarized 27V Bus)
    # =========================================================================
    board.add_component(Component(
        "J_SCS", "WJ500V-5.08-2P", "CONN-TH_2P-P5.08", "C8465",
        "SCS_BUS", mpn="WJ500V-5.08-2P", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "F_SCS", "mSMD050-60V 500mA PTC", "F1812", "C70113",
        "SCS_BUS", mpn="mSMD050-60V", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "BR_SCS", "MB10S-50MIL", "MBS-4", "C2488",
        "SCS_BUS", mpn="MB10S-50MIL", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "D_TVS", "SMAJ36CA 36V Bidir TVS", "SMA", "C353451",
        "SCS_BUS", mpn="SMAJ36CA", jlcpcb_basic=False,
    ))

    # Isolated 5V -> 3.3V clean LDO stage (2x 470R = 235R pre-load -> 24.3mA total > 20mA B0505XT min load)
    board.add_component(Component(
        "R_PRE1", "470R 1%", "R0805", "C17710",
        "SCS_BUS", mpn="0805W8F4700T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_PRE2", "470R 1%", "R0805", "C17710",
        "SCS_BUS", mpn="0805W8F4700T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_LDO_IN", "10uF 25V X5R", "C0805", "C15850",
        "SCS_BUS", mpn="CL21A106KAYNNNE", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "U_LDO", "LDL1117S33R", "SOT-223", "C435835",
        "SCS_BUS", mpn="LDL1117S33R", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "C_LDO_OUT", "10uF 25V X5R", "C0805", "C15850",
        "SCS_BUS", mpn="CL21A106KAYNNNE", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_ISO2", "100nF 50V X7R", "C0805", "C49678",
        "SCS_BUS", mpn="CC0805KRX7R9BB104", jlcpcb_basic=True,
    ))

    # PWM-to-Vref DAC filter & TLV3201 Rail-to-Rail Comparator
    board.add_component(Component(
        "R_PWM", "10k 1%", "R0805", "C17414",
        "SCS_BUS", mpn="0805W8F1002T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_PWM", "100nF 50V X7R", "C0805", "C49678",
        "SCS_BUS", mpn="CC0805KRX7R9BB104", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "U_CMP", "TLV3201AIDBVR", "SOT-23-5", "C105188",
        "SCS_BUS", mpn="TLV3201AIDBVR", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "C_CMP", "100nF 50V X7R", "C0805", "C49678",
        "SCS_BUS", mpn="CC0805KRX7R9BB104", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_HYST", "100k 1%", "R0805", "C149504",
        "SCS_BUS", mpn="0805W8F1003T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_CMP_IN", "1k 1%", "R0805", "C17513",
        "SCS_BUS", mpn="0805W8F1001T5E", jlcpcb_basic=True,
    ))

    # RX Compensated Divider (11.5k : 1.5k, tau_top~10us / tau_bot~15us) + BAT54S Clamp
    board.add_component(Component(
        "R_RX1", "10k 1%", "R0805", "C17414",
        "SCS_BUS", mpn="0805W8F1002T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_RX1", "1nF 50V X7R", "C0805", "C46653",
        "SCS_BUS", mpn="CL21B102KBCNNNC", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_RX2", "1.5k 1%", "R0805", "C4310",
        "SCS_BUS", mpn="0805W8F1501T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_RX3", "1.5k 1%", "R0805", "C4310",
        "SCS_BUS", mpn="0805W8F1501T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_RX2", "10nF 50V X7R", "C0805", "C1710",
        "SCS_BUS", mpn="CL21B103KBANNNC", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "D_RX_CLAMP", "BAT54S", "SOT-23", "C369929",
        "SCS_BUS", mpn="BAT54S", jlcpcb_basic=False,
    ))

    # TX Anti-Burnout AC-Coupled Gate Drive (tau=10ms, 470R keeps ISO7731 IO <= 6.4mA) + CJ2310 + Flyback + 10uH + 5x 470R 1W (94R 5W)
    board.add_component(Component(
        "R_TX_G", "470R 1%", "R0805", "C17710",
        "SCS_BUS", mpn="0805W8F4700T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "C_TX_AC", "1uF 50V X5R", "C0603", "C15849",
        "SCS_BUS", mpn="CL10A105KB8NNNC", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "R_TX_PD", "10k 1%", "R0805", "C17414",
        "SCS_BUS", mpn="0805W8F1002T5E", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "D_TX_CLAMP", "BAT54S", "SOT-23", "C369929",
        "SCS_BUS", mpn="BAT54S", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "Q_TX", "CJ2310", "SOT-23", "C75882",
        "SCS_BUS", mpn="CJ2310", jlcpcb_basic=False,
    ))
    board.add_component(Component(
        "D_FLY", "1N4148W", "SOD-123", "C81598",
        "SCS_BUS", mpn="1N4148W", jlcpcb_basic=True,
    ))
    board.add_component(Component(
        "L_TX", "10uH 1.6A", "IND-SMD_4.4x4.2mm", "C5349663",
        "SCS_BUS", mpn="APH0420T100M", jlcpcb_basic=False,
    ))
    for i in range(1, 6):
        board.add_component(Component(
            f"R_TX{i}", "470R 5% 1W", "R2512", "C24919",
            "SCS_BUS", mpn="25121WJ0471T4E", jlcpcb_basic=False,
        ))

    # =========================================================================
    # 4. NET CONNECTIONS — HOST / USB-C / ESP32-S3 SIDE (GND_ESP)
    # =========================================================================
    board.connect(
        "V5_USB_RAW",
        ("J_USB", "15"), ("J_USB", "16"),  # VBUS1, VBUS2
        ("U_ESD", "5"),                    # USBLC6 VBUS clamp at connector entry
        ("F_USB", "1"),                    # 1.1A 33V low-R PTC fuse input
    )
    board.connect(
        "V5_USB",
        ("F_USB", "2"),                    # 1.1A 33V low-R PTC fuse output
        ("U_REG", "3"),                    # LDL1117S33R VIN
        ("U_DCDC", "2"),                   # B0505XT Vin
        ("C_USB1", "1"), ("C_USB2", "1"), ("C_DCDC_IN", "1"),
    )
    board.connect(
        "V3V3_ESP",
        ("U_REG", "2"), ("U_REG", "4"),    # LDL1117S33R VOUT + TAB
        ("C_REG1", "1"), ("C_REG2", "1"), ("C_ESP1", "1"), ("C_ISO1", "1"),
        ("U_ESP", "2"),                    # ESP32-S3 3V3
        ("R_EN", "1"),                     # EN pull-up
        ("R_BOOT", "1"),                   # GPIO0 external 10k pull-up (noise immunity)
        ("U_ISO", "1"), ("U_ISO", "7"),    # ISO7731 VCC1 + EN1 (Pin 7, NOT Pin 6 NC!)
    )
    board.connect(
        "GND_ESP",
        ("J_USB", "1"), ("J_USB", "2"), ("J_USB", "3"), ("J_USB", "4"),  # Shield EH1..4
        ("J_USB", "13"), ("J_USB", "14"),                                # GND1, GND2
        ("R_CC1", "2"), ("R_CC2", "2"),
        ("U_ESD", "2"),
        ("U_REG", "1"),
        ("C_USB1", "2"), ("C_USB2", "2"), ("C_DCDC_IN", "2"),
        ("C_REG1", "2"), ("C_REG2", "2"), ("C_ESP1", "2"), ("C_ISO1", "2"),
        ("U_ESP", "1"), ("U_ESP", "40"), ("U_ESP", "41"),                # GND1, GND2, EPAD
        ("C_EN", "2"), ("SW_RST", "3"), ("SW_BOOT", "3"),
        ("R_TX_BOOT_PD", "2"),
        ("U_DCDC", "1"),                                                 # B0505XT GND
        ("U_ISO", "2"), ("U_ISO", "8"),                                  # ISO7731 GND1
        ("LED_RX", "K"), ("LED_TX", "K"),
    )

    # USB-C CC & Native USB D-/D+ through USBLC6-2SC6
    board.connect("USB_CC1", ("J_USB", "6"), ("R_CC1", "1"))
    board.connect("USB_CC2", ("J_USB", "12"), ("R_CC2", "1"))
    board.connect("USB_DN_CONN", ("J_USB", "7"), ("J_USB", "9"), ("U_ESD", "1"))
    board.connect("USB_DP_CONN", ("J_USB", "8"), ("J_USB", "10"), ("U_ESD", "3"))
    board.connect("USB_DN_MCU", ("U_ESD", "6"), ("U_ESP", "13"))  # ESP32-S3 GPIO19 (USB D-)
    board.connect("USB_DP_MCU", ("U_ESD", "4"), ("U_ESP", "14"))  # ESP32-S3 GPIO20 (USB D+)

    # ESP32-S3 Reset (EN) & Boot (GPIO0)
    board.connect("ESP_EN", ("U_ESP", "3"), ("R_EN", "2"), ("C_EN", "1"), ("SW_RST", "1"))
    board.connect("ESP_BOOT", ("U_ESP", "27"), ("R_BOOT", "2"), ("SW_BOOT", "1"))

    # ESP32-S3 Safe GPIOs (East/South-East side facing ISO7731, zero strapping/PSRAM conflicts)
    board.connect("MCU_SCS_TX", ("U_ESP", "39"), ("U_ISO", "3"), ("R_TX_BOOT_PD", "1"))  # GPIO1 -> ISO7731 INA (+10k boot PD)
    board.connect("MCU_VREF_PWM", ("U_ESP", "38"), ("U_ISO", "4"))  # GPIO2  -> ISO7731 INB
    board.connect("MCU_SCS_RX", ("U_ESP", "31"), ("U_ISO", "5"))    # GPIO38 <- ISO7731 OUTC
    board.connect("MCU_LED_RX", ("U_ESP", "23"), ("R_LED1", "1"))   # GPIO21 -> RX Green LED
    board.connect("LED_RX_A", ("R_LED1", "2"), ("LED_RX", "A"))
    board.connect("MCU_LED_TX", ("U_ESP", "24"), ("R_LED2", "1"))   # GPIO47 -> TX Red LED
    board.connect("LED_TX_A", ("R_LED2", "2"), ("LED_TX", "A"))

    # =========================================================================
    # 5. NET CONNECTIONS — ISOLATED BTICINO SCS BUS SIDE (GND_SCS)
    # =========================================================================
    # Isolated 5V -> 3.3V_SCS (ST LDL1117S33R SOT-223: p1=GND, p2/p4=VOUT, p3=VIN)
    board.connect("V5_ISO_RAW", ("U_DCDC", "5"), ("R_PRE1", "1"), ("R_PRE2", "1"), ("C_LDO_IN", "1"), ("U_LDO", "3"))
    board.connect(
        "V3V3_SCS",
        ("U_LDO", "2"), ("U_LDO", "4"), ("C_LDO_OUT", "1"),
        ("U_ISO", "16"), ("U_ISO", "10"),  # ISO7731F VCC2 + EN2 (Pin 10, NOT Pin 11 NC!)
        ("C_ISO2", "1"),
        ("U_CMP", "5"), ("C_CMP", "1"),
        ("D_RX_CLAMP", "2"), ("D_TX_CLAMP", "2"),  # BAT54S K2 -> 3V3_SCS
    )
    board.connect(
        "GND_SCS",
        ("BR_SCS", "2"),                               # MB10S _NEG (-)
        ("U_DCDC", "4"), ("R_PRE1", "2"), ("R_PRE2", "2"), ("C_LDO_IN", "2"),
        ("U_LDO", "1"), ("C_LDO_OUT", "2"),
        ("U_ISO", "9"), ("U_ISO", "15"), ("C_ISO2", "2"),
        ("C_PWM", "2"), ("U_CMP", "2"), ("C_CMP", "2"),
        ("R_RX3", "2"), ("C_RX2", "2"), ("D_RX_CLAMP", "1"),  # BAT54S A1 -> GND_SCS
        ("R_TX_PD", "2"), ("D_TX_CLAMP", "1"), ("Q_TX", "2"),  # CJ2310 Source = pin 2
    )

    # Unpolarized SCS Bus Input -> 60V 500mA PTC Fuse -> 36V Bidir TVS -> MB10S Bridge -> V27_BUS
    board.connect("SCS_BUS_A_RAW", ("J_SCS", "1"), ("F_SCS", "1"))
    board.connect("SCS_BUS_A", ("F_SCS", "2"), ("D_TVS", "1"), ("BR_SCS", "4"))  # Bidir TVS + MB10S C1 (~)
    board.connect("SCS_BUS_B", ("J_SCS", "2"), ("D_TVS", "2"), ("BR_SCS", "3"))  # Bidir TVS + MB10S C2 (~)
    board.connect(
        "V27_BUS",
        ("BR_SCS", "1"),   # MB10S _POS (+)
        ("D_FLY", "1"),    # 1N4148W Cathode (inductive clamp)
        ("R_RX1", "1"), ("C_RX1", "1"),
        ("R_TX1", "1"), ("R_TX2", "1"), ("R_TX3", "1"), ("R_TX4", "1"), ("R_TX5", "1"),
    )

    # RX Path (Compensated Divider -> BAT54S Clamp -> TLV3201 Comparator -> ISO7731 INC)
    board.connect("RX_MID", ("R_RX1", "2"), ("C_RX1", "2"), ("R_RX2", "1"))
    board.connect("RX_SENSE", ("R_RX2", "2"), ("R_RX3", "1"), ("C_RX2", "1"), ("D_RX_CLAMP", "3"), ("R_CMP_IN", "1"))
    board.connect("CMP_IN_POS", ("R_CMP_IN", "2"), ("R_HYST", "2"), ("U_CMP", "3"))
    board.connect("ISO_PWM_OUT", ("U_ISO", "13"), ("R_PWM", "1"))
    board.connect("VREF_ANALOG", ("R_PWM", "2"), ("C_PWM", "1"), ("U_CMP", "4"))
    board.connect("SCS_RX_DIG", ("U_CMP", "1"), ("R_HYST", "1"), ("U_ISO", "12"))

    # TX Path (ISO7731 OUTA -> AC-Coupling Anti-Burnout -> CJ2310 -> L_TX + D_FLY -> 5x 470R -> V27_BUS)
    board.connect("ISO_TX_OUT", ("U_ISO", "14"), ("R_TX_G", "1"))
    board.connect("TX_AC_IN", ("R_TX_G", "2"), ("C_TX_AC", "1"))
    board.connect("TX_GATE", ("C_TX_AC", "2"), ("R_TX_PD", "1"), ("D_TX_CLAMP", "3"), ("Q_TX", "1"))  # CJ2310 Gate = pin 1
    board.connect("TX_DRAIN", ("Q_TX", "3"), ("D_FLY", "2"), ("L_TX", "1"))  # CJ2310 Drain = pin 3, 1N4148W Anode = pin 2
    board.connect("TX_LOAD_NODE", ("L_TX", "2"), ("R_TX1", "2"), ("R_TX2", "2"), ("R_TX3", "2"), ("R_TX4", "2"), ("R_TX5", "2"))

    return board


def export_jlcpcb_bom(design: CircuitDesign, bom_path: Path) -> None:
    grouped = defaultdict(list)
    meta = {}
    for des, comp in design.components.items():
        key = (comp.lcsc, comp.footprint, comp.value, comp.mpn, comp.jlcpcb_basic)
        grouped[key].append(des)
        meta[key] = comp

    with open(bom_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for key in sorted(grouped.keys(), key=lambda k: (not k[4], k[0])):
            lcsc, footprint, value, mpn, _ = key
            designators = ",".join(grouped[key])
            comment = f"{value} ({mpn})" if mpn and mpn != value else value
            writer.writerow([comment, designators, footprint, lcsc])


if __name__ == "__main__":
    design = build_espticino_isolated_bridge()
    issues = design.run_erc()
    if issues:
        print("ERC ISSUES FOUND:")
        for err in issues:
            print(" -", err)
        raise SystemExit(1)

    root = Path(__file__).resolve().parent.parent
    netlist_path = root / "EspTicino" / "NETLIST_VERIFIED.txt"
    bom_path = root / "JLCPCB" / "BOM_JLCPCB.csv"
    design.export_netlist(str(netlist_path))
    export_jlcpcb_bom(design, bom_path)
    basic_cnt = sum(1 for c in design.components.values() if c.jlcpcb_basic)
    ext_unique = len({c.lcsc for c in design.components.values() if not c.jlcpcb_basic})
    print(f"[OK] {design.name}: {len(design.components)} components ({basic_cnt} Basic placements, {ext_unique} unique Extended parts), {len(design.nets)} nets, 0 ERC errors.")
    print(f"[OK] Netlist exported to: {netlist_path}")
    print(f"[OK] Verified BOM exported to: {bom_path}")
