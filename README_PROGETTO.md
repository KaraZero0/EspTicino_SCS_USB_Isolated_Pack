# EspTicino v2 — BTicino MyHome SCS Isolated USB-C Bridge (Integrated ESP32-S3)

Architettura **v2** con **ESP32-S3-WROOM-1-N8R2 integrato** (`-40..+85 °C`, ideale per la soffitta), **doppio LDO ST `LDL1117S33R` 1.2 A ultra-low-dropout (`350 mV`) ceramico-stabile ±1% (`87 dB` PSRR)** su entrambi i domini (`U_REG` host + `U_LDO` isolato), **isolatore digitale Fail-Safe LOW `ISO7731FDWR`** (zero impulsi spuri sul bus all'accensione/spegnimento), **USB-C nativo** verso `enderhub`, **doppio fusibile PTC autoripristinante** (`F_USB` `1.1 A / 33 V` a bassa resistenza lato host + `F_SCS` `500 mA / 60 V` lato bus BTicino), **TVS bidirezionale `36 V` (`SMAJ36CA`)** a monte del ponte, **isolamento galvanico 4.08 mm**, **pull-up `10 kΩ` su `GPIO0` (`R_BOOT`) + pull-down `10 kΩ` su TX al boot**, **doppio pre-carico `2× 470 Ω` (`24.3 mA > 20 mA` spec `B0505XT`)**, **ponte a diodi SMD `MB10S`** in ingresso (qualsiasi polarità) e gate drive TX AC-coupled anti-burnout (`R_TX_G = 470 Ω`, `1 µF` + `10 kΩ`, `τ = 10.5 ms`, corrente picco `ISO7731F` ≤ `7.0 mA` vs limite `±15 mA`).

## Cosa contiene questo pacchetto

1. **`pcb/`** — Progetto **tscircuit** completo ([index.tsx](file:///home/kara/Scrivania/Personal/IoT/Bticino/EspTicino_SCS_USB_Isolated_Pack/pcb/index.tsx)) con footprint ufficiali EasyEDA/JLCPCB importati in `pcb/imports/`, barriera `<keepout>` da `4.0 mm` su Top+Bottom, keepout antenna Wi-Fi/BLE e piani di massa separati `GND_ESP` / `GND_SCS`.
   - Anteprima live nel browser: `cd pcb && npm run dev`
   - Build + autorouting + anteprime SVG/PNG/3D: `cd pcb && npm run build`
   - Export Gerber / KiCad: `cd pcb && npm run export:gerbers` e `npm run export:kicad`
2. **`JLCPCB/`** — File pronti per fabbricazione e assemblaggio SMT:
   - `EspTicino_v2_JLCPCB_Gerbers.zip` — Gerber + Drill verificati (0 DRC errors, 0 shorts).
   - `EspTicino_v2_KiCad.zip` — Export opzionale apribile in KiCad.
   - `BOM_JLCPCB.csv` — Distinta base con **codici LCSC verificati 1-a-1** sul catalogo JLCPCB (60 componenti: 39 piazzamenti *Basic*, 15 codici *Extended* di cui 1 THT `J_SCS`).
   - `CPL_JLCPCB.csv` — Coordinate Pick & Place sincronizzate con `pcb/dist/index/circuit.json` (**60/60 rotazioni verificate**, 0 warning).
3. **`EspTicino/`** — Modello Python + ERC isolamento galvanico ([main.py](file:///home/kara/Scrivania/Personal/IoT/Bticino/EspTicino_SCS_USB_Isolated_Pack/EspTicino/main.py)), audit isolamento ([verify_pcb_isolation.py](file:///home/kara/Scrivania/Personal/IoT/Bticino/EspTicino_SCS_USB_Isolated_Pack/EspTicino/verify_pcb_isolation.py)) e suite completa di sign-off Gerber/LVS/DFM ([full_signoff_audit.py](file:///home/kara/Scrivania/Personal/IoT/Bticino/EspTicino_SCS_USB_Isolated_Pack/EspTicino/full_signoff_audit.py)).
4. **`firmware/`** — Progetto PlatformIO per `ESP32-S3-WROOM-1-N8R2` con **USB Serial/JTAG nativo** (`/dev/ttyACM0`), canali RMT dedicati S3 (`CH0` TX / `CH4` RX), `SCS_IDLE_THRESH = 1500 µs` e soppressione eco TX configurabile.

---

## Checklist obbligatoria prima di ordinare su JLCPCB

1. Carica `JLCPCB/EspTicino_v2_JLCPCB_Gerbers.zip` su JLCPCB (2 layer, 1.6 mm, FR4 standard).
2. Attiva **PCB Assembly (Economic, Top side)** e carica `BOM_JLCPCB.csv` e `CPL_JLCPCB.csv`.
3. **Morsetto `J_SCS` (`C8465`, Through-Hole):** deselezionalo dall'assemblaggio SMT (o saldalo a mano in 10 secondi) per restare in modalità *Economic* senza sovrapprezzo THT.
4. **Controlla l'anteprima 3D JLCPCB (DFM Viewer):** verifica l'orientamento Pin 1 / polarità di `U_ESP`, `U_DCDC`, `U_ISO` (`ISO7731FDWR`), `U_REG` e `U_LDO` (`LDL1117S33R`, entrambi con tab grande `VOUT` verso destra), `U_CMP`, `U_ESD`, `BR_SCS`, `D_FLY`, `D_RX_CLAMP`, `D_TX_CLAMP`, `Q_TX`, `LED_RX`, `LED_TX` (`D_TVS` `SMAJ36CA` è bidirezionale, senza polarità) e che il corridoio centrale da `4.0 mm` sia completamente privo di rame.

---

## Procedura di collaudo al banco (PRIMA di collegare l'impianto BTicino!)

1. **Test isolamento a scheda spenta:** misura con il multimetro in ohm tra `TP_GND_ESP` e `TP_GND_SCS` → deve risultare **circuito aperto (OL / MΩ)**.
2. **Test alimentazione USB (bus SCS scollegato):** collega il cavo USB-C a `enderhub` o al PC:
   - `TP_3V3_ESP` rispetto a `TP_GND_ESP`: **3.30 V ± 0.05 V**.
   - `TP_5V_ISO` rispetto a `TP_GND_SCS`: **~5.0 – 5.2 V** (uscita `B0505XT-1WR3` con doppio pre-carico `2× 470 Ω = 235 Ω`, carico totale ~`24 mA`).
   - `TP_3V3_SCS` rispetto a `TP_GND_SCS`: **3.30 V ± 0.03 V** (uscita `LDL1117S33R` ±1%).
   - Su Linux deve comparire `/dev/ttyACM0` (USB VID `303a`, PID `1001`).
3. **Flash firmware:** `cd firmware && pio run -t upload` (se serve il primo flash forzato: tieni premuto `SW_BOOT`, premi e rilascia `SW_RST`, poi rilascia `SW_BOOT`). Invia `V\n` su seriale → risposta attesa `OK:ESPTICINO_S3_RMT_V2:VREF=2500:ECHO=0`.
4. **Connessione al bus BTicino SCS:** collega i due fili del doppino SCS ai 2 poli di `J_SCS` (**qualsiasi polarità**, grazie al ponte `MB10S`). Misura `TP_RX_SENSE` rispetto a `TP_GND_SCS` a bus fermo (~`2.9 – 3.0 V` su bus a 27 V) e se serve regola fine la soglia da seriale con `T:2500\n` (es. `T:2400\n`).
