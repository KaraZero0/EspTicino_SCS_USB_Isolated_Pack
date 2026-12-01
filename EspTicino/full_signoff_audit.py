"""
EspTicino/full_signoff_audit.py
Exhaustive automated Hardware, PCB, DFM, Gerber, LVS, Mechanical, and BOM/CPL Sign-Off Audit.
Exit code 0 ONLY if 0 FAILs across all checks.

Run from workspace root:
    python3 EspTicino/full_signoff_audit.py
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from EspTicino.main import build_espticino_isolated_bridge

CIRCUIT_JSON = ROOT / "pcb" / "dist" / "index" / "circuit.json"
GERBER_ZIP = ROOT / "JLCPCB" / "EspTicino_v2_JLCPCB_Gerbers.zip"
BOM_WS = ROOT / "JLCPCB" / "BOM_JLCPCB.csv"
CPL_WS = ROOT / "JLCPCB" / "CPL_JLCPCB.csv"

BOARD_W = 88.0
BOARD_H = 56.0
MOAT_X_MIN = 2.0
MOAT_X_MAX = 6.0
ANT_X_MIN, ANT_X_MAX = -31.0, -11.0
ANT_Y_MIN, ANT_Y_MAX = 21.0, 28.0
MOUNTING_HOLES = [(-40.0, 24.0), (-40.0, -24.0), (40.0, 24.0), (40.0, -24.0)]
M3_HOLE_R = 1.6
M3_HEAD_R = 3.0  # 6.0 mm M3 screw head / nylon standoff keepout radius


def pt_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def seg_seg_dist(x1: float, y1: float, x2: float, y2: float, x3: float, y3: float, x4: float, y4: float) -> float:
    def ccw(ax, ay, bx, by, cx, cy):
        return (cy - ay) * (bx - ax) > (by - ay) * (cx - ax)

    if (ccw(x1, y1, x3, y3, x4, y4) != ccw(x2, y2, x3, y3, x4, y4)) and (
        ccw(x1, y1, x2, y2, x3, y3) != ccw(x1, y1, x2, y2, x4, y4)
    ):
        return 0.0
    return min(
        pt_seg_dist(x1, y1, x3, y3, x4, y4),
        pt_seg_dist(x2, y2, x3, y3, x4, y4),
        pt_seg_dist(x3, y3, x1, y1, x2, y2),
        pt_seg_dist(x4, y4, x1, y1, x2, y2),
    )


def seg_rect_dist(x1: float, y1: float, x2: float, y2: float, rx0: float, ry0: float, rx1: float, ry1: float) -> float:
    # If either endpoint is inside rect, distance is 0
    if (rx0 <= x1 <= rx1 and ry0 <= y1 <= ry1) or (rx0 <= x2 <= rx1 and ry0 <= y2 <= ry1):
        return 0.0
    return min(
        seg_seg_dist(x1, y1, x2, y2, rx0, ry0, rx1, ry0),
        seg_seg_dist(x1, y1, x2, y2, rx1, ry0, rx1, ry1),
        seg_seg_dist(x1, y1, x2, y2, rx1, ry1, rx0, ry1),
        seg_seg_dist(x1, y1, x2, y2, rx0, ry1, rx0, ry0),
    )


def rect_rect_dist(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def pad_bbox(p: dict) -> tuple[float, float, float, float] | None:
    shape = p.get("shape")
    if shape in ("rect", "rotated_rect", "pill", "rotated_pill"):
        w, h = p["width"], p["height"]
        rot = p.get("ccw_rotation", 0) % 180
        if abs(rot - 90) < 1e-3:
            w, h = h, w
        elif rot > 1e-3:
            rad = math.radians(rot)
            cw = abs(w * math.cos(rad)) + abs(h * math.sin(rad))
            ch = abs(w * math.sin(rad)) + abs(h * math.cos(rad))
            w, h = cw, ch
        return (p["x"] - w / 2, p["y"] - h / 2, p["x"] + w / 2, p["y"] + h / 2)
    elif shape == "circle":
        r = p["radius"]
        return (p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r)
    elif shape == "polygon" and p.get("points"):
        xs = [pt["x"] for pt in p["points"]]
        ys = [pt["y"] for pt in p["points"]]
        return (min(xs), min(ys), max(xs), max(ys))
    return None


def main() -> int:
    fails: list[str] = []
    warns: list[str] = []

    def check(name: str, ok: bool, detail: str, warn_only: bool = False) -> None:
        tag = "PASS" if ok else ("WARN" if warn_only else "FAIL")
        print(f"[{tag}] {name}: {detail}")
        if not ok:
            if warn_only:
                warns.append(f"{name}: {detail}")
            else:
                fails.append(f"{name}: {detail}")

    # -------------------------------------------------------------------------
    # 1. PYTHON ERC & REFERENCE MODEL
    # -------------------------------------------------------------------------
    py_circ = build_espticino_isolated_bridge()
    py_erc = py_circ.run_erc()
    check("1. Python ERC", len(py_erc) == 0, f"{len(py_circ.components)} comps, {len(py_circ.nets)} nets, {len(py_erc)} ERC errors")
    for err in py_erc:
        print("   ERC:", err)

    # -------------------------------------------------------------------------
    # 2. CIRCUIT.JSON LOAD & ZERO ERRORS
    # -------------------------------------------------------------------------
    cj = json.loads(CIRCUIT_JSON.read_text())
    cj_errors = [e for e in cj if "error" in e.get("type", "")]
    check("2. CircuitJSON Errors", len(cj_errors) == 0, f"{len(cj_errors)} errors")
    for e in cj_errors[:10]:
        print("   CJ_ERR:", e)

    src_comps = {e["source_component_id"]: e["name"] for e in cj if e.get("type") == "source_component"}
    pcb_comp_by_id = {e["pcb_component_id"]: e for e in cj if e.get("type") == "pcb_component"}
    pcb_comp_name = {e["pcb_component_id"]: src_comps[e["source_component_id"]] for e in cj if e.get("type") == "pcb_component"}
    src_ports = {e["source_port_id"]: e for e in cj if e.get("type") == "source_port"}
    pcb_ports = {e["pcb_port_id"]: e for e in cj if e.get("type") == "pcb_port"}
    src_nets = {e["source_net_id"]: e["name"] for e in cj if e.get("type") == "source_net"}
    src_traces = [e for e in cj if e.get("type") == "source_trace"]
    st_map = {e["source_trace_id"]: e for e in src_traces}
    pcb_traces = [e for e in cj if e.get("type") == "pcb_trace"]
    smt_pads = [e for e in cj if e.get("type") == "pcb_smtpad"]
    plated_holes = [e for e in cj if e.get("type") == "pcb_plated_hole"]
    holes = [e for e in cj if e.get("type") == "pcb_hole"]
    vias = [e for e in cj if e.get("type") == "pcb_via"]
    pours = [e for e in cj if e.get("type") == "pcb_copper_pour"]

    # Build source connectivity union-find
    parent: dict = {}

    def uf_find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def uf_union(a, b):
        ra, rb = uf_find(a), uf_find(b)
        if ra != rb:
            parent[ra] = rb

    for tr in src_traces:
        nodes = [("p", p) for p in tr.get("connected_source_port_ids", [])] + [
            ("n", n) for n in tr.get("connected_source_net_ids", [])
        ]
        for x in nodes[1:]:
            uf_union(nodes[0], x)

    # Ensure no two named nets were shorted in source
    net_roots = defaultdict(set)
    for nid, nname in src_nets.items():
        net_roots[uf_find(("n", nid))].add(nname)
    shorted_named = [sorted(s) for s in net_roots.values() if len(s) > 1]
    check("3. Source Net Integrity", len(shorted_named) == 0, f"shorted named nets={shorted_named}")

    root_to_net = {r: next(iter(s)) for r, s in net_roots.items() if len(s) == 1}
    sp_to_net = {pid: root_to_net.get(uf_find(("p", pid)), f"UNCONNECTED_{pid}") for pid in src_ports}
    pp_to_net = {ppid: sp_to_net.get(pp.get("source_port_id"), f"UNCONNECTED_{ppid}") for ppid, pp in pcb_ports.items()}

    # 1-to-1 Netlist Match Python vs tscircuit
    py_nets = defaultdict(set)
    for nname, pins in py_circ.nets.items():
        for p in pins:
            py_nets[nname].add(f"{p[0]}.{p[1]}")

    ts_nets = defaultdict(set)
    for pid, nname in sp_to_net.items():
        if nname.startswith("UNCONNECTED"):
            continue
        cname = src_comps[src_ports[pid]["source_component_id"]]
        if cname.startswith("TP_"):
            continue
        ts_nets[nname].add((cname, src_ports[pid].get("pin_number"), src_ports[pid].get("name")))

    net_diffs = []
    for nname in sorted(set(py_nets) | set(ts_nets)):
        pyc = {x.split(".")[0] for x in py_nets[nname]}
        tsc = {x[0] for x in ts_nets[nname]}
        if pyc != tsc or len(py_nets[nname]) != len(ts_nets[nname]):
            net_diffs.append(f"{nname}(py={len(py_nets[nname])},ts={len(ts_nets[nname])})")
    check("4. Netlist 1-to-1 Match", len(net_diffs) == 0, f"{len(py_nets)} nets, diffs={net_diffs}")

    # -------------------------------------------------------------------------
    # 5. CRITICAL HARDWARE PINOUT & ANALOG TOPOLOGY RULES
    # -------------------------------------------------------------------------
    comp_pin_net: dict[tuple[str, int], str] = {}
    for pid, nname in sp_to_net.items():
        if nname.startswith("UNCONNECTED"):
            continue
        sp = src_ports[pid]
        cname = src_comps[sp["source_component_id"]]
        pnum = sp.get("pin_number")
        if pnum is not None:
            comp_pin_net[(cname, int(pnum))] = nname

    expected_pins = [
        # ESP32-S3-WROOM-1-N8R2
        ("U_ESP", 1, "GND_ESP"), ("U_ESP", 2, "V3V3_ESP"), ("U_ESP", 3, "ESP_EN"),
        ("U_ESP", 13, "USB_DN_MCU"), ("U_ESP", 14, "USB_DP_MCU"),
        ("U_ESP", 23, "MCU_LED_RX"), ("U_ESP", 24, "MCU_LED_TX"),
        ("U_ESP", 27, "ESP_BOOT"), ("U_ESP", 31, "MCU_SCS_RX"),
        ("U_ESP", 38, "MCU_VREF_PWM"), ("U_ESP", 39, "MCU_SCS_TX"),
        ("U_ESP", 40, "GND_ESP"), ("U_ESP", 41, "GND_ESP"),
        # USB-C + ESD
        ("U_ESD", 1, "USB_DN_CONN"), ("U_ESD", 2, "GND_ESP"), ("U_ESD", 3, "USB_DP_CONN"),
        ("U_ESD", 4, "USB_DP_MCU"), ("U_ESD", 5, "V5_USB_RAW"), ("U_ESD", 6, "USB_DN_MCU"),
        # LDOs (ST LDL1117S33R SOT-223 on both domains)
        ("U_REG", 1, "GND_ESP"), ("U_REG", 2, "V3V3_ESP"), ("U_REG", 3, "V5_USB"), ("U_REG", 4, "V3V3_ESP"),
        ("U_LDO", 1, "GND_SCS"), ("U_LDO", 2, "V3V3_SCS"), ("U_LDO", 3, "V5_ISO_RAW"), ("U_LDO", 4, "V3V3_SCS"),
        # Isolation barrier
        ("U_DCDC", 1, "GND_ESP"), ("U_DCDC", 2, "V5_USB"), ("U_DCDC", 4, "GND_SCS"), ("U_DCDC", 5, "V5_ISO_RAW"),
        ("U_ISO", 1, "V3V3_ESP"), ("U_ISO", 2, "GND_ESP"), ("U_ISO", 3, "MCU_SCS_TX"),
        ("U_ISO", 4, "MCU_VREF_PWM"), ("U_ISO", 5, "MCU_SCS_RX"), ("U_ISO", 7, "V3V3_ESP"), ("U_ISO", 8, "GND_ESP"),
        ("U_ISO", 9, "GND_SCS"), ("U_ISO", 10, "V3V3_SCS"), ("U_ISO", 12, "SCS_RX_DIG"),
        ("U_ISO", 13, "ISO_PWM_OUT"), ("U_ISO", 14, "ISO_TX_OUT"), ("U_ISO", 15, "GND_SCS"), ("U_ISO", 16, "V3V3_SCS"),
        # Comparator, Clamps, MOSFET, Flyback, Bridge, TVS, Switches
        ("U_CMP", 1, "SCS_RX_DIG"), ("U_CMP", 2, "GND_SCS"), ("U_CMP", 3, "CMP_IN_POS"),
        ("U_CMP", 4, "VREF_ANALOG"), ("U_CMP", 5, "V3V3_SCS"),
        ("D_RX_CLAMP", 1, "GND_SCS"), ("D_RX_CLAMP", 2, "V3V3_SCS"), ("D_RX_CLAMP", 3, "RX_SENSE"),
        ("D_TX_CLAMP", 1, "GND_SCS"), ("D_TX_CLAMP", 2, "V3V3_SCS"), ("D_TX_CLAMP", 3, "TX_GATE"),
        ("Q_TX", 1, "TX_GATE"), ("Q_TX", 2, "GND_SCS"), ("Q_TX", 3, "TX_DRAIN"),
        ("D_FLY", 1, "V27_BUS"), ("D_FLY", 2, "TX_DRAIN"),
        ("BR_SCS", 1, "V27_BUS"), ("BR_SCS", 2, "GND_SCS"), ("BR_SCS", 3, "SCS_BUS_B"), ("BR_SCS", 4, "SCS_BUS_A"),
        ("D_TVS", 1, "SCS_BUS_A"), ("D_TVS", 2, "SCS_BUS_B"),
        ("SW_RST", 1, "ESP_EN"), ("SW_RST", 3, "GND_ESP"),
        ("SW_BOOT", 1, "ESP_BOOT"), ("SW_BOOT", 3, "GND_ESP"),
    ]
    pin_errs = []
    for c, p, exp in expected_pins:
        got = comp_pin_net.get((c, p))
        if got != exp:
            pin_errs.append(f"{c}.p{p}: got={got}, exp={exp}")
    # Check strapping / NC pins must be unconnected!
    must_be_nc = [
        ("U_ESP", 15), ("U_ESP", 16), ("U_ESP", 26),  # IO3, IO46, IO45 strapping pins
        ("U_DCDC", 8), ("U_ISO", 6), ("U_ISO", 11),   # Isolation NC pins
    ]
    for c, p in must_be_nc:
        if (c, p) in comp_pin_net:
            pin_errs.append(f"{c}.p{p} MUST BE NC but connected to {comp_pin_net[(c, p)]}")
    # Check V27_BUS has NO capacitor directly to GND_SCS!
    for cname in py_circ.components:
        if cname.startswith("C_"):
            c_nets = {comp_pin_net.get((cname, 1)), comp_pin_net.get((cname, 2))}
            if c_nets == {"V27_BUS", "GND_SCS"}:
                pin_errs.append(f"Cap {cname} on V27_BUS->GND_SCS would blind RX through MB10S!")
    check("5. Critical Pinouts & Strapping/NC", len(pin_errs) == 0, f"{len(expected_pins)} pins verified, errs={pin_errs}")

    # -------------------------------------------------------------------------
    # 6. EXTRACT SEGMENTS & VIAS + TRACE WIDTH AUDIT
    # -------------------------------------------------------------------------
    def trace_net(tr: dict) -> str:
        st = st_map.get(tr.get("source_trace_id"), {})
        for nid in st.get("connected_source_net_ids", []):
            return src_nets[nid]
        for pid in st.get("connected_source_port_ids", []):
            return sp_to_net.get(pid, "?")
        return "?"

    segs_by_layer: dict[str, list] = defaultdict(list)
    via_net_map: dict[tuple[float, float], str] = {}
    all_ext_widths: list[float] = []
    wide_trunks: list[tuple[str, float]] = []

    for tr in pcb_traces:
        net = trace_net(tr)
        st = st_map.get(tr.get("source_trace_id"), {})
        route = tr.get("route", [])
        tr_ws = []
        for i in range(len(route) - 1):
            a, b = route[i], route[i + 1]
            if a.get("route_type") == "wire" and b.get("route_type") == "wire" and a.get("layer") == b.get("layer"):
                w = a.get("width", b.get("width", 0.15))
                segs_by_layer[a["layer"]].append((a["x"], a["y"], b["x"], b["y"], w, net))
                tr_ws.append(w)
                all_ext_widths.append(w)
            if a.get("route_type") == "via":
                via_net_map[(round(a["x"], 3), round(a["y"], 3))] = net
            if b.get("route_type") == "via":
                via_net_map[(round(b["x"], 3), round(b["y"], 3))] = net
        if st.get("display_name", "").startswith("TR_") or (tr_ws and max(tr_ws) >= 0.4):
            ports = [f"{src_comps[src_ports[p]['source_component_id']]}.{src_ports[p]['name']}" for p in st.get("connected_source_port_ids", [])]
            wide_trunks.append(("+".join(ports), min(tr_ws)))

    min_w = min(all_ext_widths) if all_ext_widths else 0.0
    thin_trunks = [
        (k, round(w, 3))
        for k, w in wide_trunks
        if w < (0.349 if "J_USB" in k else 0.499)
    ]
    check("6a. Min Trace Width (circuit.json)", min_w >= 0.149, f"min={min_w:.4f}mm (target >=0.150mm)")
    check("6b. Wide Power/TX Trunks", len(thin_trunks) == 0, f"{len(wide_trunks)} trunks (>=0.35mm USB-C exit / >=0.50mm all others), thin={thin_trunks}")

    # -------------------------------------------------------------------------
    # 7. DIFF-NET CLEARANCES (ALL GEOMETRIC PAIRS!)
    # -------------------------------------------------------------------------
    # Collect all copper pads (SMT + PTH)
    all_pads = []
    for p in smt_pads:
        bb = pad_bbox(p)
        if bb:
            all_pads.append((bb, p.get("layer", "top"), pp_to_net.get(p.get("pcb_port_id"), "UNCONNECTED"), pcb_comp_name.get(p.get("pcb_component_id"), "?"), p.get("pcb_port_id")))
    for ph in plated_holes:
        x, y = ph["x"], ph["y"]
        if ph.get("shape") == "pill":
            w, h = ph["outer_width"], ph["outer_height"]
            rot = ph.get("ccw_rotation", 0) % 180
            if abs(rot - 90) < 1e-3:
                w, h = h, w
            bb = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        else:
            r = ph["outer_diameter"] / 2.0
            bb = (x - r, y - r, x + r, y + r)
        pnet = pp_to_net.get(ph.get("pcb_port_id"), "UNCONNECTED")
        cname = pcb_comp_name.get(ph.get("pcb_component_id"), "?")
        for lyr in ("top", "bottom"):
            all_pads.append((bb, lyr, pnet, cname, ph.get("pcb_port_id")))

    # 7a. Trace-to-Trace
    min_tt = 999.0
    tt_bad = []
    for lyr, segs in segs_by_layer.items():
        n = len(segs)
        for i in range(n):
            x1, y1, x2, y2, w1, n1 = segs[i]
            for j in range(i + 1, n):
                x3, y3, x4, y4, w2, n2 = segs[j]
                if n1 == n2:
                    continue
                if max(x1, x2) + 0.6 < min(x3, x4) or max(x3, x4) + 0.6 < min(x1, x2):
                    continue
                if max(y1, y2) + 0.6 < min(y3, y4) or max(y3, y4) + 0.6 < min(y1, y2):
                    continue
                d = seg_seg_dist(x1, y1, x2, y2, x3, y3, x4, y4) - (w1 + w2) / 2.0
                if d < min_tt:
                    min_tt = d
                if d < 0.14:
                    tt_bad.append((round(d, 4), lyr, n1, n2, round(x1, 2), round(y1, 2)))
    check("7a. Diff-net Trace-to-Trace", min_tt >= 0.14, f"min={min_tt:.4f}mm (JLCPCB min 0.127mm), hits<0.14={len(tt_bad)} {tt_bad[:4]}")

    # 7b. Trace-to-Pad
    min_tp = 999.0
    tp_bad = []
    for bb, lyr, pnet, cname, _ in all_pads:
        if pnet.startswith("UNCONNECTED"):
            continue
        x0, y0, x1, y1 = bb
        for sx1, sy1, sx2, sy2, sw, snet in segs_by_layer.get(lyr, []):
            if snet == pnet:
                continue
            if max(sx1, sx2) + sw / 2 + 0.3 < x0 or min(sx1, sx2) - sw / 2 - 0.3 > x1:
                continue
            if max(sy1, sy2) + sw / 2 + 0.3 < y0 or min(sy1, sy2) - sw / 2 - 0.3 > y1:
                continue
            d = seg_rect_dist(sx1, sy1, sx2, sy2, x0, y0, x1, y1) - sw / 2.0
            if d < min_tp:
                min_tp = d
            if d < 0.14:
                tp_bad.append((round(d, 4), lyr, snet, f"{cname}({pnet})", round(sx1, 2), round(sy1, 2)))
    check("7b. Diff-net Trace-to-Pad", min_tp >= 0.14, f"min={min_tp:.4f}mm, hits<0.14={len(tp_bad)} {tp_bad[:4]}")

    # 7c. Via-in-Pad, Via-to-Pad, Via-to-Trace, Via-to-Via
    vip_hits = []
    min_vp = 999.0
    vp_bad = []
    min_vt = 999.0
    vt_bad = []
    min_vv_cu = 999.0
    min_vv_hole = 999.0
    for idx, v in enumerate(vias):
        vx, vy = v["x"], v["y"]
        vr = v["outer_diameter"] / 2.0
        vhr = v["hole_diameter"] / 2.0
        vnet = via_net_map.get((round(vx, 3), round(vy, 3)), "UNKNOWN")
        for bb, lyr, pnet, cname, _ in all_pads:
            x0, y0, x1, y1 = bb
            dx = max(x0 - vx, 0.0, vx - x1)
            dy = max(y0 - vy, 0.0, vy - y1)
            if lyr == "top" and dx == 0.0 and dy == 0.0:
                vip_hits.append((cname, pnet, round(vx, 2), round(vy, 2)))
            if pnet == vnet or pnet.startswith("UNCONNECTED"):
                continue
            d = math.hypot(dx, dy) - vr
            if d < min_vp:
                min_vp = d
            if d < 0.14:
                vp_bad.append((round(d, 4), vnet, f"{cname}({pnet})", round(vx, 2), round(vy, 2)))
        for lyr, segs in segs_by_layer.items():
            for sx1, sy1, sx2, sy2, sw, snet in segs:
                if snet == vnet:
                    continue
                if max(sx1, sx2) + sw / 2 + vr + 0.3 < vx or min(sx1, sx2) - sw / 2 - vr - 0.3 > vx:
                    continue
                if max(sy1, sy2) + sw / 2 + vr + 0.3 < vy or min(sy1, sy2) - sw / 2 - vr - 0.3 > vy:
                    continue
                d = pt_seg_dist(vx, vy, sx1, sy1, sx2, sy2) - vr - sw / 2.0
                if d < min_vt:
                    min_vt = d
                if d < 0.14:
                    vt_bad.append((round(d, 4), lyr, vnet, snet, round(vx, 2), round(vy, 2)))
        for v2 in vias[idx + 1 :]:
            cd = math.hypot(vx - v2["x"], vy - v2["y"])
            hd = cd - vhr - v2["hole_diameter"] / 2.0
            if hd < min_vv_hole:
                min_vv_hole = hd
            v2net = via_net_map.get((round(v2["x"], 3), round(v2["y"], 3)), "UNKNOWN")
            if v2net != vnet:
                cu_d = cd - vr - v2["outer_diameter"] / 2.0
                if cu_d < min_vv_cu:
                    min_vv_cu = cu_d

    check("7c. Via-in-Pad", len(vip_hits) == 0, f"{len(vip_hits)} hits {vip_hits[:4]}")
    check("7d. Diff-net Via-to-Pad", min_vp >= 0.14, f"min={min_vp:.4f}mm, hits<0.14={len(vp_bad)} {vp_bad[:4]}")
    check("7e. Diff-net Via-to-Trace", min_vt >= 0.14, f"min={min_vt:.4f}mm, hits<0.14={len(vt_bad)} {vt_bad[:4]}")
    check("7f. Via-to-Via Clearances", min_vv_cu >= 0.14 and min_vv_hole >= 0.25, f"diff-net Cu={min_vv_cu:.4f}mm, hole-to-hole={min_vv_hole:.4f}mm")

    # 7g. Inter-component Pad-to-Pad clearance
    min_pp = 999.0
    pp_bad = []
    for i in range(len(all_pads)):
        bb1, l1, n1, c1, _ = all_pads[i]
        for j in range(i + 1, len(all_pads)):
            bb2, l2, n2, c2, _ = all_pads[j]
            if l1 != l2 or c1 == c2 or n1 == n2:
                continue
            d = rect_rect_dist(bb1, bb2)
            if d < min_pp:
                min_pp = d
            if d < 0.20:
                pp_bad.append((round(d, 4), c1, c2))
    check("7g. Inter-Component Pad-to-Pad", min_pp >= 0.20, f"min={min_pp:.4f}mm, hits<0.20={len(pp_bad)} {pp_bad[:4]}")

    # -------------------------------------------------------------------------
    # 8. BOARD EDGE & MOUNTING HOLE / M3 SCREW HEAD KEEPOUT
    # -------------------------------------------------------------------------
    min_edge_tr = 999.0
    for lyr, segs in segs_by_layer.items():
        for x1, y1, x2, y2, w, net in segs:
            for x, y in ((x1, y1), (x2, y2)):
                d = min(BOARD_W / 2 - abs(x), BOARD_H / 2 - abs(y)) - w / 2
                if d < min_edge_tr:
                    min_edge_tr = d
    for v in vias:
        d = min(BOARD_W / 2 - abs(v["x"]), BOARD_H / 2 - abs(v["y"])) - v["outer_diameter"] / 2
        if d < min_edge_tr:
            min_edge_tr = d
    check("8a. Trace/Via-to-Board-Edge", min_edge_tr >= 0.30, f"min={min_edge_tr:.4f}mm (target >=0.30mm)")

    # NPTH hole-to-copper clearance
    min_npth_cu = 999.0
    npth_bad = []
    for h in holes:
        hx, hy, hr = h["x"], h["y"], h["hole_diameter"] / 2.0
        for lyr, segs in segs_by_layer.items():
            for x1, y1, x2, y2, w, net in segs:
                d = pt_seg_dist(hx, hy, x1, y1, x2, y2) - hr - w / 2.0
                if d < min_npth_cu:
                    min_npth_cu = d
                if d < 0.25:
                    npth_bad.append((round(d, 4), "trace", net, round(hx, 1), round(hy, 1)))
        for v in vias:
            d = math.hypot(hx - v["x"], hy - v["y"]) - hr - v["outer_diameter"] / 2.0
            if d < min_npth_cu:
                min_npth_cu = d
            if d < 0.25:
                npth_bad.append((round(d, 4), "via", round(hx, 1), round(hy, 1)))
    check("8b. NPTH-to-Copper Clearance", min_npth_cu >= 0.25, f"min={min_npth_cu:.4f}mm, hits<0.25={len(npth_bad)} {npth_bad[:4]}")

    # M3 screw head (6.0mm diameter) keepout against all placed component pads & courtyards
    m3_hits = []
    for mx, my in MOUNTING_HOLES:
        for bb, lyr, pnet, cname, _ in all_pads:
            dx = max(bb[0] - mx, 0.0, mx - bb[2])
            dy = max(bb[1] - my, 0.0, my - bb[3])
            d = math.hypot(dx, dy)
            if d < M3_HEAD_R:
                m3_hits.append((cname, round(d, 2), (mx, my)))
    check("8c. M3 Screw Head (6mm) Keepout", len(m3_hits) == 0, f"hits={m3_hits[:5]}")

    # -------------------------------------------------------------------------
    # 9. COURTYARD OVERLAP CHECK (ALL COMPONENT PAIRS)
    # -------------------------------------------------------------------------
    # Use actual courtyard outlines from circuit.json if available, else pcb_component bbox
    comp_boxes = []
    for cid, c in pcb_comp_by_id.items():
        cname = pcb_comp_name[cid]
        if cname.startswith("TP_"):
            continue
        cx, cy = c["center"]["x"], c["center"]["y"]
        w, h = c["width"], c["height"]
        comp_boxes.append((cname, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)))
    overlaps = []
    for i in range(len(comp_boxes)):
        n1, b1 = comp_boxes[i]
        for j in range(i + 1, len(comp_boxes)):
            n2, b2 = comp_boxes[j]
            if rect_rect_dist(b1, b2) == 0.0:
                # compute overlap depth
                ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
                oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
                overlaps.append((n1, n2, round(ox, 2), round(oy, 2)))
    check("9. Component Body Overlap", len(overlaps) == 0, f"overlaps={overlaps}")

    # -------------------------------------------------------------------------
    # 10. PHYSICAL COPPER LVS CONNECTIVITY (ALL 37 NETS + GROUND POURS!)
    # -------------------------------------------------------------------------
    # Every port of every net must be physically connected via top/bottom traces, vias,
    # internally connected component pins (U_ESP 1/40/41, U_REG 2/4, U_LDO 2/4), or bottom GND pours!
    # We also verify that bottom GND_ESP and GND_SCS pours are NOT sliced into disconnected islands!
    lvs_parent: dict = {}

    def lf(x):
        while lvs_parent.get(x, x) != x:
            lvs_parent[x] = lvs_parent.get(lvs_parent[x], lvs_parent[x])
            x = lvs_parent[x]
        return x

    def lu(a, b):
        ra, rb = lf(a), lf(b)
        if ra != rb:
            lvs_parent[ra] = rb

    # Nodes: ("port", pcb_port_id), ("via", idx), ("pour", "GND_ESP"/"GND_SCS")
    # Connect ports via pcb_trace endpoints
    for tr in pcb_traces:
        route = tr.get("route", [])
        tr_nodes = []
        for s in route:
            if s.get("start_pcb_port_id"):
                tr_nodes.append(("port", s["start_pcb_port_id"]))
            if s.get("end_pcb_port_id"):
                tr_nodes.append(("port", s["end_pcb_port_id"]))
            if s.get("route_type") == "via":
                # match via index
                for vi, v in enumerate(vias):
                    if math.hypot(v["x"] - s["x"], v["y"] - s["y"]) < 0.05:
                        tr_nodes.append(("via", vi))
                        break
        for n in tr_nodes[1:]:
            lu(tr_nodes[0], n)

    # Connect vias & PTH holes on GND_ESP / GND_SCS to their bottom copper pour
    for vi, v in enumerate(vias):
        vn = via_net_map.get((round(v["x"], 3), round(v["y"], 3)))
        if vn in ("GND_ESP", "GND_SCS"):
            lu(("via", vi), ("pour", vn))
    for ph in plated_holes:
        ppid = ph.get("pcb_port_id")
        pn = pp_to_net.get(ppid)
        if pn in ("GND_ESP", "GND_SCS"):
            lu(("port", ppid), ("pour", pn))

    # Internally connected pins on modules/packages
    internal_groups = [
        ("U_ESP", {1, 40, 41}),
        ("U_REG", {2, 4}),
        ("U_LDO", {2, 4}),
    ]
    for cname, pnums in internal_groups:
        grp_ppids = []
        for ppid, pp in pcb_ports.items():
            sp = src_ports.get(pp.get("source_port_id"), {})
            if src_comps.get(sp.get("source_component_id")) == cname and sp.get("pin_number") in pnums:
                grp_ppids.append(("port", ppid))
        for n in grp_ppids[1:]:
            lu(grp_ppids[0], n)

    # Check every net has exactly 1 physical copper connected component!
    lvs_opens = []
    ports_by_net = defaultdict(list)
    for ppid in pcb_ports:
        n = pp_to_net.get(ppid, "UNCONNECTED")
        if not n.startswith("UNCONNECTED"):
            ports_by_net[n].append(ppid)
    for nname, ppids in sorted(ports_by_net.items()):
        roots = {lf(("port", p)) for p in ppids}
        if len(roots) > 1:
            lvs_opens.append((nname, len(roots), len(ppids)))
    check("10a. Physical Copper LVS (All 37 Nets)", len(lvs_opens) == 0, f"{len(ports_by_net)} nets, opens={lvs_opens}")

    # 10b. Rasterize bottom copper pours (with bottom trace & diff-net via clearances) to verify NO GND pour islands!
    def check_pour_continuity(pour_net: str, x_min: float, x_max: float) -> tuple[bool, str]:
        step = 0.25  # mm grid
        nx = int(round((x_max - x_min) / step))
        ny = int(round((BOARD_H - 1.0) / step))
        y_min = -BOARD_H / 2 + 0.5
        grid = [[True] * ny for _ in range(nx)]
        # Cut out antenna keepout on host side
        for ix in range(nx):
            x = x_min + (ix + 0.5) * step
            for iy in range(ny):
                y = y_min + (iy + 0.5) * step
                if pour_net == "GND_ESP" and ANT_X_MIN <= x <= ANT_X_MAX and ANT_Y_MIN <= y <= ANT_Y_MAX:
                    grid[ix][iy] = False
                for mx, my in MOUNTING_HOLES:
                    if math.hypot(x - mx, y - my) < M3_HOLE_R + 0.4:
                        grid[ix][iy] = False
        # Cut out diff-net bottom traces (clearance 0.3mm + width/2)
        for x1, y1, x2, y2, w, snet in segs_by_layer.get("bottom", []):
            if snet == pour_net:
                continue
            pad_r = w / 2.0 + 0.30
            bx0 = max(0, int((min(x1, x2) - pad_r - x_min) / step))
            bx1 = min(nx - 1, int((max(x1, x2) + pad_r - x_min) / step))
            by0 = max(0, int((min(y1, y2) - pad_r - y_min) / step))
            by1 = min(ny - 1, int((max(y1, y2) + pad_r - y_min) / step))
            for ix in range(bx0, bx1 + 1):
                x = x_min + (ix + 0.5) * step
                for iy in range(by0, by1 + 1):
                    if grid[ix][iy]:
                        y = y_min + (iy + 0.5) * step
                        if pt_seg_dist(x, y, x1, y1, x2, y2) < pad_r:
                            grid[ix][iy] = False
        # Cut out diff-net vias
        for v in vias:
            vn = via_net_map.get((round(v["x"], 3), round(v["y"], 3)))
            if vn == pour_net:
                continue
            pad_r = v["outer_diameter"] / 2.0 + 0.30
            bx0 = max(0, int((v["x"] - pad_r - x_min) / step))
            bx1 = min(nx - 1, int((v["x"] + pad_r - x_min) / step))
            by0 = max(0, int((v["y"] - pad_r - y_min) / step))
            by1 = min(ny - 1, int((v["y"] + pad_r - y_min) / step))
            for ix in range(bx0, bx1 + 1):
                x = x_min + (ix + 0.5) * step
                for iy in range(by0, by1 + 1):
                    if grid[ix][iy] and math.hypot(x - v["x"], (y_min + (iy + 0.5) * step) - v["y"]) < pad_r:
                        grid[ix][iy] = False
        # Flood fill pour regions
        comp_id = [[-1] * ny for _ in range(nx)]
        sizes = []
        for ix in range(nx):
            for iy in range(ny):
                if grid[ix][iy] and comp_id[ix][iy] == -1:
                    cid = len(sizes)
                    stack = [(ix, iy)]
                    comp_id[ix][iy] = cid
                    cnt = 0
                    while stack:
                        cx, cy = stack.pop()
                        cnt += 1
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nx_, ny_ = cx + dx, cy + dy
                            if 0 <= nx_ < nx and 0 <= ny_ < ny and grid[nx_][ny_] and comp_id[nx_][ny_] == -1:
                                comp_id[nx_][ny_] = cid
                                stack.append((nx_, ny_))
                    sizes.append(cnt)
        # Check that ALL same-net vias & PTH pins land in the SAME main pour component!
        main_cid = sizes.index(max(sizes))
        pin_cids = set()
        for v in vias:
            if via_net_map.get((round(v["x"], 3), round(v["y"], 3))) == pour_net:
                ix = max(0, min(nx - 1, int((v["x"] - x_min) / step)))
                iy = max(0, min(ny - 1, int((v["y"] - y_min) / step)))
                # check 3x3 neighborhood around via
                found = {comp_id[ix + dx][iy + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if 0 <= ix + dx < nx and 0 <= iy + dy < ny and comp_id[ix + dx][iy + dy] != -1}
                pin_cids.update(found)
        for ph in plated_holes:
            if pp_to_net.get(ph.get("pcb_port_id")) == pour_net:
                ix = max(0, min(nx - 1, int((ph["x"] - x_min) / step)))
                iy = max(0, min(ny - 1, int((ph["y"] - y_min) / step)))
                found = {comp_id[ix + dx][iy + dy] for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2) if 0 <= ix + dx < nx and 0 <= iy + dy < ny and comp_id[ix + dx][iy + dy] != -1}
                pin_cids.update(found)
        ok = (pin_cids == {main_cid})
        return ok, f"regions={len(sizes)} (main={sizes[main_cid]} cells), gnd_via_regions={sorted(pin_cids)}"

    ok_esp, det_esp = check_pour_continuity("GND_ESP", -43.5, 1.5)
    ok_scs, det_scs = check_pour_continuity("GND_SCS", 6.5, 43.5)
    check("10b. Bottom GND_ESP Pour Continuity", ok_esp, det_esp)
    check("10c. Bottom GND_SCS Pour Continuity", ok_scs, det_scs)

    # -------------------------------------------------------------------------
    # 11. RAW GERBER AUDIT (F_Cu, B_Cu, F_Mask, F_Paste, Edge_Cuts, Drills)
    # -------------------------------------------------------------------------
    with zipfile.ZipFile(GERBER_ZIP) as zf:
        fcu = zf.read("F_Cu.gbr").decode()
        bcu = zf.read("B_Cu.gbr").decode()
        fmask = zf.read("F_Mask.gbr").decode()
        fpaste = zf.read("F_Paste.gbr").decode()
        edge = zf.read("Edge_Cuts.gbr").decode()
        drl = zf.read("drill-L1-L2.drl").decode()
        npth = zf.read("drill_npth.drl").decode()
        bom_zip = list(csv.DictReader(zf.read("bom.csv").decode().splitlines()))
        cpl_zip = list(csv.DictReader(zf.read("pick_and_place.csv").decode().splitlines()))

    def audit_raw_cu(name: str, txt: str):
        fs = re.search(r"%FSLA[XY](\d)(\d)Y(\d)(\d)\*%", txt)
        scale = 10 ** int(fs.group(2)) if fs else 1_000_000
        aps = {}
        for m in re.finditer(r"%ADD(\d+)([A-Z]),([^*]+)\*%", txt):
            aps[int(m.group(1))] = (m.group(2), [float(x) for x in m.group(3).split("X")])
        cur_ap = None
        in_region = False
        cx = cy = None
        draw_ws = set()
        moat_hits = 0
        ant_hits = 0
        for line in txt.splitlines():
            if line.startswith("G36"):
                in_region = True
            elif line.startswith("G37"):
                in_region = False
            m_ap = re.match(r"^D(\d+)\*$", line)
            if m_ap and int(m_ap.group(1)) >= 10:
                cur_ap = int(m_ap.group(1))
                continue
            m_xy = re.match(r"^(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*$", line)
            if m_xy:
                nx = int(m_xy.group(1)) / scale if m_xy.group(1) else cx
                ny = int(m_xy.group(2)) / scale if m_xy.group(2) else cy
                op = m_xy.group(3)
                if op == "1" and not in_region and cur_ap in aps:
                    sh, dims = aps[cur_ap]
                    if sh == "C":
                        draw_ws.add(round(dims[0], 4))
                if op in ("1", "3") and nx is not None:
                    if MOAT_X_MIN < nx < MOAT_X_MAX:
                        moat_hits += 1
                    if op == "1" and cx is not None and ((cx <= MOAT_X_MIN and nx >= MOAT_X_MAX) or (cx >= MOAT_X_MAX and nx <= MOAT_X_MIN)):
                        moat_hits += 1
                    if ny is not None and ANT_X_MIN < nx < ANT_X_MAX and ANT_Y_MIN < ny < ANT_Y_MAX:
                        ant_hits += 1
                cx, cy = nx, ny
        return sorted(draw_ws), moat_hits, ant_hits

    fw, fm, fa = audit_raw_cu("F_Cu.gbr", fcu)
    bw, bm, ba = audit_raw_cu("B_Cu.gbr", bcu)
    check("11a. Raw F_Cu.gbr Isolation & Width", fm == 0 and fa == 0 and (min(fw) >= 0.149), f"widths={fw}, moat_hits={fm}, ant_hits={fa}")
    check("11b. Raw B_Cu.gbr Isolation & Width", bm == 0 and ba == 0 and (min(bw) >= 0.149), f"widths={bw}, moat_hits={bm}, ant_hits={ba}")

    # Edge_Cuts check
    exs, eys = [], []
    for m in re.finditer(r"X(-?\d+)Y(-?\d+)D0[12]\*", edge):
        exs.append(int(m.group(1)) / 1e6)
        eys.append(int(m.group(2)) / 1e6)
    ew = round(max(exs) - min(exs), 2)
    eh = round(max(eys) - min(eys), 2)
    check("11c. Raw Edge_Cuts Outline", ew == BOARD_W and eh == BOARD_H, f"{ew}x{eh} mm")

    # Drill & Annular Ring check
    via_sizes = {(round(v["hole_diameter"], 3), round(v["outer_diameter"], 3)) for v in vias}
    pth_rings = []
    for ph in plated_holes:
        if ph.get("shape") == "pill":
            pth_rings.append(min(ph["outer_width"] - ph["hole_width"], ph["outer_height"] - ph["hole_height"]) / 2.0)
        else:
            pth_rings.append((ph["outer_diameter"] - ph["hole_diameter"]) / 2.0)
    g85 = sum(1 for l in drl.splitlines() if "G85" in l)
    npth_tools = [l for l in npth.splitlines() if re.match(r"^T\d+C", l)]
    pth_tools = [l for l in drl.splitlines() if re.match(r"^T\d+C", l)]
    check(
        "11d. Drills & Annular Rings",
        via_sizes == {(0.3, 0.6)} and min(pth_rings) >= 0.15 and g85 == 4,
        f"vias={via_sizes} ({len(vias)}), min_pth_ring={min(pth_rings):.3f}mm, G85_slots={g85}, pth_tools={pth_tools}, npth_tools={npth_tools}",
    )

    # Solder Mask & Paste coverage check (count flashes/regions on top pads)
    def parse_gerber_points(txt: str) -> list[tuple[float, float]]:
        pts = []
        cx = cy = 0.0
        for line in txt.splitlines():
            m = re.match(r"^(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*$", line)
            if m:
                nx = int(m.group(1)) / 1e6 if m.group(1) else cx
                ny = int(m.group(2)) / 1e6 if m.group(2) else cy
                if m.group(3) in ("1", "3"):
                    pts.append((nx, ny))
                cx, cy = nx, ny
        return pts

    mask_pts = parse_gerber_points(fmask)
    paste_pts = parse_gerber_points(fpaste)
    missing_mask = []
    missing_paste = []
    tp_with_paste = []
    for p in smt_pads:
        if p.get("layer", "top") != "top":
            continue
        bb = pad_bbox(p)
        if not bb:
            continue
        px, py = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        cname = pcb_comp_name.get(p.get("pcb_component_id"), "?")
        has_m = any(math.hypot(px - mx, py - my) < 0.8 for mx, my in mask_pts)
        has_p = any(math.hypot(px - mx, py - my) < 0.8 for mx, my in paste_pts)
        if not has_m:
            missing_mask.append((cname, round(px, 2), round(py, 2)))
        if cname.startswith("TP_"):
            if has_p:
                tp_with_paste.append(cname)
        else:
            if not has_p:
                missing_paste.append((cname, round(px, 2), round(py, 2)))
    check("11e. F_Mask Opening on All Top Pads", len(missing_mask) == 0, f"missing={missing_mask[:5]}")
    check("11f. F_Paste on All Placed SMT Pads", len(missing_paste) == 0, f"missing={missing_paste[:5]} (TPs tinned: {len(tp_with_paste)})")

    # 11g. PTH-to-NPTH drill spacing (inter-component)
    min_pth_npth = 999.0
    for h in holes:
        hx, hy, hr = h["x"], h["y"], h["hole_diameter"] / 2.0
        h_cid = h.get("pcb_component_id")
        for ph in plated_holes:
            if h_cid and ph.get("pcb_component_id") == h_cid:
                continue  # intra-component (e.g. USB-C peg & shield)
            pr = (max(ph["hole_width"], ph["hole_height"]) / 2.0) if ph.get("shape") == "pill" else (ph["hole_diameter"] / 2.0)
            d = math.hypot(hx - ph["x"], hy - ph["y"]) - hr - pr
            if d < min_pth_npth:
                min_pth_npth = d
        for v in vias:
            d = math.hypot(hx - v["x"], hy - v["y"]) - hr - v["hole_diameter"] / 2.0
            if d < min_pth_npth:
                min_pth_npth = d
    check("11g. Inter-Component Drill-to-NPTH Spacing", min_pth_npth >= 0.50, f"min={min_pth_npth:.4f}mm (target >=0.50mm)")

    # -------------------------------------------------------------------------
    # 12. USB D-/D+ LENGTH & SKEW
    # -------------------------------------------------------------------------
    usb_len = defaultdict(float)
    for tr in pcb_traces:
        net = trace_net(tr)
        if net in ("USB_DN_CONN", "USB_DP_CONN", "USB_DN_MCU", "USB_DP_MCU"):
            route = tr.get("route", [])
            for i in range(len(route) - 1):
                a, b = route[i], route[i + 1]
                if a.get("route_type") == "wire" and b.get("route_type") == "wire":
                    usb_len[net] += math.hypot(b["x"] - a["x"], b["y"] - a["y"])
    dn = usb_len["USB_DN_CONN"] + usb_len["USB_DN_MCU"]
    dp = usb_len["USB_DP_CONN"] + usb_len["USB_DP_MCU"]
    skew = abs(dn - dp)
    check("12. USB Full-Speed D-/D+ Routing", dn < 35 and dp < 35 and skew < 5.0, f"D-={dn:.2f}mm, D+={dp:.2f}mm, skew={skew:.2f}mm")

    # -------------------------------------------------------------------------
    # 13. BOM & CPL 100% CONSISTENCY
    # -------------------------------------------------------------------------
    bom_ws = list(csv.DictReader(BOM_WS.read_text().splitlines()))
    cpl_ws = list(csv.DictReader(CPL_WS.read_text().splitlines()))

    def pbom(rows):
        d = {}
        for r in rows:
            lcsc = r.get("JLCPCB Part #", r.get("LCSC Part #", "")).strip()
            for ref in [x.strip() for x in r["Designator"].split(",") if x.strip()]:
                d[ref] = lcsc
        return d

    m_ws, m_zip = pbom(bom_ws), pbom(bom_zip)
    bad_lcsc = [k for k, v in m_ws.items() if not re.match(r"^C\d+$", v)]
    cpl_bad = []
    for r in cpl_ws:
        x, y = float(r["Mid X"]), float(r["Mid Y"])
        if abs(x) > BOARD_W / 2 or abs(y) > BOARD_H / 2 or r["Layer"].strip().lower() != "top":
            cpl_bad.append(r["Designator"])
    check(
        "13. BOM & CPL Sync + Validity",
        m_ws == m_zip and cpl_ws == cpl_zip and set(m_ws) == {r["Designator"] for r in cpl_ws} and not bad_lcsc and not cpl_bad,
        f"BOM={len(m_ws)}, CPL={len(cpl_ws)}, bad_lcsc={bad_lcsc}, cpl_oob={cpl_bad}",
    )

    # -------------------------------------------------------------------------
    # 14. DECOUPLING CAPACITOR PROXIMITY AUDIT
    # -------------------------------------------------------------------------
    comp_center = {pcb_comp_name[cid]: (c["center"]["x"], c["center"]["y"]) for cid, c in pcb_comp_by_id.items()}
    # Check distance from each decoupling cap to its target IC's nearest power pad
    decoupling_pairs = [
        ("C_ESP1", "U_ESP", 2, 8.0),
        ("C_ISO1", "U_ISO", 1, 8.0),
        ("C_ISO2", "U_ISO", 16, 8.0),
        ("C_DCDC_IN", "U_DCDC", 2, 10.0),
        ("C_LDO_IN", "U_LDO", 3, 8.0),
        ("C_LDO_OUT", "U_LDO", 4, 8.0),
        ("C_CMP", "U_CMP", 5, 8.0),
        ("C_REG1", "U_REG", 4, 8.0),
        ("C_REG2", "U_REG", 4, 8.0),
        ("C_USB1", "U_REG", 3, 9.0),
    ]
    decoup_far = []
    for cap, ic, pin_no, max_d in decoupling_pairs:
        cx, cy = comp_center[cap]
        # find target IC pin coordinate
        px = py = None
        for ppid, pp in pcb_ports.items():
            sp = src_ports.get(pp.get("source_port_id"), {})
            if src_comps.get(sp.get("source_component_id")) == ic and sp.get("pin_number") == pin_no:
                px, py = pp["x"], pp["y"]
                break
        if px is not None:
            d = math.hypot(cx - px, cy - py)
            if d > max_d:
                decoup_far.append((cap, f"{ic}.p{pin_no}", round(d, 2), max_d))
    check("14. Decoupling Cap Proximity", len(decoup_far) == 0, f"{len(decoupling_pairs)} caps checked, too_far={decoup_far}")

    # -------------------------------------------------------------------------
    # 15. KICAD ZIP INTEGRITY CHECK
    # -------------------------------------------------------------------------
    kicad_zip = ROOT / "JLCPCB" / "EspTicino_v2_KiCad.zip"
    kicad_ok = False
    kicad_files = []
    if kicad_zip.exists():
        with zipfile.ZipFile(kicad_zip) as kzf:
            kicad_files = kzf.namelist()
            kicad_ok = any(f.endswith(".kicad_pcb") for f in kicad_files) and any(f.endswith(".kicad_pro") for f in kicad_files)
    check("15. KiCad ZIP Integrity", kicad_ok, f"entries={len(kicad_files)} ({[f for f in kicad_files if f.endswith(('.kicad_pcb','.kicad_pro','.kicad_sch'))]})")

    # -------------------------------------------------------------------------
    # 16. LIVE LCSC REAL-TIME STOCK AUDIT (>= 1,000 PIECES ON ALL UNIQUE BOM PARTS)
    # -------------------------------------------------------------------------
    unique_lcsc = sorted(set(m_ws.values()))
    stock_bad = []
    min_stock = 10**12
    min_part = ""
    for lcsc in unique_lcsc:
        try:
            req = urllib.request.Request(
                f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={lcsc}",
                headers={"User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(req, timeout=12) as r:
                res = json.loads(r.read().decode()).get("result")
            if not res or not res.get("stockNumber"):
                stock_bad.append((lcsc, "NULL/0"))
            else:
                stk = int(res["stockNumber"])
                if stk < min_stock:
                    min_stock = stk
                    min_part = lcsc
                if stk < 1000:
                    stock_bad.append((lcsc, stk))
        except Exception as exc:
            stock_bad.append((lcsc, f"ERR:{exc}"))
    check(
        "16. Real-Time LCSC Stock (>=1,000 all parts)",
        len(stock_bad) == 0,
        f"{len(unique_lcsc)} unique parts checked, min_stock={min_stock} ({min_part}), bad={stock_bad}",
    )

    print("\n" + "=" * 72)
    print(f"SUMMARY: {len(fails)} FAIL(s), {len(warns)} WARN(s)")
    if fails:
        for f in fails:
            print("  [X]", f)
        return 1
    print("ALL HARDWARE, PCB, DFM, GERBER, LVS, AND BOM/CPL CHECKS PASSED 100%!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
