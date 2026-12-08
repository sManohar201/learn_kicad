# Level 15: CAPSTONE, Jetson Orin carrier board  🎉  (many sittings; that's normal)

## ▶ FIRST ACTION
Draw your **floorplan** on paper (or `User.Drawings`): board outline, module + heatsink area, and which edge each connector lives on. 10 minutes, no KiCad routing yet.

---

## What's on it
Everything you built, merged onto one module (J1). Reference designators tell you where each part came from:

| Refs | Section | From level |
|---|---|---|
| 1xx | DC jack, fuse, TVS, reverse-polarity FET → VIN_PROT | 6 |
| 2xx | 5 V + 3.3 V bucks, power/reset/recovery, RTC, fan, USB0 recovery, debug UART, holes | 14 |
| 3xx | Gigabit Ethernet (magnetics + RJ45) | 9 |
| 4xx | 2 × USB 3 Type-A | 10 |
| 5xx | HDMI | 11 |
| 6xx | 2 × 4-lane CSI cameras | 12 |
| 7xx | M.2 Key M (NVMe) + Key E (Wi-Fi/BT) | 13 |

## 🃏 Rule card (only 3)
1. **Floorplan by function.** Rear edge: DC jack, RJ45, USB 3, HDMI (like the devkit). Cameras near the CSI end of the socket. M.2 cards over low parts.
2. **Reuse your slices.** Copy routed blocks from Levels 9–14 (select → `Ctrl+C` → paste here → F8 with "re-link by reference"). Refs differ by the section offset, so re-annotate or adjust.
3. **Stackup decision:** start at 6 layers: `SIG / GND / SIG / PWR / GND / SIG`. Every high-speed layer sits next to a GND plane.

## Steps (tick as you go)
- [ ] **1. Floorplan** (paper). Tell me about it in one sentence.
- [ ] **2. Mechanics:** outline (aim ≤ **120 × 100 mm**), J1 + standoffs, holes, heatsink keep-out.
- [ ] **3. Place section by section** (power → Ethernet → USB 3 → HDMI → cameras → M.2). Tell me **"placed"** after each one if you like.
- [ ] **4. Route** high-speed first (PCIe, USB 3, HDMI, CSI, MDI), then power, then the rest.
- [ ] **5. DRC clean.**
- [ ] **6. Final review against NVIDIA's checklist.** Get the Orin Nano/NX **Product Design Guide** and its checklist from NVIDIA's Jetson Download Center. Go through it section by section with me.

## Truth in labelling
This is a **design-practice** board. The schematic is teaching-grade: pinout from antmicro's open Orin baseboard (Apache-2.0, follows NVIDIA's), some circuits simplified (power-on, HDMI levels). Never send it to fab without the full NVIDIA design-guide review.
