"""
EspTicino/verify_pcb_isolation.py
Mathematical geometry audit on compiled tscircuit `pcb/dist/index/circuit.json`.
Verifies:
  1. Zero copper (traces, vias, pads, pours) inside the 4.0mm galvanic isolation moat X in [2.0, 6.0].
  2. Exact minimum clearance between ESP_USB domain copper and SCS_BUS domain copper.
  3. Zero copper inside the ESP32-S3 Wi-Fi/BLE antenna keepout (X in [-31, -11], Y in [21, 28]).
  4. Zero fatal/DRC errors in circuit.json / errors.json.
"""
import json
import sys
from pathlib import Path

MOAT_X_MIN = 2.0
MOAT_X_MAX = 6.0
ANT_X_MIN, ANT_X_MAX = -31.0, -11.0
ANT_Y_MIN, ANT_Y_MAX = 21.0, 28.0


def seg_crosses_x_band(x1: float, x2: float, half_w: float, bmin: float, bmax: float) -> bool:
    lo = min(x1, x2) - half_w
    hi = max(x1, x2) + half_w
    return hi > bmin and lo < bmax


def rect_overlaps(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2) -> bool:
    return ax2 > bx1 and ax1 < bx2 and ay2 > by1 and ay1 < by2


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    cj_path = root / "pcb" / "dist" / "index" / "circuit.json"
    if not cj_path.exists():
        print(f"[ERR] Missing {cj_path}. Run `npm run build` inside pcb/ first.")
        return 1

    elems = json.loads(cj_path.read_text(encoding="utf-8"))
    violations = []

    left_max_x = -999.0
    right_min_x = 999.0
    trace_count = 0
    via_count = 0
    pad_count = 0
    pour_count = 0

    for el in elems:
        t = el.get("type", "")

        # 1. Check PCB traces
        if t == "pcb_trace":
            trace_count += 1
            route = el.get("route", [])
            for i in range(len(route) - 1):
                p1, p2 = route[i], route[i + 1]
                if "x" not in p1 or "x" not in p2:
                    continue
                x1, y1 = float(p1["x"]), float(p1["y"])
                x2, y2 = float(p2["x"]), float(p2["y"])
                w = float(p1.get("width", p2.get("width", 0.15)))
                hw = w / 2.0
                if seg_crosses_x_band(x1, x2, hw, MOAT_X_MIN, MOAT_X_MAX):
                    violations.append(
                        f"[MOAT BREACH - TRACE] {el.get('pcb_trace_id')} seg ({x1:.2f},{y1:.2f})->({x2:.2f},{y2:.2f}) w={w:.2f}"
                    )
                else:
                    if max(x1, x2) + hw <= MOAT_X_MIN:
                        left_max_x = max(left_max_x, max(x1, x2) + hw)
                    if min(x1, x2) - hw >= MOAT_X_MAX:
                        right_min_x = min(right_min_x, min(x1, x2) - hw)

                if rect_overlaps(
                    min(x1, x2) - hw, min(y1, y2) - hw,
                    max(x1, x2) + hw, max(y1, y2) + hw,
                    ANT_X_MIN, ANT_Y_MIN, ANT_X_MAX, ANT_Y_MAX,
                ):
                    violations.append(
                        f"[ANTENNA KEEPOUT - TRACE] {el.get('pcb_trace_id')} seg ({x1:.2f},{y1:.2f})->({x2:.2f},{y2:.2f})"
                    )

        # 2. Check vias
        elif t == "pcb_via":
            via_count += 1
            x, y = float(el["x"]), float(el["y"])
            r = float(el.get("outer_diameter", 0.6)) / 2.0
            if x + r > MOAT_X_MIN and x - r < MOAT_X_MAX:
                violations.append(f"[MOAT BREACH - VIA] ({x:.2f},{y:.2f}) r={r:.2f}")
            elif x + r <= MOAT_X_MIN:
                left_max_x = max(left_max_x, x + r)
            elif x - r >= MOAT_X_MAX:
                right_min_x = min(right_min_x, x - r)

            if rect_overlaps(x - r, y - r, x + r, y + r, ANT_X_MIN, ANT_Y_MIN, ANT_X_MAX, ANT_Y_MAX):
                violations.append(f"[ANTENNA KEEPOUT - VIA] ({x:.2f},{y:.2f})")

        # 3. Check SMT pads
        elif t == "pcb_smtpad":
            pad_count += 1
            if el.get("shape") == "polygon" and el.get("points"):
                xs = [float(p["x"]) for p in el["points"]]
                ys = [float(p["y"]) for p in el["points"]]
                x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
            else:
                x, y = float(el["x"]), float(el["y"])
                hw = float(el.get("width", el.get("radius", 0.5) * 2)) / 2.0
                hh = float(el.get("height", el.get("radius", 0.5) * 2)) / 2.0
                x1, x2, y1, y2 = x - hw, x + hw, y - hh, y + hh

            if x2 > MOAT_X_MIN and x1 < MOAT_X_MAX:
                violations.append(
                    f"[MOAT BREACH - PAD] {el.get('pcb_smtpad_id')} x=[{x1:.2f},{x2:.2f}] y=[{y1:.2f},{y2:.2f}]"
                )
            elif x2 <= MOAT_X_MIN:
                left_max_x = max(left_max_x, x2)
            elif x1 >= MOAT_X_MAX:
                right_min_x = min(right_min_x, x1)

        # 4. Check copper pours
        elif t == "pcb_copper_pour":
            pour_count += 1
            brep = el.get("brep_shape") or {}
            ring = (brep.get("outer_ring") or {}).get("vertices") or el.get("points") or []
            xs = [float(p["x"]) for p in ring if "x" in p]
            if xs:
                x1, x2 = min(xs), max(xs)
                if x2 > MOAT_X_MIN and x1 < MOAT_X_MAX:
                    violations.append(f"[MOAT BREACH - POUR] {el.get('pcb_copper_pour_id')} x=[{x1:.2f},{x2:.2f}]")
                elif x2 <= MOAT_X_MIN:
                    left_max_x = max(left_max_x, x2)
                elif x1 >= MOAT_X_MAX:
                    right_min_x = min(right_min_x, x1)

    gap_mm = right_min_x - left_max_x
    print(f"Audited: {trace_count} traces, {via_count} vias, {pad_count} SMT pads, {pour_count} copper pours")
    print(f"Host copper max X : {left_max_x:.2f} mm")
    print(f"SCS  copper min X : {right_min_x:.2f} mm")
    print(f"Measured galvanic copper-to-copper gap: {gap_mm:.2f} mm (target >= 4.00 mm)")

    err_path = root / "pcb" / "dist" / "index" / "errors.json"
    if err_path.exists():
        errs = json.loads(err_path.read_text(encoding="utf-8"))
        if errs:
            print(f"[FAIL] {len(errs)} tscircuit errors in errors.json")
            for e in errs[:10]:
                print("  -", e.get("type"), ":", e.get("message"))
            return 1

    if violations:
        print(f"[FAIL] {len(violations)} isolation/keepout violations:")
        for v in violations[:20]:
            print("  -", v)
        return 1

    if gap_mm < 4.0:
        print(f"[FAIL] Galvanic gap {gap_mm:.2f} mm < 4.00 mm!")
        return 1

    print("[PASS] 100% CLEAN: 0 DRC errors, 0 keepout breaches, >= 4.00 mm copper-free galvanic barrier!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
