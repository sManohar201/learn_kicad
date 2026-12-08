# Level 13: M.2 Key M (NVMe) + Key E (Wi-Fi), Jetson slice  (≈ 75 min)

## ▶ FIRST ACTION
Open `level_13.kicad_pro` → PCB Editor → 4 layers, net class **`PCIE_85R`** (85 Ω diff).

---

## What this board does (30-second read)
```
 J1 PCIE0 x4: TX0..3 ─► C10-C17 (220n) ─► J3 PETx     J3 PERx ─► RX0..3
               REFCLK (no caps) ─► J3     PERST#, CLKREQ#, WAKE#, SUSCLK (32 kHz)
 J1 PCIE1 x1: TX0 ─► C21/C22 ─► J4 PET0   J4 PER0 ─► RX0   REFCLK ─► J4
 J1 UART1 ─► J4 (Bluetooth)               H10 = 2280 standoff, H11 = 2230 standoff
```
**New idea: PCIe.** TX caps on the host side, a separate reference clock, and lanes that only need to be matched *inside* each pair. Plus your first real mechanical constraint: the card lies on top of the board.

## 🃏 Rule card (only 3)
1. **Within each pair: matched. Between lanes: free** (PCIe de-skews lanes itself). REFCLK is a pair too.
2. **TX caps side by side, near the connector or module**, the same spot on both lines. No caps on RX or REFCLK.
3. **Mechanics first.** H10 sits **80 mm** from J3's contacts (2280 SSD), H11 **30 mm** from J4 (2230 card). Under the cards: only low parts.

## Steps (tick as you go)
- [ ] **1. Place J3, J4, H10, H11 first** (mechanics), then the caps, then the rest.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Route PCIe pairs**, then sideband (PERST#, CLKREQ#…), then 3.3 V (≥ 1 mm, up to 2.5 A for an SSD).
- [ ] **4. The 6-layer question:** if pairs have to cross each other a lot, write down *why* a 6-layer board (2 more planes, 2 more signal layers) would help. We'll decide for the capstone.
- [ ] **5. DRC, save, tell me "routed".**

## Note
Pin directions were checked against antmicro's working Orin board: host TX → M.2 pins 47/49 (`PETn0/PETp0`), host RX ← 41/43.
