# Level 7: USB 2.0 hub, 2 layers  (≈ 75 min, 2 sittings OK)

## ▶ FIRST ACTION
Open the **Calculator Tools** (from the KiCad main window) → **Transmission Lines → Coupled Microstrip**. Find the trace width/gap that gives **90 Ω differential** on a 1.6 mm FR-4 board (εr ≈ 4.5, 35 µm copper). Write the numbers down.

---

## What this board does (30-second read)
```
 J1 USB-C ─UP_P/N─► U2 ESD ─► U1 USB2514B hub ─DN1_P/N─► U6 ESD ─► J2 USB-A
   CC: R1,R2        F1 ─► +5V ─► U3 LDO ─► 3V3   ─DN2_P/N─► U7 ESD ─► J3 USB-A
                    Y1 24 MHz (+R12, C10, C11)    U4/U5 switch VBUS per port
```
**New idea: differential pairs.** D+ and D− carry equal and opposite currents, so each one's return current flows in the *other*. Keep them together, same length, same environment, and you get 90 Ω and almost no noise.

## 🃏 Rule card (only 3)
1. **Pairs travel together.** Route with the diff-pair router (`6`). Same width and gap the whole way, matched length (tune with `9`).
2. **ESD right at the connector.** Order: connector → ESD → everything else. The pair passes *over* the ESD pads: no stubs.
3. **Solid GND under the pairs, and space around them.** No pour cuts under a pair. Keep other signals ≥ 3× the gap away.

## Steps (tick as you go)
- [ ] **1. Net classes:** `USB` with your 90 Ω numbers (diff pair width + gap). Assign `*_P`/`*_N` pairs (UP, DN1, DN2) to it.
- [ ] **2. Outline** ~**55 × 45 mm**, F8, place: connectors on edges, U1 centred so all 3 pairs are short. Y1 next to pins 32/33.
- [ ] **3. Save, then tell me "placed".**
- [ ] **4. Route the 3 pairs first**, then power, then everything else. Pour GND on B.Cu.
- [ ] **5. DRC, save, tell me "routed".**

## Notes
- ERC shows 4 warnings on U1 pins 6–9: **expected**. Ports 3/4 are switched off by tying their D+/D− to 3.3 V (USB2514B datasheet strap).
- You'll see that 90 Ω on a 2-layer board needs *wide* traces. That's the cliffhanger for Level 8.

## New keys today
| Key | Does |
|---|---|
| `6` | route differential pair |
| `8` | tune differential pair length |
| `9` | tune differential pair skew (P vs N) |
