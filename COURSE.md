# PCB Placement & Routing Course: road to a Jetson carrier board

**Mode:** design practice only. No ordering, no soldering, so any package is allowed (QFN, fine-pitch, etc.).
**Capstone:** a carrier board for a Jetson Orin Nano / Orin NX module (260-pin SO-DIMM, shared pinout).
**Core question on every board:** *Where does this current flow, and how does it get back?*

## The loop (every level)
1. **Brief:** read the level's README (architecture + 3-rule card). About 5 min.
2. **Predict:** sketch or say your placement idea in one sentence. 1 min.
3. **Place:** save, then tell Claude **"placed"**. Claude reads the board file and gives at most 3 comments.
4. **Route:** save, then tell Claude **"routed"**. Claude runs DRC and reviews.
5. **Compare:** Claude shows how it would have done it and why.
6. **Log:** one line goes into PROGRESS.md.

Done = **DRC clean + the 3 rules met.** Polish is an optional ⭐ bonus.

## Levels

| Lvl | Board | The one new idea | Why the Jetson board needs it |
|---|---|---|---|
| 0 | LED + resistor + connector | KiCad workflow: outline → F8 → place → route → DRC → 3D | Everything |
| 1 | 555 blinker (SMD) | Place in **signal-flow order**; each part next to the pin it serves | Every subcircuit |
| 2 | USB-C 5 V in → 3.3 V LDO | **Power paths**: width, caps at the pins | Power rails everywhere |
| 3 | Buttons, LEDs, I²C sensor (2-layer) | **Ground pour, vias, return paths** | The most important idea in the course |
| 4 | STM32 minimal board | **Decoupling**, crystal, fine-pitch fanout, SWD | Fan control MCU, general skill |
| 5 | Buck converter 12 V → 5 V / 3 A | **The hot loop**, switch node, feedback routing | Carrier board power tree |
| 6 | DC input front end: protection, load switch, fan driver | **High current + heat**, polarity protection, sequencing | 9–20 V input to the module |
| 7 | USB 2.0 hub | First **differential pairs** (90 Ω), ESD placement | USB ports, debug |
| 8 | Level 7 redone on **4 layers** | **Stackup, planes, reference-plane continuity** | The carrier will be 4–6 layers |
| 9 | Gigabit Ethernet jack (MDI pairs + magjack) | Isolation, chassis ground, pair routing to a connector | Ethernet port |
| 10 | USB 3.x ports | **SuperSpeed pairs**: AC caps, skew, via transitions | USB 3 ports |
| 11 | DisplayPort / HDMI output | High-speed lanes into a connector, ESD, aux signals | Display out |
| 12 | MIPI CSI camera connectors | **Many lanes**: intra- and inter-pair length matching | Cameras |
| 13 | M.2 Key-M (NVMe) + Key-E (Wi-Fi) | **PCIe**: refclk, AC caps, 6-layer decision, mechanical | Storage + Wi-Fi |
| 14 | Module socket + power tree + mechanics | 260-pin SO-DIMM fanout, power/reset signals, standoffs, heatsink clearance | The backbone |
| 15 | **Capstone: Jetson carrier** | Everything integrated, checked against NVIDIA's design guide | 🎉 |

**Study break (after L8):** take apart KiCad's bundled `demos/cm5_minima` project, a real Raspberry Pi CM5 carrier, to see how a pro laid out the same kinds of things.

## Built around ADHD
- One new idea per level. Never more than 3 rules on the card.
- Each step takes 10–25 min. Stop after any step; "where were we?" restarts instantly.
- On a roll? Keep going. Bad day? Do just the Predict step and count it.
