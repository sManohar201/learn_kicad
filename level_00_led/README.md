# Level 0: LED indicator  (≈ 25 min)

## ▶ FIRST ACTION
Double-click `level_00.kicad_pro` and open the **PCB Editor**.

---

## What this board does (30-second read)
```
 J1 (5V in) ──► R1 1k ──► D1 LED ──► GND ──► back to J1
              limits      lights
              current
```
5 V comes in on J1, R1 limits the current to about 3 mA, and D1 lights up.
**The current leaves J1 pin 1 and must return to J1 pin 2.** You'll draw both halves of that loop in copper.

## 🃏 Rule card (only 3)
1. **Follow the rubber bands.** The thin ratsnest lines show what connects to what. Place parts so those lines are **short and don't cross**.
2. **Connectors sit on the board edge, facing out.** A cable has to plug in.
3. **Close the loop.** Before you call it done, trace the current path with your finger: J1.1 → R1 → D1 → back to J1.2. Every step must be copper.

## Steps (tick as you go)
- [ ] **1. Board outline.** Select the `Edge.Cuts` layer (layer dropdown in the top toolbar). Use the **rectangle** tool to draw a box about **20 × 15 mm**. Exact size doesn't matter.
- [ ] **2. Pull in the parts.** Press **F8** (Update PCB from Schematic), click **Update PCB**, then click to drop the parts beside the board.
- [ ] **3. Place.** Drag each part into the outline: `M` = move, `R` = rotate. Keep everything on the front side (no flipping).
- [ ] **4. Save (Ctrl+S) and tell me "placed".** I'll review before you route.
- [ ] **5. Route.** Press `X`, click a pad, click to bend, and double-click to finish on the target pad. Stay on **F.Cu** (front copper, red).
- [ ] **6. Check.** Inspect → **Design Rules Checker** → Run. Fix anything red.
- [ ] **7. Admire.** Press **Alt+3** to see it in 3D.
- [ ] **8. Save and tell me "routed".**

## Keys you need today
| Key | Does |
|---|---|
| `M` | move |
| `R` | rotate |
| `X` | start a track |
| `Esc` | cancel |
| `Del` | delete selected |
| `U` | select the whole connected track |
| `Ctrl+Z` | undo |
| `Alt+3` | 3D view |

## ⭐ Bonus (optional)
- Shrink the board to **15 × 10 mm**.
- Add your initials on the silkscreen (`F.Silkscreen` layer, text tool).
