# Level 12: Two 4-lane MIPI CSI cameras, Jetson slice  (≈ 60–75 min)

## ▶ FIRST ACTION
Open `level_12.kicad_pro` → PCB Editor → 4 layers, net class **`CSI_100R`** (100 Ω diff).

---

## What this board does (30-second read)
```
 J1 module CSI0 + CSI1 ─(4 data + 1 clock pair)─► J3 camera 0 (22-pin 0.5 mm FPC)
           CSI2 + CSI3 ─(4 data + 1 clock pair)─► J4 camera 1
           CAM_I2C ─► J3     I2C2 ─► J4      CAMx_PWDN, CAMx_MCLK ─► each camera
```
**New idea: many pairs that must arrive together.** MIPI data lanes are sampled by the clock lane, so every lane must arrive at the same time as its clock.

## 🃏 Rule card (only 3)
1. **Inside a pair: match P and N** (`9`, skew).
2. **Across a camera: match all 4 data pairs to the clock pair** (`8`, length) within about 1 mm. Use KiCad's length display to check. NVIDIA's guide has the exact limits.
3. **Don't cross pairs.** The FPC pin order sets the order: fan out from the module in the same order so the pairs never cross.

## Steps (tick as you go)
- [ ] **1. Place** J3/J4 on an edge, close to the module's CSI pins (pins 3–36, one end of the socket).
- [ ] **2. Save, then tell me "placed".**
- [ ] **3. Route camera 0's 5 pairs**, then tune lengths. Then camera 1.
- [ ] **4. I²C, PWDN, MCLK, 3.3 V.**
- [ ] **5. DRC, save, tell me "routed".**

## Notes
- Each camera has its own I²C bus (CAM_I2C and I2C2), so two identical cameras don't clash on the same address. NVIDIA's devkit uses an I²C mux instead. Both are valid.
- Pinout is the common 22-pin, 4-lane layout (RPi Compute Module / Jetson devkit style). Check it against your camera's datasheet.
