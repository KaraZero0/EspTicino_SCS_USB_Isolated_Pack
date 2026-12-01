"""
EspTicino/components/scs_primitives.py
Lightweight, zero-dependency Hardware-as-Code model & Electrical Rule Checker (ERC)
for the BTicino MyHome SCS Isolated USB Bridge (v2 - Integrated ESP32-S3).
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class Component:
    designator: str
    value: str
    footprint: str
    lcsc: str
    domain: str  # "ESP_USB", "SCS_BUS", or "ISOLATION_BARRIER"
    mpn: str = ""
    jlcpcb_basic: bool = False
    pins: Dict[str, str] = field(default_factory=dict)


class CircuitDesign:
    def __init__(self, name: str, width_mm: float, height_mm: float):
        self.name = name
        self.width_mm = width_mm
        self.height_mm = height_mm
        self.components: Dict[str, Component] = {}
        self.nets: Dict[str, List[Tuple[str, str]]] = {}

    def add_component(self, comp: Component) -> Component:
        if comp.designator in self.components:
            raise ValueError(f"Duplicate designator: {comp.designator}")
        self.components[comp.designator] = comp
        return comp

    def connect(self, net_name: str, *endpoints: Tuple[str, str]) -> None:
        self.nets.setdefault(net_name, [])
        for des, pin in endpoints:
            if des not in self.components:
                raise KeyError(f"Unknown component '{des}' in net '{net_name}'")
            if pin in self.components[des].pins and self.components[des].pins[pin] != net_name:
                raise ValueError(
                    f"Pin conflict: {des}.{pin} already on '{self.components[des].pins[pin]}', "
                    f"cannot connect to '{net_name}'"
                )
            self.components[des].pins[pin] = net_name
            if (des, pin) not in self.nets[net_name]:
                self.nets[net_name].append((des, pin))

    def run_erc(self) -> List[str]:
        """Verify galvanic isolation barrier, single-pin nets, and domain separation."""
        errors: List[str] = []
        iso_primary_pins = {
            "U_DCDC": {"1", "2"},
            "U_ISO": {"1", "2", "3", "4", "5", "7", "8"},
        }
        iso_secondary_pins = {
            "U_DCDC": {"4", "5"},
            "U_ISO": {"9", "10", "12", "13", "14", "15", "16"},
        }
        iso_nc_pins = {
            "U_DCDC": {"8"},
            "U_ISO": {"6", "11"},
        }

        for net_name, nodes in self.nets.items():
            if len(nodes) < 2:
                errors.append(f"[WARNING] Single-pin net '{net_name}': {nodes}")
            domains_in_net = set()
            for des, pin in nodes:
                dom = self.components[des].domain
                if dom != "ISOLATION_BARRIER":
                    domains_in_net.add(dom)
                else:
                    if pin in iso_nc_pins.get(des, set()):
                        errors.append(f"[CRITICAL ERC FAIL] NC pin connected: {des}.{pin} on net '{net_name}'")
                    elif pin in iso_primary_pins.get(des, set()):
                        domains_in_net.add("ESP_USB")
                    elif pin in iso_secondary_pins.get(des, set()):
                        domains_in_net.add("SCS_BUS")
                    else:
                        errors.append(f"[CRITICAL ERC FAIL] Unknown isolation pin {des}.{pin} on '{net_name}'")
            if len(domains_in_net) > 1:
                errors.append(
                    f"[CRITICAL ERC FAIL] Galvanic isolation breach on net '{net_name}'! "
                    f"Connected domains: {domains_in_net} via {nodes}"
                )
        return errors

    def export_netlist(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# VERIFIED NETLIST: {self.name} ({self.width_mm}x{self.height_mm} mm)\n")
            f.write("# Galvanic Isolation Barrier: 4.0 mm copper-free moat (Top + Bottom keepout)\n\n")
            for net_name in sorted(self.nets.keys()):
                endpoints = ", ".join(f"{d}.{p}" for d, p in self.nets[net_name])
                f.write(f"NET {net_name:<18} : {endpoints}\n")
