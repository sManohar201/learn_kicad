"""Shared bits for the build_level_NN.py scripts: footprints + boilerplate."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kisch import Sheet, write_project  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))

# --- footprints we use a lot
R0402 = "Resistor_SMD:R_0402_1005Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"
LED0603 = "LED_SMD:LED_0603_1608Metric"
FB0603 = "Inductor_SMD:L_0603_1608Metric"
HDR = "Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical"
HDR2 = "Connector_PinHeader_2.54mm:PinHeader_2x%02d_P2.54mm_Vertical"


class Level:
    """with Level(1, "level_01_555", "Level 1 - 555 blinker", [...]) as s: ..."""

    def __init__(self, num, folder, title, comments=(), paper="A4"):
        self.name = "level_%02d" % num
        self.out = os.path.join(ROOT, folder)
        os.makedirs(self.out, exist_ok=True)
        self.sheet = Sheet(self.name, title=title, comments=list(comments), paper=paper)

    def __enter__(self):
        return self.sheet

    def __exit__(self, *exc):
        if exc[0]:
            return False
        self.sheet.save(os.path.join(self.out, self.name + ".kicad_sch"))
        if not os.path.exists(os.path.join(self.out, self.name + ".kicad_pro")):
            write_project(self.out, self.name)
        if any(lid.startswith("Course:") for lid in self.sheet.libs):
            from jetson import write_library
            write_library(ROOT)
            with open(os.path.join(self.out, "sym-lib-table"), "w", encoding="utf-8", newline="\n") as f:
                f.write('(sym_lib_table\n\t(version 7)\n\t(lib (name "Course") (type "KiCad") '
                        '(uri "${KIPRJMOD}/../_lib/course.kicad_sym") (options "") '
                        '(descr "Course symbols (Jetson module)"))\n)\n')
        print("wrote", self.out, "paper", self.sheet.paper)
        return False


def R(s, ref, val, a, b, fp=R0603):
    """Two-pin helper: R/C/L/FB between nets a and b."""
    p = s.add("Device:R", ref, val, fp=fp)
    s.tie(p, {"1": a, "2": b})
    return p


def C(s, ref, val, a, b="GND", fp=C0603):
    p = s.add("Device:C", ref, val, fp=fp)
    s.tie(p, {"1": a, "2": b})
    return p


def CP(s, ref, val, a, b="GND", fp="Capacitor_SMD:CP_Elec_6.3x7.7"):
    p = s.add("Device:C_Polarized", ref, val, fp=fp)
    s.tie(p, {"1": a, "2": b})
    return p


def L(s, ref, val, a, b, fp):
    p = s.add("Device:L", ref, val, fp=fp)
    s.tie(p, {"1": a, "2": b})
    return p


def FB(s, ref, val, a, b, fp=FB0603):
    p = s.add("Device:FerriteBead_Small", ref, val, fp=fp)
    s.tie(p, {"1": a, "2": b})
    return p


def LED(s, ref, color, anode, cathode="GND", fp=LED0603):
    p = s.add("Device:LED", ref, color, fp=fp)
    s.tie(p, {"A": anode, "K": cathode})
    return p


def HEADER(s, ref, val, nets, fp=None):
    n = len(nets)
    p = s.add("Connector_Generic:Conn_01x%02d" % n, ref, val, fp=fp or HDR % n)
    s.tie(p, {str(i + 1): net for i, net in enumerate(nets)})
    return p


def jetson_slice(num, folder, title, comments, ties, units, build):
    """Levels 9-13: Jetson module + one interface. J2/C1/C2 = stand-in power input."""
    from jetson import add_jetson
    with Level(num, folder, title, comments) as s:
        s.group("Power in (stand-in for Level 14's power tree)")
        HEADER(s, "J2", "PWR", ["+5V", "+3V3", "GND", "GND"])
        C(s, "C1", "22u", "+5V", fp=C1206)
        C(s, "C2", "10u", "+3V3", fp=C0805)
        s.flag("+5V", "+3V3", "GND")
        add_jetson(s, dict(ties, VDD_IN="+5V", GND="GND", MP="GND"), units=["POWER"] + list(units))
        build(s)
