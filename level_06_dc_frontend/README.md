# Level 6: DC input front end (12 V nominal, 9–20 V)  (≈ 60 min)

## ▶ FIRST ACTION
Open `level_06.kicad_pro` → PCB Editor. Outline ~**60 × 40 mm**, F8.

---

## What this board does (30-second read)
```
 J1 jack ─► F1 fuse ─► D2 TVS ─► Q1 (reverse-polarity PFET) ─VIN_PROT─► Q2 load switch ─VIN_SW─► J4 out
                                   D1, R1 gate                              Q3, R2-R4 (VIN_EN from J2)
                                                        VIN_SW ─► J3 fan ◄─ Q4 low-side switch ◄─ FAN_PWM
                                                                  D5 flyback
```
This is the block that will feed your Jetson carrier. Up to **5 A** flows from J1 to J4, so the traces turn into **copper areas**, and the transistors turn into **heaters**.

## 🃏 Rule card (only 3)
1. **The current path is copper, not traces.** J1 → F1 → Q1 → Q2 → J4 as filled zones (or ≥ 2 mm traces), on both layers stitched with vias.
2. **Heat goes into copper.** Q1's drain tab (DPAK) and Q2's pad get a big copper area plus a grid of vias to the other side.
3. **Protection in order, returning to J1.** Fuse first, then TVS. D2's GND goes straight back to J1's GND pin, not around the board. D5 sits **at** the fan connector.

## Steps (tick as you go)
- [ ] **1. Place** along the current path, left → right. Small gate parts (R1-R4, D1, D3, Q3) go next to their FETs.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Zones:** VIN_RAW, VIN_FUSED, VIN_PROT, VIN_SW and GND. Set zone clearance 0.3 mm.
- [ ] **4. Route** the small signals (gates, EN, FAN_PWM).
- [ ] **5. DRC, save, tell me "routed".**

## Tips
- Use KiCad's **Calculator Tools → Track Width** to check: how wide for 5 A at a 10 °C rise, 1 oz copper?
- Zone priority (Zone properties) decides who wins where zones overlap.

## ⭐ Bonus
- Add a row of stitching vias along each power zone's edge.
