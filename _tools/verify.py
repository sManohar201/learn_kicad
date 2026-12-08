"""Verify a generated level: kicad-cli upgrade + ERC + netlist.

    python verify.py ../level_01_555            # summary
    python verify.py ../level_01_555 --nets     # also print every net

Prints ERC violations (grouped) and flags nets with only one pin.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict

CLI = r"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"


def run(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if r.returncode not in (0, 5):  # 5 = ERC violations found
        print(r.stdout, r.stderr)
    return r


def netlist(sch):
    out = os.path.join(tempfile.gettempdir(), "kc_verify.xml")
    run("sch", "export", "netlist", "--format", "kicadxml", "-o", out, sch)
    root = ET.parse(out).getroot()
    comps = {c.get("ref"): (c.findtext("value"), c.findtext("footprint")) for c in root.iter("comp")}
    nets = {}
    for n in root.iter("net"):
        nets[n.get("name")] = [(x.get("ref"), x.get("pin"), x.get("pinfunction") or "") for x in n.iter("node")]
    return comps, nets


def main(folder, show_nets=False):
    sch = glob.glob(os.path.join(folder, "*.kicad_sch"))[0]
    run("sch", "upgrade", "--force", sch)
    rpt = os.path.join(tempfile.gettempdir(), "kc_verify_erc.json")
    run("sch", "erc", "--format", "json", "--severity-all", "-o", rpt, sch)
    data = json.load(open(rpt, encoding="utf-8"))
    groups = defaultdict(list)
    for sheet in data.get("sheets", []):
        for v in sheet.get("violations", []):
            items = "; ".join(i.get("description", "") for i in v.get("items", []))
            groups[(v["severity"], v["type"])].append(items)
    comps, nets = netlist(sch)
    print("== %s: %d parts, %d nets" % (os.path.basename(sch), len(comps), len(nets)))
    missing_fp = [r for r, (v, fp) in comps.items() if not fp]
    if missing_fp:
        print("!! no footprint:", missing_fp)
    for (sev, typ), lst in sorted(groups.items()):
        print("ERC %-7s %-28s x%d" % (sev, typ, len(lst)))
        for d in lst[:6]:
            print("      ", d[:150])
    if not groups:
        print("ERC clean")
    singles = [n for n, nodes in nets.items() if len(nodes) == 1 and not n.startswith("unconnected-")]
    if singles:
        print("!! single-pin nets:", singles)
    if show_nets:
        for n, nodes in sorted(nets.items()):
            if n.startswith("unconnected-"):
                continue
            print("  %-22s %s" % (n, " ".join("%s.%s" % (r, p) for r, p, f in nodes)))


if __name__ == "__main__":
    main(sys.argv[1], "--nets" in sys.argv)
