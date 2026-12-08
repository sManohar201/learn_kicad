"""Capstone: every slice from Levels 6, 9-14 on one Jetson Orin carrier board.

Reference designators are offset per section so you can tell where a part came from:
  1xx = DC input front end (L6)   2xx = power tree + control (L14)   3xx = Ethernet (L9)
  4xx = USB 3 (L10)               5xx = HDMI (L11)                    6xx = cameras (L12)
  7xx = M.2 (L13)                 J1  = the module
"""
from course import *  # noqa: F403
from jetson import add_jetson
from build_level_06 import build_frontend
from build_level_09 import eth_ties, build_ethernet
from build_level_10 import usb3_ties, build_usb3
from build_level_11 import hdmi_ties, build_hdmi
from build_level_12 import csi_ties, build_csi
from build_level_13 import m2_ties, build_m2
from build_level_14 import power_ties, build_power

SECTIONS = [
    (100, "DC IN", lambda s: build_frontend(s, load_switch=False, fan=False)),
    (200, "POWER", lambda s: build_power(s, vin="VIN_PROT")),
    (300, "ETHERNET", build_ethernet),
    (400, "USB3", build_usb3),
    (500, "HDMI", build_hdmi),
    (600, "CAMERAS", build_csi),
    (700, "M.2", build_m2),
]

with Level(15, "level_15_capstone", "Level 15 - CAPSTONE: Jetson Orin Nano/NX carrier board",
           ["9-20 V in, GbE, 2x USB 3, HDMI, 2x 4-lane CSI, M.2 Key M + Key E, recovery USB-C, fan, RTC",
            "Built from your Level 6 + 9-14 slices. Check everything against NVIDIA's design guide."]) as s:
    ties = {}
    for t in (power_ties(), eth_ties(), usb3_ties(), hdmi_ties(), csi_ties(), m2_ties()):
        clash = {k for k in set(ties) & set(t) if ties[k] != t[k]}
        assert not clash, clash
        ties.update(t)
    s.flag("VIN_RAW", "VIN_PROT", "GND")
    add_jetson(s, ties)
    for base, name, build in SECTIONS:
        s.ref_base, s.group_prefix = base, "[%s] " % name
        build(s)
    s.ref_base, s.group_prefix = 0, ""
