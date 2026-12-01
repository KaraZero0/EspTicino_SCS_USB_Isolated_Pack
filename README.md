# EspTicino v2 — Galvanically Isolated USB-C ↔ BTicino MyHome SCS Bridge

> **🙏 Calling Experienced Electronics & PCB Engineers!**  
> I am a **software engineer / computer scientist with no formal background in electronics**.  
> This entire PCB, schematic, netlist, DFM/LVS verification suite, and firmware were designed collaboratively **with AI** using *Hardware-as-Code* (`tscircuit` + Python).  
> **Before I send the Gerbers to JLCPCB for fabrication & assembly, I would deeply appreciate a sanity check from real electronics engineers!**  
> Feedback is welcome in **English or Italian** via [GitHub Issues](https://github.com/KaraZero0/EspTicino_SCS_USB_Isolated_Pack/issues) or Pull Requests.

*(Versione completa in italiano disponibile in [README_PROGETTO.md](README_PROGETTO.md).)*

---

## 🎯 What I'm Trying to Do (The AI + Hardware Experiment)

I want to bridge my home's **BTicino MyHome SCS** automation bus (`27 V` unpolarized twisted pair, `9600 bps`, `34 µs` dominant LOW pulses) to a Linux server (`enderhub`) located in my attic (*soffitta*, where summer ambient temperatures can reach **~60 °C**).

Instead of hacking together jumper wires and external modules, I wanted to test whether an AI-driven workflow could take me from zero electronics knowledge to a **production-ready, JLCPCB-assembled 2-layer PCB** with proper **galvanic isolation** so I don't fry my server or my house's BTicino power supply.

| 3D Render (Top) | 2D PCB Layout |
| :---: | :---: |
| ![3D Render](pcb/dist/index/3d.png) | ![PCB Layout](pcb/dist/index/pcb.png) |

---

## 🔍 What I Need Electronics Experts to Check

If you have a few minutes to look over the design ([`pcb/index.tsx`](pcb/index.tsx), [`pcb/dist/index/schematic.svg`](pcb/dist/index/schematic.svg), [`EspTicino/main.py`](EspTicino/main.py), and [`JLCPCB/BOM_JLCPCB.csv`](JLCPCB/BOM_JLCPCB.csv)), here are the specific areas where an expert eye would be priceless:

1. **BTicino SCS Front-End & Polarity Independence:**
   - Input terminal `J_SCS` (`WJ500V-5.08-2P`) → `500 mA / 60 V` PTC fuse `F_SCS` (`mSMD050-60V`) → bidirectional `36 V` TVS `D_TVS` (`SMAJ36CA`) → SMD bridge rectifier `BR_SCS` (`MB10S-50MIL`) so wiring polarity doesn't matter.
   - **No bulk capacitor** on `V27_BUS` to `GND_SCS`, to avoid distorting the `34 µs` bus pulses or causing baseline wander.
2. **RX Stage (27 V Bus → 3.3 V Logic):**
   - Compensated resistive divider (`10 kΩ || 1 nF`, `1.5 kΩ`, `1.5 kΩ || 10 nF`) → `BAT54S` clamp → `TLV3201AIDBVR` comparator with `1 kΩ / 100 kΩ` (`~34 mV`) hysteresis and a `100 kHz` PWM-filtered `Vref` (`10 kΩ + 100 nF`).
3. **TX Stage (Anti-Burnout AC-Coupled Gate Drive):**
   - `ISO7731FDWR` (`OUTA`) → `470 Ω` (`R_TX_G`) → `1 µF` (`C_TX_AC`) + `10 kΩ` pull-down (`R_TX_PD`) + `BAT54S` clamp (`τ = 10.5 ms`, stuck-HIGH cutoff `~12 ms`, peak isolator current `≤ 7.0 mA` vs `±15 mA` abs max).
   - Drives `CJ2310` N-MOSFET → `1N4148W` flyback diode + `10 µH / 1.6 A` shielded molded inductor (`APH0420T100M`) + `5× 470 Ω 1 W` 2512 resistors in parallel (`94 Ω / 5 W` equivalent).
4. **Galvanic Isolation & Fail-Safe Behavior:**
   - Physical copper-to-copper barrier of **`4.08 mm`** (`target ≥ 4.00 mm`) across both Top and Bottom layers (`GND_ESP` vs `GND_SCS`).
   - `B0505XT-1WR3` isolated DC-DC with `2× 470 Ω` pre-load (`24.3 mA > 20 mA` Mornsun minimum load spec).
   - `ISO7731FDWR` (**Fail-Safe Default-LOW**) so losing host power or resetting never pulls the BTicino bus LOW.
5. **Host Side & Attic Thermal Margin (`60 °C`):**
   - `ESP32-S3-WROOM-1-N8R2` (`-40…+85 °C`), native USB-C (`GPIO19/20`) with `USBLC6-2SC6` ESD protection and `5.1 kΩ` CC resistors.
   - Dual `LDL1117S33R` (`1.2 A`, `350 mV` dropout, ceramic-cap stable, `±1%`, `87 dB` PSRR) on both `U_REG` and `U_LDO`.
   - `SMD1812B110TF/33` (`1.1 A / 33 V` low-R PTC) on USB 5 V.
   - External `10 kΩ` pull-up on `GPIO0`, `10 kΩ` pull-down on TX (`GPIO1`), `10 kΩ + 1 µF` RC on `EN`, and clear antenna keepout.

---

## 📦 Repository Structure

| Path | Description |
| :--- | :--- |
| [`pcb/`](pcb/) | **tscircuit** board source ([`pcb/index.tsx`](pcb/index.tsx)), EasyEDA/JLCPCB footprints ([`pcb/imports/`](pcb/imports/)), and generated renders/Gerbers (`pcb/dist/`). |
| [`JLCPCB/`](JLCPCB/) | Manufacturing-ready files: [`EspTicino_v2_JLCPCB_Gerbers.zip`](JLCPCB/EspTicino_v2_JLCPCB_Gerbers.zip), [`BOM_JLCPCB.csv`](JLCPCB/BOM_JLCPCB.csv) (60 parts), [`CPL_JLCPCB.csv`](JLCPCB/CPL_JLCPCB.csv), and [`EspTicino_v2_KiCad.zip`](JLCPCB/EspTicino_v2_KiCad.zip). |
| [`EspTicino/`](EspTicino/) | Python circuit model & ERC ([`main.py`](EspTicino/main.py)), isolation checker ([`verify_pcb_isolation.py`](EspTicino/verify_pcb_isolation.py)), and 32-point Gerber/LVS/DFM/LCSC-stock audit ([`full_signoff_audit.py`](EspTicino/full_signoff_audit.py)). |
| [`firmware/`](firmware/) | PlatformIO firmware for `ESP32-S3-WROOM-1-N8R2` using native USB Serial/JTAG (`/dev/ttyACM0`) and S3 RMT peripherals ([`src/main.cpp`](firmware/src/main.cpp)). |
| [`README_PROGETTO.md`](README_PROGETTO.md) | Detailed Italian documentation, JLCPCB checkout checklist, and bench bring-up procedure. |

---

## ✅ Automated Checks Run So Far

Before asking for human review, we built an automated verification suite (`32/32 PASS`, `0 FAIL`, `0 WARN`):

- **Isolation:** `4.08 mm` measured copper-to-copper gap, `0` barrier/antenna keepout violations.
- **ERC & LVS:** `60` components, `37` nets, `0` ERC errors, `0` shorts, `37/37` nets verified end-to-end on physical copper (`0` opens).
- **Raw Gerber & Mask Audit:** `11/11` GND vias solidly connected to `B_Cu.gbr` pour, `66/66` non-GND vias cleanly cleared, `77/77` vias tented top & bottom, `88.0 × 56.0 mm` outline, `0.150 mm` min trace width, `≥ 0.160 mm` diff-net clearances.
- **USB & Decoupling:** `D-/D+` skew `0.42 mm`, all `10` decoupling caps verified within proximity limits.
- **BOM/CPL & Live Stock:** `60/60` BOM/CPL sync, all `31` unique LCSC parts checked live in stock (`≥ 2,168` pcs each).

---

## 🤝 How You Can Help

- Spot a schematic mistake, missing protection, grounding flaw, or JLCPCB assembly pitfall? **Please open an Issue!**
- Want to inspect the board in KiCad? Download [`JLCPCB/EspTicino_v2_KiCad.zip`](JLCPCB/EspTicino_v2_KiCad.zip) or view [`pcb/dist/index/schematic.svg`](pcb/dist/index/schematic.svg).
- Even a quick *"looks safe to order"* or *"fix X before ordering"* is hugely appreciated!
