from course import *  # noqa: F403

with Level(2, "level_02_usbc_ldo", "Level 2 - USB-C 5V in -> 3.3V LDO",
           ["USB-C (power only) -> fuse -> TVS -> LDO -> 3.3 V out",
            "Lesson: power paths - wide copper, caps right at the pins they serve"]) as s:
    s.group("1. USB-C input", "R1/R2 (5.1k on CC) tell the charger 'give me 5 V'.")
    j1 = s.add("Connector:USB_C_Receptacle_PowerOnly_6P", "J1", "USB_C_PWR",
               fp="Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal")
    s.tie(j1, {"VBUS": "VBUS", "GND": "GND", "SHIELD": "GND", "CC1": "CC1", "CC2": "CC2"})
    R(s, "R1", "5.1k", "CC1", "GND")
    R(s, "R2", "5.1k", "CC2", "GND")
    s.flag("VBUS", "GND")

    s.group("2. Protection (in this order!)", "Connector -> F1 fuse -> D1 TVS -> C1 input cap -> regulator")
    f1 = s.add("Device:Polyfuse", "F1", "500mA", fp="Fuse:Fuse_1206_3216Metric")
    s.tie(f1, {"1": "VBUS", "2": "+5V"})
    d1 = s.add("Diode:SMAJ5.0A", "D1", "SMAJ5.0A", fp="Diode_SMD:D_SMA")
    s.tie(d1, {"1": "+5V", "2": "GND"})
    C(s, "C1", "10u", "+5V", fp=C0805)

    s.group("3. 3.3 V LDO", "C2 at U1 pin 1 (in), C3 + C4 at U1 pin 5 (out). Short, fat GND returns.")
    u1 = s.add("Regulator_Linear:AP2112K-3.3", "U1", "AP2112K-3.3", fp="Package_TO_SOT_SMD:SOT-23-5")
    s.tie(u1, {"VIN": "+5V", "EN": "+5V", "GND": "GND", "VOUT": "+3V3", "NC": None})
    C(s, "C2", "1u", "+5V")
    C(s, "C3", "10u", "+3V3", fp=C0805)
    C(s, "C4", "100n", "+3V3")
    s.flag("+5V")

    s.group("4. Output", "J2 hands both rails to the next board. D2 = 'power good' light.")
    HEADER(s, "J2", "PWR_OUT", ["+5V", "+3V3", "GND"])
    R(s, "R3", "1k", "+3V3", "LED_A")
    LED(s, "D2", "GREEN", "LED_A")
