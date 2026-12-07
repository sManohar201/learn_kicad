import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from kisch import Sheet, write_project

NAME = "level_00"
OUT = os.path.join(os.path.dirname(__file__), "..", "level_00_led")
os.makedirs(OUT, exist_ok=True)

s = Sheet(NAME, title="Level 0 - LED indicator",
          comments=["5V in -> current-limit resistor -> LED -> GND",
                    "Goal: learn the KiCad PCB workflow end to end"])

J1 = s.add("Connector_Generic:Conn_01x02", "J1", "5V_IN", (88.9, 101.6), mirror="y",
           fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical")
R1 = s.add("Device:R", "R1", "1k", (110.49, 101.6), rot=90, fp="Resistor_SMD:R_0805_2012Metric")
D1 = s.add("Device:LED", "D1", "GREEN", (125.73, 101.6), rot=180, fp="LED_SMD:LED_0805_2012Metric")

rl, rr = sorted([R1.pin(1), R1.pin(2)])
nA = (99.06, J1.pin(1)[1])
s.wire(J1.pin(1), nA, rl)
s.junction(nA)
s.wire(nA, (99.06, 96.52))
s.power("+5V", (99.06, 96.52))
s.wire((99.06, 96.52), (104.14, 96.52))
s.power("FLAG", (104.14, 96.52))

s.wire(rr, D1.pin(2))                     # R1 -> LED anode
k = D1.pin(1)                             # LED cathode
s.wire(k, (134.62, k[1]), (134.62, 106.68))
s.power("GND", (134.62, 106.68))

nG = (99.06, J1.pin(2)[1])
s.wire(J1.pin(2), nG, (99.06, 109.22))
s.junction(nG)
s.power("GND", (99.06, 109.22))
s.wire(nG, (104.14, nG[1]))
s.power("FLAG", (104.14, nG[1]), rot=180)

s.text("Current flows: J1 pin1 (+5V) -> R1 -> D1 anode -> D1 cathode -> GND -> back to J1 pin2.\n"
       "Every current leaves AND returns. On the PCB you'll draw both halves of that loop.",
       (86.36, 116.84))

s.save(os.path.join(OUT, NAME + ".kicad_sch"))
write_project(OUT, NAME)
print("pins:", {p.ref: {n: p.pin(n) for n in p.pinmap} for p in s.parts if not p.ref.startswith("#")})
