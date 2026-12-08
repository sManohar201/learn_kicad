# Level 1: 555 LED blinker, SMD  (≈ 40 min)

## ▶ FIRST ACTION
Open `level_01.kicad_pro`, then open the **PCB Editor**.

---

## What this board does (30-second read)
```
 J1 5V ──► U1 NE555 (astable) ──► R3 ──► D1 LED ──► GND
             ▲   ▲   ▲
       R1,R2,C1  C2   C3 (decoupling)
       set rate  CV
```
The 555 charges and discharges C1 through R1/R2 about once a second. Pin 3 drives the LED.
**New idea: signal-flow placement.** Parts go in the order the signal travels, left → right, and every small part sits **next to the pin it serves**.

## 🃏 Rule card (only 3)
1. **Left → right = signal flow.** J1 on the left edge, then U1, then R3 + D1 on the right.
2. **Each helper hugs its pin.** C3 at pin 8 (VCC), C2 at pin 5 (CONT), R1/R2/C1 around pins 2/6/7. Ask "which pin is this part *for*?"
3. **Decoupling cap = shortest loop.** Pin 8 → C3 → GND pin 1. Draw that loop first; everything else can bend around it.

## Steps (tick as you go)
- [ ] **1. Outline.** `Edge.Cuts`, rectangle ~**30 × 25 mm**.
- [ ] **2. F8** → Update PCB → drop the parts.
- [ ] **3. Predict (1 min).** Say out loud where U1 goes and which side C3 sits on.
- [ ] **4. Place.** U1 first, then its helpers, then J1 and the LED. Front side only.
- [ ] **5. Save, then tell me "placed".**
- [ ] **6. Route.** Do the C3 loop first, then the timing parts, then the LED. Use **B.Cu** (blue) only for GND if you get stuck.
- [ ] **7. DRC** (Inspect → Design Rules Checker). Fix the red.
- [ ] **8. Save, then tell me "routed".**

## New keys today
| Key | Does |
|---|---|
| `` ` `` | highlight a whole net (click a pad first) |
| `V` | (while routing) drop a via and switch layer |
| `/` | (while routing) flip the corner direction |
| `E` | edit properties of the selected item |

## ⭐ Bonus
- Shrink the board to **20 × 20 mm** without breaking rule 2.
