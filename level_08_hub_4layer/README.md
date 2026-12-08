# Level 8: The same hub, on 4 layers  (≈ 60 min)

## ▶ FIRST ACTION
Open `level_08.kicad_pro` → PCB Editor → **Board Setup → Board Stackup → Physical Stackup** → copper layers: **4**.

---

## What changes (30-second read)
Same schematic as Level 7. New board:
```
 F.Cu   signals + diff pairs     ┐ 0.2 mm prepreg  ← pairs see GND only 0.2 mm away
 In1.Cu SOLID GND (never cut)    ┘
 In2.Cu power: +5V, +3V3 zones
 B.Cu   signals
```
A reference plane 0.2 mm away (not 1.5 mm) means 90 Ω needs **narrow** traces (~0.2 mm), and return currents ride right under each trace. This is how your Jetson carrier will be built.

## 🃏 Rule card (only 3)
1. **In1.Cu is one solid GND plane.** No traces, no splits. Ever.
2. **A pair changing layers takes GND with it.** Next to every pair via, drop a GND via (the return current changes planes too).
3. **Never route a pair across a split** in the plane it sits on. In2 power zones are split. So route pairs on F.Cu (over In1), not on B.Cu (over In2).

## Steps (tick as you go)
- [ ] **1. Stackup:** 4 layers, 1.6 mm, prepreg 0.2 mm between F.Cu and In1. Name In1 `GND`, In2 `PWR`.
- [ ] **2. Recalculate 90 Ω** (Calculator → Coupled Microstrip, h = 0.2 mm). Update the `USB` net class.
- [ ] **3. Shortcut:** open your Level 7 board, select all, `Ctrl+C`; here, `Ctrl+V`. Then **F8** with **"Re-link footprints to schematic symbols based on their reference designators"** ticked. Delete the old tracks.
- [ ] **4. Zones:** In1 = GND whole board, In2 = +5V and +3V3 areas.
- [ ] **5. Re-route**, now with thin pairs. Notice how much easier it is.
- [ ] **6. DRC, save, tell me "routed".**

## After this level: study break 🎓
Open `C:\Program Files\KiCad\10.0\share\kicad\demos\cm5_minima`, a real Raspberry Pi CM5 carrier. Spend 20 min hunting for: its stackup, a USB pair, decoupling under the module, and stitching vias. Tell me 3 things you noticed.
