# Level 4: STM32F103 minimal board  (≈ 60–75 min, 2 sittings OK)

## ▶ FIRST ACTION
Open `level_04.kicad_pro` → PCB Editor → outline ~**45 × 40 mm**, F8.

---

## What this board does (30-second read)
```
 J1 5V ─► U2 LDO ─► +3V3 ─┬─► U1 STM32F103 (LQFP-48, 0.5 mm pitch)
                          ├─ C1-C3, C6: one 100n per VDD/VBAT pin
                          └─ FB1 ─► +3V3A ─ C4, C5 ─► VDDA (analog supply)
 Y1 8 MHz + C9/C10 ─► pins 5/6     SW1 + C8 ─► NRST     R1/R2 ─► BOOT0/BOOT1
 J2 SWD (debugger)   J3 GPIO header   D1 + R3 on PC13
```
**New idea: decoupling + fine-pitch fanout.** A chip's supply current comes in fast spikes. The 100n cap is the spike's local battery, so it only works if it's *right at the pin*.

## 🃏 Rule card (only 3)
1. **One cap per VDD pin, ≤ 2 mm away, GND via at the cap.** Pin → cap → via → plane. Don't share caps between pins.
2. **Crystal tight and quiet.** Y1, C9, C10 within ~5 mm of pins 5/6. No other traces under or between them. GND pour around them.
3. **Fan out before you route.** Short stubs straight out of the QFP pins, then vias or open space, then go places. Don't snake between pads.

## Steps (tick as you go)
- [ ] **1. Place U1 in the middle**, then the caps around it (each on its own pin), then Y1, then connectors on edges.
- [ ] **2. Save, then tell me "placed".** (This is the one where placement matters most.)
- [ ] **3. Bottom GND pour** (Level 3 habit). Then caps' GND vias.
- [ ] **4. Fanout:** every used pin gets a short stub outward.
- [ ] **5. Route:** power first, then crystal, then SWD, then GPIO header.
- [ ] **6. DRC, save, tell me "routed".**

## Tips
- Zoom to the pins: 0.5 mm pitch means 0.2 mm traces (set a **SIGNAL** net class: 0.2 mm / 0.15 mm clearance).
- `Ctrl+Click` a pad name in the schematic to find it on the PCB (cross-probe).

## ⭐ Bonus
- Put all decoupling caps on the **back** side, directly under the VDD pins.
