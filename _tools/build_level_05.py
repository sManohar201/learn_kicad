from course import *  # noqa: F403

TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal"

with Level(5, "level_05_buck", "Level 5 - Buck converter 12V -> 5V / 3A",
           ["LMR33630 synchronous buck, 400 kHz",
            "Lesson: the HOT LOOP (C3 -> VIN -> GND pins) must be tiny; keep FB away from SW"]) as s:
    s.group("1. Input", "C3 (100n) is the hot-loop cap: right on U1 VIN (pin 2) and GND (pin 1).")
    j1 = s.add("Connector_Generic:Conn_01x02", "J1", "12V_IN", fp=TB2)
    s.tie(j1, {"1": "+12V", "2": "GND"})
    C(s, "C1", "22u/25V", "+12V", fp=C1210)
    C(s, "C2", "10u/25V", "+12V", fp=C1206)
    C(s, "C3", "100n/50V", "+12V")
    s.flag("+12V", "GND")

    s.group("2. Converter", "SW (pin 8) is the noisy node: short and fat to L1, nothing else near it.\n"
                            "C5 (boot) sits between BOOT and SW. C4 hugs VCC.")
    u1 = s.add("Regulator_Switching:LMR33630ADDA", "U1", "LMR33630ADDA",
               fp="Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias")
    s.tie(u1, {"VIN": "+12V", "GND": "GND", "EN": "EN", "PG": "PGOOD", "FB": "FB",
               "VCC": "VCC_INT", "BOOT": "BOOT", "SW": "SW"})
    R(s, "R1", "100k", "+12V", "EN")
    C(s, "C4", "1u", "VCC_INT")
    C(s, "C5", "100n", "BOOT", "SW")

    s.group("3. Power stage + output", "L1 then C6/C7: the output loop returns to U1 GND too.")
    L(s, "L1", "6.8uH", "SW", "+5V", fp="Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm")
    C(s, "C6", "22u", "+5V", fp=C1210)
    C(s, "C7", "22u", "+5V", fp=C1210)
    C(s, "C8", "100n", "+5V")

    s.group("4. Feedback", "Vout = 1.0 V * (1 + R2/R3) = 5.0 V. Sense at C6/C7, route FB as a quiet thin trace.")
    R(s, "R2", "100k", "+5V", "FB")
    R(s, "R3", "24.9k", "FB", "GND")

    s.group("5. Output + power-good")
    j2 = s.add("Connector_Generic:Conn_01x02", "J2", "5V_OUT", fp=TB2)
    s.tie(j2, {"1": "+5V", "2": "GND"})
    R(s, "R4", "100k", "+5V", "PGOOD")
    R(s, "R5", "1k", "+5V", "LED_A")
    LED(s, "D1", "GREEN", "LED_A")
