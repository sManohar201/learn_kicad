# Level 5: Buck converter 12 V → 5 V / 3 A  (≈ 50 min)

## ▶ FIRST ACTION
Open `level_05.kicad_pro` → PCB Editor. Before placing, open the schematic and find **C3, U1 pin 2, U1 pin 1**: that's the hot loop.

---

## What this board does (30-second read)
```
 J1 12V ─► C1,C2,C3 ─► U1 VIN ─[switch]─ SW ─► L1 ─► +5V ─► C6,C7,C8 ─► J2
                         │                  ▲                │
                     C5 boot cap (BOOT↔SW)   └── R2/R3 divider ┘─► FB
```
U1 slams its SW pin between 12 V and GND 400,000×/s. The current that switches on and off flows in a loop: **C3 → VIN pin → (inside U1) → GND pin → back to C3.** That's the **hot loop**. Its *area* is its antenna.

## 🃏 Rule card (only 3)
1. **Hot loop = tiny.** C3 right across U1 VIN (pin 2) and GND (pin 1), same layer, no vias in the loop.
2. **SW node = short and fat, and nothing else near it.** U1 pin 8 → L1 with a stubby wide copper. No signals under or next to it.
3. **FB is quiet.** R2/R3 sit next to the FB pin. The sense trace starts at C6/C7, not at L1, and runs away from SW and L1.

## Steps (tick as you go)
- [ ] **1. Outline** ~**40 × 30 mm**. Place U1 → C3 → L1 → C6/C7 first; everything else fits around.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Pours:** GND on both layers; a **filled zone** for +12V, SW and +5V is fine (and easier).
- [ ] **4. Thermal vias:** U1's exposed pad gets its vias from the footprint. Keep them.
- [ ] **5. Route** the signals (EN, FB, PG, LED).
- [ ] **6. DRC, save, tell me "routed".**

## ⭐ Bonus
- Look up the LMR33630 datasheet's **Layout Example** and compare it to yours. Spot 2 differences.
