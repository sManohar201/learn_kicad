# Level 10: USB 3 ports, Jetson slice  (≈ 60 min)

## ▶ FIRST ACTION
Open `level_10.kicad_pro` → PCB Editor → 4 layers, then make net class **`USB3_90R`** (90 Ω diff).

---

## What this board does (30-second read)
```
 J1 module ─USBSS_TX─► C11/C12 (100n AC caps) ─► U11 ESD ─► J3 SSTX
           ◄USBSS_RX─────────────────────────── U11 ESD ◄─ J3 SSRX
           ─USB1_D±──────────────────────────► U12 ESD ─► J3 D+/D−
           USB_VBUS_EN ─► U13 power switch ─► VBUS1 ─► J3
 (same again for port 2: C21/C22, U21-U23, J4)
```
**New idea: SuperSpeed (5 Gb/s).** At these speeds every stub, via and length mismatch shows up. AC caps block DC between chips. Only the transmitter side has them.

## 🃏 Rule card (only 3)
1. **AC caps side by side.** C11 and C12 sit level with each other on the TX pair. The pair splits into the pads symmetrically and rejoins symmetrically.
2. **Match P to N (skew) tightly**, aiming for ≤ 0.1 mm per pair with `9`. Pairs don't need to match each other.
3. **Clean via transitions.** If a pair changes layer: both vias together, a GND via right beside them. Better still, stay on F.Cu.

## Steps (tick as you go)
- [ ] **1. Place:** J3/J4 on one edge, ESD parts right behind them, AC caps between ESD and module, power switches off to the side.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Route the 3 pairs per port** (TX, RX, D±) before anything else.
- [ ] **4. VBUS:** 1 A per port means wide (≥ 0.8 mm) or a zone.
- [ ] **5. DRC, save, tell me "routed".**

## Note
TPD4EUSB30 is a *flow-through* ESD part: the trace enters pad 1 and leaves via pad 10 (an NC pad), straight across. The schematic shows those pads as no-connect. Route right over them.
