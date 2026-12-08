# Level 2: USB-C 5 V in → 3.3 V LDO  (≈ 45 min)

## ▶ FIRST ACTION
Open `level_02.kicad_pro` → PCB Editor → **File → Board Setup → Net Classes**.

---

## What this board does (30-second read)
```
 J1 USB-C ─VBUS─► F1 fuse ─5V─► D1 TVS ─► C1 ─► U1 LDO ─3V3─► C3,C4 ─► J2 out
  CC1/CC2: R1,R2 (5.1k) say "I want 5 V"          └─► R3 + D2 "power good" LED
```
**New idea: power paths.** Current flows in a line from J1 to J2. That line gets **wide copper**. Signals that carry no current (CC, LED) can stay thin.

## 🃏 Rule card (only 3)
1. **Power flows in a straight line:** J1 → F1 → D1 → C1 → U1 → C3/C4 → J2. Don't double back.
2. **Fat for power, thin for signals.** VBUS / +5V / +3V3 / GND ≥ **0.6 mm**. CC and LED lines can be 0.25 mm.
3. **Caps at the pins.** C2 touches U1 pin 1 (VIN), C3/C4 touch U1 pin 5 (VOUT). Their GND pads take the shortest path to U1 pin 2.

## Steps (tick as you go)
- [ ] **1. Net class.** In Board Setup → Net Classes, add class **POWER** (track 0.6 mm, clearance 0.2 mm). Below it, assign the pattern `+*`, `VBUS` and `GND` to POWER.
- [ ] **2. Outline** ~**30 × 22 mm**. J1 must hang over the edge a little (the plug side).
- [ ] **3. F8**, then place in rule-1 order.
- [ ] **4. Save, then tell me "placed".**
- [ ] **5. Route.** Power path first. The router now picks 0.6 mm by itself for POWER nets.
- [ ] **6. DRC, save, tell me "routed".**

## New keys / features today
| What | Where |
|---|---|
| Net classes | Board Setup → Net Classes |
| `W` / `Shift+W` | next / previous track width while routing |
| Measure | `Ctrl+Shift+M`: check your loop sizes |

## ⭐ Bonus
- Pour **GND** on B.Cu (preview of Level 3).
