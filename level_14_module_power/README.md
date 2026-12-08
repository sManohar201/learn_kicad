# Level 14: Module socket + power tree + mechanics  (≈ 90 min, 2–3 sittings)

## ▶ FIRST ACTION
Find NVIDIA's **Jetson Orin Nano/NX module mechanical drawing** (in the Jetson Download Center). Note the two module standoff positions relative to the socket.

---

## What this board does (30-second read)
```
 J2 VIN 9-20V ─► U1 LMR33640 buck ─► +5V (4 A) ─┬─► J1 VDD_IN (pins 251-260) + C15-C18
                                               ├─► U2 TPS62130 buck ─► +3V3 (EN = SYS_RESET_N)
                                               └─► fan J6 (via Q1/Q2 level shift)
 POWER_EN: R9 auto-on (J5 jumper = keep off)   SW1 RESET   SW2 RECOVERY   BT1 RTC cell ─► PMIC_BBAT
 J7 USB-C (USB0, for flashing)   J8 debug UART   H1-H4 board holes   H5/H6 module standoffs
```
**New idea: the backbone.** The power tree, the control signals and the mechanics decide where everything else can go.

## 🃏 Rule card (only 3)
1. **Mechanics before electronics.** Socket, module standoffs (H5/H6), board holes, and a heatsink/fan keep-out (draw it on `User.Drawings`). Then nothing tall goes there.
2. **Power flows short and wide toward the pins that eat it.** U1 + L1 near the VDD_IN end of the socket (pins 251–260). +5V as a plane/zone. The Level 5 hot-loop rules still apply.
3. **Every module GND pin gets its own via** straight into the GND plane. Fan them out before anything else.

## Steps (tick as you go)
- [ ] **1. Outline** ~**120 × 100 mm**, 4 layers. Place J1 + H5/H6 + H1-H4 first.
- [ ] **2. Power blocks** next (U1 group, U2 group), then control (buttons, J5, BT1), then J7/J8 on edges.
- [ ] **3. Save, then tell me "placed".**
- [ ] **4. Fanout:** GND vias on all GND pins, VDD_IN pins into a +5V zone.
- [ ] **5. Route** bucks (hot loops!), then control signals, then the USB0 pair (90 Ω).
- [ ] **6. DRC, save, tell me "routed".**

## Honest simplifications (check NVIDIA's design guide for real builds)
- **Auto power-on** via a pull-up on POWER_EN. NVIDIA uses a proper power-button controller.
- **Carrier 3.3 V enabled by SYS_RESET_N**: verify the required power sequencing.
- **4 A on +5V** is fine for Orin Nano (15 W). Orin NX at 25 W needs more headroom.
