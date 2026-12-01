import { ESP32_S3_WROOM_1_N8R2 } from "./imports/ESP32_S3_WROOM_1_N8R2"
import { TYPE_C_31_M_12 } from "./imports/TYPE_C_31_M_12"
import { USBLC6_2SC6 } from "./imports/USBLC6_2SC6"
import { LDL1117S33R } from "./imports/LDL1117S33R"
import { TS_1187A_B_A_B } from "./imports/TS_1187A_B_A_B"
import { B0505XT_1WR3 } from "./imports/B0505XT_1WR3"
import { ISO7731FDWR } from "./imports/ISO7731FDWR"
import { MB10S_50MIL } from "./imports/MB10S_50MIL"
import { SMAJ36CA } from "./imports/SMAJ36CA"
import { TLV3201AIDBVR } from "./imports/TLV3201AIDBVR"
import { BAT54S } from "./imports/BAT54S"
import { CJ2310 } from "./imports/CJ2310"
import { A_1N4148W } from "./imports/A_1N4148W"
import { APH0420T100M } from "./imports/APH0420T100M"
import { WJ500V_5_08_2P } from "./imports/WJ500V_5_08_2P"
import { KT_0805G } from "./imports/KT_0805G"
import { NCD0805R1 } from "./imports/NCD0805R1"
import { mSMD050_60V as MSMD050_60V } from "./imports/mSMD050_60V"
import { SMD1812B110TF_33 } from "./imports/SMD1812B110TF_33"

/**
 * EspTicino v2 — BTicino MyHome SCS Isolated USB-C Bridge
 * Board size: 88mm x 56mm, 2-layer PCB
 *
 * Isolation architecture:
 *   - Left domain  (X = -44mm .. +1.5mm): Host USB-C 5V / ESP32-S3-WROOM-1-N8R2 (GND_ESP)
 *   - Moat         (X = +2.0mm .. +6.0mm): 4.0mm copper-free galvanic isolation keepout (Top + Bottom)
 *   - Right domain (X = +6.5mm .. +44mm): Floating unpolarized 27V BTicino SCS Bus (GND_SCS)
 *   - Only U_DCDC (B0505XT-1WR3) and U_ISO (ISO7731DWR) straddle the barrier.
 */
