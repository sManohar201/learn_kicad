# Level 3: Buttons, LEDs, I²C sensor, 2 layers  (≈ 50 min)

## ▶ FIRST ACTION
Open `level_03.kicad_pro` → PCB Editor. Draw the outline first: ~**35 × 30 mm**.

---

## What this board does (30-second read)
```
              ┌── SDA/SCL ──► U1 BME280 (+ C2, C3, R1/R2 pull-ups, R7 address)
 J1 host ─────┼── BTN1/2  ◄── SW1/SW2 (+ R3/R4 pull-up, C4/C5 debounce)
 (2x5 hdr)    └── LED1/2  ──► R5/R6 ──► D1/D2
```
**New idea: the ground pour and return paths.** Every signal current comes *back* to J1 on GND, right underneath its own trace if you let it. A solid GND plane on the bottom lets it.

## 🃏 Rule card (only 3)
1. **B.Cu is a solid GND pour.** Signals live on F.Cu (top). Treat the bottom as sacred.
2. **Every GND pad gets a via**, within ~1 mm, straight down into the pour.
3. **If you must use B.Cu, keep it short (< 5 mm).** A long bottom trace slices the plane, and return currents must detour around the cut.

## Steps (tick as you go)
- [ ] **1. Outline, F8, place.** Sensor away from the buttons (fingers = heat). J1 on an edge.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Route signals on F.Cu.** Leave GND pads alone for now.
- [ ] **4. Pour.** Select B.Cu, `Ctrl+Shift+Z` (add filled zone), click the 4 board corners, net = **GND**. Press `B` to fill.
- [ ] **5. GND vias.** Next to each GND pad: route a stub, press `V` to drop a via. Press `B` again.
- [ ] **6. Look at the bottom** (`Alt+3`, flip it over). Any islands or long slots? Fix them.
- [ ] **7. DRC, save, tell me "routed".**

## New keys today
| Key | Does |
|---|---|
| `Ctrl+Shift+Z` | add filled zone (pour) |
| `B` | refill all zones |
| `Ctrl+B` | unfill all zones (faster editing) |

## ⭐ Bonus
- Pour GND on **F.Cu** too and add a few **stitching vias** around the edge.
