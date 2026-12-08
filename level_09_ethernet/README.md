# Level 9: Gigabit Ethernet port, first Jetson slice  (≈ 60 min)

## ▶ FIRST ACTION
Open `level_09.kicad_pro` → PCB Editor → set up **4 layers** like Level 8 (GND on In1).

---

## About the "slice" levels (9–13)
From now on, every board holds the **real Jetson module socket** (J1, 260-pin SO-DIMM) plus **one interface**. Only that interface's pins are wired, and the rest are no-connect. J2 is a stand-in power header (Level 14 replaces it). In Level 15 you merge all slices into one carrier.

## What this board does (30-second read)
```
 J1 module ─MDI0..3 (4 pairs, 100 Ω)─► T1 magnetics ─LA..LD─► J3 RJ45
            GBE_LED_LINK/ACT ◄─ R16/R17 ◄─ J3 LEDs (anodes on 3.3 V)
   module side = GND  │ isolation gap │  cable side = CHASSIS
   C11-14 on TCTs      R11-14 + C15 "Bob Smith" termination
                       C16 + R18: the ONE place CHASSIS meets GND
```
**New idea: isolation.** The cable can carry kV surges. T1 is the barrier: on its cable side nothing may connect to GND except through C16/R18.

## 🃏 Rule card (only 3)
1. **MDI pairs: 100 Ω, matched within each pair**, module → T1 as short as possible.
2. **Isolation gap ≥ 2 mm** between the module-side copper and the cable-side copper, **on every layer** (cut the GND planes under T1's middle).
3. **CHASSIS is its own world:** jack shield, mounting holes H1/H2, Bob Smith cap. It joins GND only at C16/R18.

## Steps (tick as you go)
- [ ] **1. Outline** ~**90 × 70 mm**. Place J1 (the socket is ~70 mm wide). J3 on the board edge, T1 between.
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Net class** `ETH_100R` for MDI*/L* pairs (100 Ω on your 4-layer stackup).
- [ ] **4. Zones:** GND on In1 for the module side only. A CHASSIS zone under J3. Keep the gap.
- [ ] **5. Route pairs first** (`6`), then LEDs, then termination.
- [ ] **6. DRC, save, tell me "routed".**

## Note
The module pinout comes from antmicro's open-source Orin baseboard (Apache-2.0), which follows NVIDIA's pinout. Before any real build, check it against NVIDIA's data sheet.
