# Level 11: HDMI output, Jetson slice  (≈ 60 min)

## ▶ FIRST ACTION
Open `level_11.kicad_pro` → PCB Editor → 4 layers, then make net class **`HDMI_100R`** (100 Ω diff).

---

## What this board does (30-second read)
```
 J1 module DP1 lanes (HDMI mode)
   TXD0..3 ─► C10-C17 AC caps ─► U10/U11 ESD (flow-through) ─► J3 HDMI-A (D2, D1, D0, CLK)
   AUX_P/N (DDC) ─► Q10/Q11 level shift ─► J3 SCL/SDA (5 V side, R12/R13)
   HPD ◄─ R14/R15 divider ◄─ J3 HPD     +5V ─► F10 ─► D10 ─► J3 +5V
```
**New idea: one connector, four fast lanes and a pile of slow signals.** Keep the two worlds apart.

## 🃏 Rule card (only 3)
1. **4 TMDS pairs, 100 Ω, each P/N matched.** Pair-to-pair matching is loose. Keep them parallel and in pin order: don't cross pairs.
2. **ESD flows through at the connector:** connector pins → U10/U11 pads → caps → module. No stubs.
3. **Slow stuff stays away.** DDC, HPD, CEC and 5 V route separately, ≥ 3× gap from any TMDS pair.

## Steps (tick as you go)
- [ ] **1. Place:** J3 on the edge, U10/U11 directly behind its TMDS pins, caps behind them, level shifters off to the side.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Route the 4 pairs**, then the slow signals.
- [ ] **4. DRC, save, tell me "routed".**

## Notes (honest disclaimers)
- KiCad has no DisplayPort connector footprint, so this level uses DP1 in **HDMI mode** (as antmicro's open Orin board does). Lane mapping: TXD0→D2, TXD1→D1, TXD2→D0, TXD3→CLK.
- DDC on DP1_AUX_P/N, and the 10k/20k HPD divider, are **teaching choices**. Check NVIDIA's design guide for the exact DDC pin roles and HPD voltage before any real build.