export default () => (
  <board
    width="88mm"
    height="56mm"
    layers={2}
    autorouter="auto-local"
    fabricatorPreset="jlcpcb_economy"
    minTraceWidth="0.15mm"
    minTraceToPadEdgeClearance="0.16mm"
    minTraceToHoleEdgeClearance="0.3mm"
    minViaEdgeToPadEdgeClearance="0.16mm"
    minViaHoleEdgeToViaHoleEdgeClearance="0.35mm"
    minPlatedHoleDrillEdgeToDrillEdgeClearance="0.5mm"
    minPadEdgeToPadEdgeClearance="0.15mm"
    minBoardEdgeClearance="0.3mm"
    pcbStyle={{ viaHoleDiameter: "0.3mm", viaPadDiameter: "0.6mm" }}
  >
    {/* ===================================================================== */}
    {/* MOUNTING HOLES (4x M3 NPTH, isolated from both copper domains)        */}
    {/* ===================================================================== */}
    <hole pcbX={-40} pcbY={24} diameter="3.2mm" />
    <hole pcbX={-40} pcbY={-24} diameter="3.2mm" />
    <hole pcbX={40} pcbY={24} diameter="3.2mm" />
    <hole pcbX={40} pcbY={-24} diameter="3.2mm" />

    {/* ===================================================================== */}
    {/* KEEPOUT ZONES (Galvanic isolation barrier + ESP32-S3 Wi-Fi antenna)   */}
    {/* ===================================================================== */}
    <keepout
      shape="rect"
      pcbX={4}
      pcbY={0}
      width="4.0mm"
      height="56mm"
      layers={["top", "bottom"]}
      excludeRefs={[".U_DCDC", ".U_ISO"]}
    />
    <keepout
      shape="rect"
      pcbX={-21}
      pcbY={24.5}
      width="20mm"
      height="7.0mm"
      layers={["top", "bottom"]}
      excludeRefs={[".U_ESP"]}
    />

    {/* ===================================================================== */}
    {/* SPLIT GROUND PLANES (Bottom layer: 5.0mm separation across barrier)   */}
    {/* ===================================================================== */}
    <copperpour
      name="POUR_GND_ESP"
      layer="bottom"
      connectsTo="net.GND_ESP"
      clearance="0.3mm"
      boardEdgeMargin="0.5mm"
      outline={[
        { x: -43.5, y: -27.5 },
        { x: 1.5, y: -27.5 },
        { x: 1.5, y: 27.5 },
        { x: -43.5, y: 27.5 },
      ]}
    />
    <copperpour
      name="POUR_GND_SCS"
      layer="bottom"
      connectsTo="net.GND_SCS"
      clearance="0.3mm"
      boardEdgeMargin="0.5mm"
      outline={[
        { x: 6.5, y: -27.5 },
        { x: 43.5, y: -27.5 },
        { x: 43.5, y: 27.5 },
        { x: 6.5, y: 27.5 },
      ]}
    />

    {/* Silkscreen markings for isolation barrier & connectors */}
    <silkscreenline x1={2} y1={-27} x2={2} y2={27} strokeWidth="0.2mm" />
    <silkscreenline x1={6} y1={-27} x2={6} y2={27} strokeWidth="0.2mm" />
    <silkscreentext text="4mm ISO BARRIER" pcbX={4} pcbY={2} pcbRotation={90} fontSize="1.1mm" />
    <silkscreentext text="ESPTICINO v2 (ESP32-S3)" pcbX={-21} pcbY={-25.5} fontSize="1.2mm" />
    <silkscreentext text="BTICINO SCS" pcbX={37.5} pcbY={19.5} fontSize="1.0mm" />
    <silkscreentext text="ANY POLARITY" pcbX={37.5} pcbY={17.8} fontSize="0.9mm" />

    {/* ===================================================================== */}
    {/* 1. ISOLATION BARRIER COMPONENTS (Straddle X = +2..+6mm moat)          */}
    {/* ===================================================================== */}
    {/* B0505XT-1WR3 primary/secondary gap midpoint is at +1.27mm -> place at X = 4.0 - 1.27 = 2.73mm */}
    <B0505XT_1WR3
      name="U_DCDC"
      pcbX={2.73}
      pcbY={14}
      pcbRotation={0}
      connections={{
        pin1: "net.GND_ESP",
        pin2: "net.V5_USB",
        pin4: "net.GND_SCS",
        pin5: "net.V5_ISO_RAW",
      }}
    />
    {/* ISO7731FDWR (Fail-Safe Default-LOW) rotated 270deg: Side 1 (pins 1-8) at X=-0.75mm, Side 2 (pins 9-16) at X=+8.75mm */}
    <ISO7731FDWR
      name="U_ISO"
      pcbX={4.0}
      pcbY={-6}
      pcbRotation={270}
      connections={{
        pin1: "net.V3V3_ESP",
        pin2: "net.GND_ESP",
        pin3: "net.MCU_SCS_TX",
        pin4: "net.MCU_VREF_PWM",
        pin5: "net.MCU_SCS_RX",
        pin7: "net.V3V3_ESP",
        pin8: "net.GND_ESP",
        pin9: "net.GND_SCS",
        pin10: "net.V3V3_SCS",
        pin12: "net.SCS_RX_DIG",
        pin13: "net.ISO_PWM_OUT",
        pin14: "net.ISO_TX_OUT",
        pin15: "net.GND_SCS",
        pin16: "net.V3V3_SCS",
      }}
    />

    {/* ===================================================================== */}
    {/* 2. HOST / USB-C / ESP32-S3 DOMAIN (GND_ESP)                           */}
    {/* ===================================================================== */}
    <TYPE_C_31_M_12
      name="J_USB"
      pcbX={-38.3}
      pcbY={-8}
      pcbRotation={270}
      connections={{
        pin1: "net.GND_ESP",
        pin2: "net.GND_ESP",
        pin3: "net.GND_ESP",
        pin4: "net.GND_ESP",
        pin6: "net.USB_CC1",
        pin7: "net.USB_DN_CONN",
        pin8: "net.USB_DP_CONN",
        pin9: "net.USB_DN_CONN",
        pin10: "net.USB_DP_CONN",
        pin12: "net.USB_CC2",
        pin13: "net.GND_ESP",
        pin14: "net.GND_ESP",
        pin15: "net.V5_USB_RAW",
        pin16: "net.V5_USB_RAW",
      }}
    />
    <SMD1812B110TF_33
      name="F_USB"
      pcbX={-31.5}
      pcbY={-2.2}
      pcbRotation={0}
      connections={{
        pin1: "net.V5_USB_RAW",
        pin2: "net.V5_USB",
      }}
    />
    <USBLC6_2SC6
      name="U_ESD"
      pcbX={-31.5}
      pcbY={-8}
      pcbRotation={270}
      connections={{
        pin1: "net.USB_DN_CONN",
        pin2: "net.GND_ESP",
        pin3: "net.USB_DP_CONN",
        pin4: "net.USB_DP_MCU",
        pin5: "net.V5_USB_RAW",
        pin6: "net.USB_DN_MCU",
      }}
    />
    <resistor
      name="R_CC1"
      resistance="5.1k"
      footprint="0805"
      pcbX={-32}
      pcbY={-14}
      supplierPartNumbers={{ jlcpcb: ["C27834"] }}
      connections={{ pin1: "net.USB_CC1", pin2: "net.GND_ESP" }}
    />
    <resistor
      name="R_CC2"
      resistance="5.1k"
      footprint="0805"
      pcbX={-32}
      pcbY={-17}
      supplierPartNumbers={{ jlcpcb: ["C27834"] }}
      connections={{ pin1: "net.USB_CC2", pin2: "net.GND_ESP" }}
    />

    {/* 5V USB -> 3.3V 1.2A Ceramic-Stable Ultra-Low-Dropout LDO (ST LDL1117S33R, rotated 180deg: VIN left, VOUT tab right) */}
    <LDL1117S33R
      name="U_REG"
      pcbX={-22}
      pcbY={-16}
      pcbRotation={180}
      connections={{
        pin1: "net.GND_ESP",
        pin2: "net.V3V3_ESP",
        pin3: "net.V5_USB",
        pin4: "net.V3V3_ESP",
      }}
    />
    <capacitor
      name="C_USB1"
      capacitance="10uF"
      footprint="0805"
      pcbX={-24.5}
      pcbY={-10.5}
      supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      connections={{ pin1: "net.V5_USB", pin2: "net.GND_ESP" }}
    />
    <capacitor
      name="C_USB2"
      capacitance="100nF"
      footprint="0805"
      pcbX={-24.5}
      pcbY={-7.5}
      supplierPartNumbers={{ jlcpcb: ["C49678"] }}
      connections={{ pin1: "net.V5_USB", pin2: "net.GND_ESP" }}
    />
    <capacitor
      name="C_REG1"
      capacitance="10uF"
      footprint="0805"
      pcbX={-15}
      pcbY={-14}
      supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      connections={{ pin1: "net.V3V3_ESP", pin2: "net.GND_ESP" }}
    />
    <capacitor
      name="C_REG2"
      capacitance="10uF"
      footprint="0805"
      pcbX={-15}
      pcbY={-17}
      supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      connections={{ pin1: "net.V3V3_ESP", pin2: "net.GND_ESP" }}
    />
    <capacitor
      name="C_ESP1"
      capacitance="100nF"
      footprint="0805"
      pcbX={-34}
      pcbY={18}
      supplierPartNumbers={{ jlcpcb: ["C49678"] }}
      connections={{ pin1: "net.V3V3_ESP", pin2: "net.GND_ESP" }}
    />
    <capacitor
      name="C_ISO1"
      capacitance="100nF"
      footprint="0805"
      pcbX={-4.5}
      pcbY={-2}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C49678"] }}
      connections={{ pin1: "net.V3V3_ESP", pin2: "net.GND_ESP" }}
    />
    {/* Dedicated 10uF switching input cap right next to B0505XT-1WR3 Vin/GND */}
    <capacitor
      name="C_DCDC_IN"
      capacitance="10uF"
      footprint="0805"
      pcbX={-7}
      pcbY={9.5}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      connections={{ pin1: "net.V5_USB", pin2: "net.GND_ESP" }}
    />
    {/* 10k boot/flash pull-down on MCU_SCS_TX so ISO7731 INA never floats during reset/flash */}
    <resistor
      name="R_TX_BOOT_PD"
      resistance="10k"
      footprint="0805"
      pcbX={-7}
      pcbY={15}
      pcbRotation={0}
      supplierPartNumbers={{ jlcpcb: ["C17414"] }}
      connections={{ pin1: "net.MCU_SCS_TX", pin2: "net.GND_ESP" }}
    />

    {/* Integrated ESP32-S3-WROOM-1-N8R2 (-40..+85C, antenna at top edge Y=+21..+27mm) */}
    <ESP32_S3_WROOM_1_N8R2
      name="U_ESP"
      pcbX={-21}
      pcbY={10.5}
      pcbRotation={0}
      connections={{
        pin1: "net.GND_ESP",
        pin2: "net.V3V3_ESP",
        pin3: "net.ESP_EN",
        pin13: "net.USB_DN_MCU",
        pin14: "net.USB_DP_MCU",
        pin23: "net.MCU_LED_RX",
        pin24: "net.MCU_LED_TX",
        pin27: "net.ESP_BOOT",
        pin31: "net.MCU_SCS_RX",
        pin38: "net.MCU_VREF_PWM",
        pin39: "net.MCU_SCS_TX",
        pin40: "net.GND_ESP",
        pin41: "net.GND_ESP",
      }}
    />

    {/* Reset RC + Tactile Switches (RST / BOOT) */}
    <resistor
      name="R_EN"
      resistance="10k"
      footprint="0805"
      pcbX={-34}
      pcbY={14}
      supplierPartNumbers={{ jlcpcb: ["C17414"] }}
      connections={{ pin1: "net.V3V3_ESP", pin2: "net.ESP_EN" }}
    />
    <capacitor
      name="C_EN"
      capacitance="1uF"
      footprint="0603"
      pcbX={-34}
      pcbY={11}
      supplierPartNumbers={{ jlcpcb: ["C15849"] }}
      connections={{ pin1: "net.ESP_EN", pin2: "net.GND_ESP" }}
    />
    <TS_1187A_B_A_B
      name="SW_RST"
      pcbX={-11}
      pcbY={-22}
      connections={{ pin1: "net.ESP_EN", pin3: "net.GND_ESP" }}
    />
    <TS_1187A_B_A_B
      name="SW_BOOT"
      pcbX={-3}
      pcbY={-22}
      connections={{ pin1: "net.ESP_BOOT", pin3: "net.GND_ESP" }}
    />
    {/* External 10k pull-up on GPIO0 (ESP_BOOT) per Espressif S3 noise immunity guidelines */}
    <resistor
      name="R_BOOT"
      resistance="10k"
      footprint="0805"
      pcbX={-3}
      pcbY={-16}
      supplierPartNumbers={{ jlcpcb: ["C17414"] }}
      connections={{ pin1: "net.V3V3_ESP", pin2: "net.ESP_BOOT" }}
    />

    {/* Activity LEDs (0805 Basic, exact EasyEDA/JLCPCB polarity) */}
    <resistor
      name="R_LED1"
      resistance="470"
      footprint="0805"
      pcbX={-9}
      pcbY={-6}
      supplierPartNumbers={{ jlcpcb: ["C17710"] }}
      connections={{ pin1: "net.MCU_LED_RX", pin2: "net.LED_RX_A" }}
    />
    <KT_0805G
      name="LED_RX"
      pcbX={-9}
      pcbY={-9.5}
      connections={{ anode: "net.LED_RX_A", cathode: "net.GND_ESP" }}
    />
    <resistor
      name="R_LED2"
      resistance="1k"
      footprint="0805"
      pcbX={-9}
      pcbY={-13}
      supplierPartNumbers={{ jlcpcb: ["C17513"] }}
      connections={{ pin1: "net.MCU_LED_TX", pin2: "net.LED_TX_A" }}
    />
    <NCD0805R1
      name="LED_TX"
      pcbX={-9}
      pcbY={-16.5}
      connections={{ anode: "net.LED_TX_A", cathode: "net.GND_ESP" }}
    />

    {/* Host-side Test Points */}
    <testpoint
      name="TP_3V3_ESP"
      doNotPlace
      footprintVariant="pad"
      padShape="circle"
      padDiameter="1.2mm"
      pcbX={-34}
      pcbY={22}
      connections={{ pin1: "net.V3V3_ESP" }}
    />
    <testpoint
      name="TP_GND_ESP"
      doNotPlace
      footprintVariant="pad"
      padShape="circle"
      padDiameter="1.2mm"
      pcbX={-34}
      pcbY={7}
      connections={{ pin1: "net.GND_ESP" }}
    />

    {/* ===================================================================== */}
    {/* 3. ISOLATED BTICINO SCS BUS SIDE (GND_SCS - Unpolarized 27V Bus)      */}
    {/* ===================================================================== */}
    {/* Isolated 5V -> 3.3V_SCS LDO Stage (ST LDL1117S33R +/-1% 87dB PSRR + 2x 470R = 235R pre-load -> 24.3mA > 20mA B0505XT min load) */}
    <resistor
      name="R_PRE1"
      resistance="470"
      footprint="0805"
      pcbX={11.8}
      pcbY={19.5}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C17710"] }}
      connections={{ pin1: "net.V5_ISO_RAW", pin2: "net.GND_SCS" }}
    />
    <resistor
      name="R_PRE2"
      resistance="470"
      footprint="0805"
      pcbX={10.8}
      pcbY={24.8}
      pcbRotation={0}
      supplierPartNumbers={{ jlcpcb: ["C17710"] }}
      connections={{ pin1: "net.V5_ISO_RAW", pin2: "net.GND_SCS" }}
    />
    <capacitor
      name="C_LDO_IN"
      capacitance="10uF"
      footprint="0805"
      pcbX={14.5}
      pcbY={19.5}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      connections={{ pin1: "net.V5_ISO_RAW", pin2: "net.GND_SCS" }}
    />
    <LDL1117S33R
      name="U_LDO"
      pcbX={21}
      pcbY={19.5}
      pcbRotation={180}
      connections={{
        pin1: "net.GND_SCS",
        pin2: "net.V3V3_SCS",
        pin3: "net.V5_ISO_RAW",
        pin4: "net.V3V3_SCS",
      }}
    />
    <capacitor
      name="C_LDO_OUT"
      capacitance="10uF"
      footprint="0805"
      pcbX={27.5}
      pcbY={19.5}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      connections={{ pin1: "net.V3V3_SCS", pin2: "net.GND_SCS" }}
    />
    <capacitor
      name="C_ISO2"
      capacitance="100nF"
      footprint="0805"
      pcbX={12.5}
      pcbY={-2}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C49678"] }}
      connections={{ pin1: "net.V3V3_SCS", pin2: "net.GND_SCS" }}
    />

    {/* TX Distributed Power Load Bank: 5x 470R 1W (2512) = 94R / 5W */}
    <resistor
      name="R_TX1"
      resistance="470"
      footprint="2512"
      pcbX={14}
      pcbY={10}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C24919"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.TX_LOAD_NODE" }}
    />
    <resistor
      name="R_TX2"
      resistance="470"
      footprint="2512"
      pcbX={18.5}
      pcbY={10}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C24919"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.TX_LOAD_NODE" }}
    />
    <resistor
      name="R_TX3"
      resistance="470"
      footprint="2512"
      pcbX={23}
      pcbY={10}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C24919"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.TX_LOAD_NODE" }}
    />
    <resistor
      name="R_TX4"
      resistance="470"
      footprint="2512"
      pcbX={27.5}
      pcbY={10}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C24919"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.TX_LOAD_NODE" }}
    />
    <resistor
      name="R_TX5"
      resistance="470"
      footprint="2512"
      pcbX={32}
      pcbY={10}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C24919"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.TX_LOAD_NODE" }}
    />

    {/* PWM-to-Vref RC Filter + TLV3201 Comparator + Hysteresis */}
    <resistor
      name="R_PWM"
      resistance="10k"
      footprint="0805"
      pcbX={15}
      pcbY={2}
      supplierPartNumbers={{ jlcpcb: ["C17414"] }}
      connections={{ pin1: "net.ISO_PWM_OUT", pin2: "net.VREF_ANALOG" }}
    />
    <capacitor
      name="C_PWM"
      capacitance="100nF"
      footprint="0805"
      pcbX={18.5}
      pcbY={2}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C49678"] }}
      connections={{ pin1: "net.VREF_ANALOG", pin2: "net.GND_SCS" }}
    />
    <TLV3201AIDBVR
      name="U_CMP"
      pcbX={22.5}
      pcbY={0}
      pcbRotation={0}
      connections={{
        pin1: "net.SCS_RX_DIG",
        pin2: "net.GND_SCS",
        pin3: "net.CMP_IN_POS",
        pin4: "net.VREF_ANALOG",
        pin5: "net.V3V3_SCS",
      }}
    />
    <capacitor
      name="C_CMP"
      capacitance="100nF"
      footprint="0805"
      pcbX={22.5}
      pcbY={4}
      supplierPartNumbers={{ jlcpcb: ["C49678"] }}
      connections={{ pin1: "net.V3V3_SCS", pin2: "net.GND_SCS" }}
    />
    <resistor
      name="R_HYST"
      resistance="100k"
      footprint="0805"
      pcbX={26.5}
      pcbY={2}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C149504"] }}
      connections={{ pin1: "net.SCS_RX_DIG", pin2: "net.CMP_IN_POS" }}
    />
    <resistor
      name="R_CMP_IN"
      resistance="1k"
      footprint="0805"
      pcbX={27}
      pcbY={-2}
      supplierPartNumbers={{ jlcpcb: ["C17513"] }}
      connections={{ pin1: "net.RX_SENSE", pin2: "net.CMP_IN_POS" }}
    />

    {/* RX Compensated Divider + BAT54S Rail Clamp */}
    <BAT54S
      name="D_RX_CLAMP"
      pcbX={31.5}
      pcbY={2}
      pcbRotation={0}
      connections={{
        pin1: "net.GND_SCS",
        pin2: "net.V3V3_SCS",
        pin3: "net.RX_SENSE",
      }}
    />
    <resistor
      name="R_RX3"
      resistance="1.5k"
      footprint="0805"
      pcbX={32}
      pcbY={-2}
      supplierPartNumbers={{ jlcpcb: ["C4310"] }}
      connections={{ pin1: "net.RX_SENSE", pin2: "net.GND_SCS" }}
    />
    <capacitor
      name="C_RX2"
      capacitance="10nF"
      footprint="0805"
      pcbX={36}
      pcbY={-2}
      supplierPartNumbers={{ jlcpcb: ["C1710"] }}
      connections={{ pin1: "net.RX_SENSE", pin2: "net.GND_SCS" }}
    />
    <resistor
      name="R_RX2"
      resistance="1.5k"
      footprint="0805"
      pcbX={37.5}
      pcbY={4}
      supplierPartNumbers={{ jlcpcb: ["C4310"] }}
      connections={{ pin1: "net.RX_MID", pin2: "net.RX_SENSE" }}
    />
    <resistor
      name="R_RX1"
      resistance="10k"
      footprint="0805"
      pcbX={37.5}
      pcbY={8}
      supplierPartNumbers={{ jlcpcb: ["C17414"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.RX_MID" }}
    />
    <capacitor
      name="C_RX1"
      capacitance="1nF"
      footprint="0805"
      pcbX={37.5}
      pcbY={11.5}
      supplierPartNumbers={{ jlcpcb: ["C46653"] }}
      connections={{ pin1: "net.V27_BUS", pin2: "net.RX_MID" }}
    />

    {/* TX Anti-Burnout AC Gate Drive (470R keeps ISO7731 IO<=6.4mA, 1uF+10k tau=10ms) + CJ2310 + Flyback + 10uH */}
    <resistor
      name="R_TX_G"
      resistance="470"
      footprint="0805"
      pcbX={14}
      pcbY={-10}
      supplierPartNumbers={{ jlcpcb: ["C17710"] }}
      connections={{ pin1: "net.ISO_TX_OUT", pin2: "net.TX_AC_IN" }}
    />
    <capacitor
      name="C_TX_AC"
      capacitance="1uF"
      footprint="0603"
      pcbX={14}
      pcbY={-14}
      supplierPartNumbers={{ jlcpcb: ["C15849"] }}
      connections={{ pin1: "net.TX_AC_IN", pin2: "net.TX_GATE" }}
    />
    <resistor
      name="R_TX_PD"
      resistance="10k"
      footprint="0805"
      pcbX={18}
      pcbY={-14}
      pcbRotation={90}
      supplierPartNumbers={{ jlcpcb: ["C17414"] }}
      connections={{ pin1: "net.TX_GATE", pin2: "net.GND_SCS" }}
    />
    <BAT54S
      name="D_TX_CLAMP"
      pcbX={17}
      pcbY={-20}
      pcbRotation={0}
      connections={{
        pin1: "net.GND_SCS",
        pin2: "net.V3V3_SCS",
        pin3: "net.TX_GATE",
      }}
    />
    <CJ2310
      name="Q_TX"
      pcbX={22.5}
      pcbY={-14}
      pcbRotation={180}
      connections={{
        pin1: "net.TX_GATE",
        pin2: "net.GND_SCS",
        pin3: "net.TX_DRAIN",
      }}
    />
    <A_1N4148W
      name="D_FLY"
      pcbX={23}
      pcbY={-19}
      pcbRotation={0}
      connections={{
        pin1: "net.V27_BUS",
        pin2: "net.TX_DRAIN",
      }}
    />
    <APH0420T100M
      name="L_TX"
      pcbX={28.5}
      pcbY={-14.5}
      pcbRotation={180}
      connections={{
        pin1: "net.TX_DRAIN",
        pin2: "net.TX_LOAD_NODE",
      }}
    />

    {/* Bus Protection (60V PTC Fuse + 36V Bidir SMAJ36CA TVS) + Unpolarized SMD Bridge (MB10S) + Screw Terminal */}
    <SMAJ36CA
      name="D_TVS"
      pcbX={28.5}
      pcbY={-23.5}
      pcbRotation={0}
      connections={{
        pin1: "net.SCS_BUS_A",
        pin2: "net.SCS_BUS_B",
      }}
    />
    <MSMD050_60V
      name="F_SCS"
      pcbX={35.2}
      pcbY={-19.0}
      pcbRotation={0}
      connections={{
        pin1: "net.SCS_BUS_A_RAW",
        pin2: "net.SCS_BUS_A",
      }}
    />
    <MB10S_50MIL
      name="BR_SCS"
      pcbX={29}
      pcbY={-8}
      pcbRotation={0}
      connections={{
        pin1: "net.V27_BUS",
        pin2: "net.GND_SCS",
        pin3: "net.SCS_BUS_B",
        pin4: "net.SCS_BUS_A",
      }}
    />
    <WJ500V_5_08_2P
      name="J_SCS"
      pcbX={38.2}
      pcbY={-11}
      pcbRotation={270}
      connections={{
        pin1: "net.SCS_BUS_A_RAW",
        pin2: "net.SCS_BUS_B",
      }}
    />

    {/* Isolated-side Test Points for Bench Bring-Up */}
    <testpoint
      name="TP_5V_ISO"
      doNotPlace
      footprintVariant="pad"
      padShape="circle"
      padDiameter="1.2mm"
      pcbX={15}
      pcbY={25.2}
      connections={{ pin1: "net.V5_ISO_RAW" }}
    />
    <testpoint
      name="TP_3V3_SCS"
      doNotPlace
      footprintVariant="pad"
      padShape="circle"
      padDiameter="1.2mm"
      pcbX={27.5}
      pcbY={25.2}
      connections={{ pin1: "net.V3V3_SCS" }}
    />
    <testpoint
      name="TP_GND_SCS"
      doNotPlace
      footprintVariant="pad"
      padShape="circle"
      padDiameter="1.2mm"
      pcbX={21}
      pcbY={25.2}
      connections={{ pin1: "net.GND_SCS" }}
    />
    <testpoint
      name="TP_RX_SENSE"
      doNotPlace
      footprintVariant="pad"
      padShape="circle"
      padDiameter="1.2mm"
      pcbX={33.5}
      pcbY={25.2}
      connections={{ pin1: "net.RX_SENSE" }}
    />

    {/* ===================================================================== */}
    {/* WIDE POWER / PULSE TRACES (0.5-0.6mm on high-current bus & rails)     */}
    {/* ===================================================================== */}
    <trace name="TR_5V_RAW" from=".J_USB > .pin16" to=".F_USB > .pin1" thickness="0.35mm" />
    <trace name="TR_5V_USB" from=".F_USB > .pin2" to=".U_REG > .pin3" thickness="0.5mm" />
    <trace name="TR_3V3_ESP" from=".U_REG > .pin4" to=".U_ESP > .pin2" thickness="0.5mm" />
    <trace name="TR_SCS_A_RAW" from=".J_SCS > .pin1" to=".F_SCS > .pin1" thickness="0.6mm" />
    <trace name="TR_SCS_A" from=".F_SCS > .pin2" to=".BR_SCS > .pin4" thickness="0.6mm" />
    <trace name="TR_SCS_B" from=".J_SCS > .pin2" to=".BR_SCS > .pin3" thickness="0.6mm" />
    <trace name="TR_TVS_A" from=".F_SCS > .pin2" to=".D_TVS > .pin1" thickness="0.6mm" />
    <trace name="TR_TVS_B" from=".J_SCS > .pin2" to=".D_TVS > .pin2" thickness="0.6mm" />
    <trace name="TR_V27_LOAD" from=".BR_SCS > .pin1" to=".R_TX5 > .pin1" thickness="0.6mm" />
    <trace name="TR_TX_DRAIN" from=".Q_TX > .pin3" to=".L_TX > .pin1" thickness="0.6mm" />
    <trace name="TR_TX_LOAD" from=".L_TX > .pin2" to=".R_TX3 > .pin2" thickness="0.6mm" />
  </board>
)
