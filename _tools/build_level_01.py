from course import *  # noqa: F403

with Level(1, "level_01_555", "Level 1 - 555 LED blinker (SMD)",
           ["5V in -> NE555 astable (~1 Hz) -> LED",
            "Lesson: place in signal-flow order; every part next to the pin it serves"]) as s:
    s.group("1. Power in", "J1 brings 5 V. C4 = bulk cap for the whole board.")
    HEADER(s, "J1", "5V_IN", ["+5V", "GND"])
    C(s, "C4", "10u", "+5V", fp=C0805)
    s.flag("+5V", "GND")

    s.group("2. Timer core", "C3 must hug U1 pin 8. R1, R2, C1 set the blink rate:\n"
                             "f = 1.44 / ((R1 + 2*R2) * C1) ~ 1 Hz")
    u1 = s.add("Timer:NE555D", "U1", "NE555D", fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm")
    s.tie(u1, {"VCC": "+5V", "~{RST}": "+5V", "GND": "GND", "TRIG": "TIMING", "THRES": "TIMING",
               "DISCH": "DISCH", "CONT": "CTRL", "OUT": "OUT"})
    C(s, "C3", "100n", "+5V")
    R(s, "R1", "1k", "+5V", "DISCH")
    R(s, "R2", "68k", "DISCH", "TIMING")
    C(s, "C1", "10u", "TIMING", fp=C0805)
    C(s, "C2", "10n", "CTRL")

    s.group("3. Output", "U1 pin 3 drives the LED through R3.")
    R(s, "R3", "470", "OUT", "LED_A")
    LED(s, "D1", "RED", "LED_A")
