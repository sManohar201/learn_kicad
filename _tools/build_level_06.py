from course import *  # noqa: F403

TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal"


def build_frontend(s, load_switch=True, fan=True):
    """Barrel jack -> fuse -> TVS -> reverse-polarity PFET (-> load switch) (+ fan driver).
    Output net: VIN_PROT (and VIN_SW with the load switch). The capstone reuses the first part."""
    s.group("1. Input + protection", "Current path: J1 -> F1 -> Q1 -> Q2 -> J4. Everything on it is WIDE.\n"
                                     "D2 (TVS) right after the fuse; its GND goes straight to J1's GND.")
    j1 = s.add("Connector:Barrel_Jack_Switch", "J1", "DC_IN", fp="Connector_BarrelJack:BarrelJack_Horizontal")
    s.tie(j1, {"1": "VIN_RAW", "2": "GND", "3": None})
    f1 = s.add("Device:Fuse", "F1", "5A", fp="Fuse:Fuse_1812_4532Metric")
    s.tie(f1, {"1": "VIN_RAW", "2": "VIN_FUSED"})
    d2 = s.add("Device:D_TVS", "D2", "SMBJ24CA", fp="Diode_SMD:D_SMB")
    s.tie(d2, {"1": "VIN_FUSED", "2": "GND"})

    s.group("2. Reverse-polarity protection", "Q1 turns on only if the input is the right way round.\n"
                                             "D1 clamps Q1's gate. Q1 is a DPAK: give its drain tab copper to cool.")
    q1 = s.add("Transistor_FET:SUD50P04-08", "Q1", "SUD50P04-08", fp="Package_TO_SOT_SMD:TO-252-2")
    s.tie(q1, {"D": "VIN_FUSED", "S": "VIN_PROT", "G": "Q1_G"})
    R(s, "R1", "100k", "Q1_G", "GND")
    d1 = s.add("Device:D_Zener", "D1", "12V", fp="Diode_SMD:D_SOD-123")
    s.tie(d1, {"K": "VIN_PROT", "A": "Q1_G"})
    CP(s, "C1", "100u/35V", "VIN_PROT", fp="Capacitor_SMD:CP_Elec_8x10")
    C(s, "C2", "10u/35V", "VIN_PROT", fp=C1210)
    C(s, "C3", "100n/50V", "VIN_PROT")
    if not load_switch:
        return

    s.group("3. Load switch", "VIN_EN high -> Q3 on -> pulls Q2's gate down -> VIN_SW goes live.")
    q2 = s.add("Transistor_FET:DMP3013SFV", "Q2", "DMP3013SFV", fp="Package_SON:Diodes_PowerDI3333-8")
    s.tie(q2, {"S": "VIN_PROT", "D": "VIN_SW", "G": "Q2_G"})
    R(s, "R2", "100k", "VIN_PROT", "Q2_G")
    d3 = s.add("Device:D_Zener", "D3", "12V", fp="Diode_SMD:D_SOD-123")
    s.tie(d3, {"K": "VIN_PROT", "A": "Q2_G"})
    R(s, "R3", "10k", "Q2_G", "Q3_D")
    q3 = s.add("Transistor_FET:AO3400A", "Q3", "AO3400A", fp="Package_TO_SOT_SMD:SOT-23")
    s.tie(q3, {"D": "Q3_D", "G": "VIN_EN", "S": "GND"})
    R(s, "R4", "100k", "VIN_EN", "GND")
    C(s, "C4", "22u/35V", "VIN_SW", fp=C1210)
    R(s, "R5", "4.7k", "VIN_SW", "VSW_LED_A")
    LED(s, "D4", "GREEN", "VSW_LED_A")

    if fan:
        s.group("4. Fan driver (12 V fan, low-side switch)",
                "D5 catches the fan's inductive kick: put it AT the fan connector.")
        q4 = s.add("Transistor_FET:AO3400A", "Q4", "AO3400A", fp="Package_TO_SOT_SMD:SOT-23")
        s.tie(q4, {"D": "FAN_N", "G": "Q4_G", "S": "GND"})
        R(s, "R6", "100", "FAN_PWM", "Q4_G")
        R(s, "R7", "100k", "Q4_G", "GND")
        d5 = s.add("Device:D_Schottky", "D5", "SS34", fp="Diode_SMD:D_SMA")
        s.tie(d5, {"K": "VIN_SW", "A": "FAN_N"})
        j3 = s.add("Connector_Generic:Conn_01x02", "J3", "FAN",
                   fp="Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical")
        s.tie(j3, {"1": "VIN_SW", "2": "FAN_N"})

    s.group("5. Connectors out")
    HEADER(s, "J2", "CTRL", ["VIN_EN", "FAN_PWM", "GND"] if fan else ["VIN_EN", "GND"])
    j4 = s.add("Connector_Generic:Conn_01x02", "J4", "VIN_OUT", fp=TB2)
    s.tie(j4, {"1": "VIN_SW", "2": "GND"})


if __name__ == "__main__":
    with Level(6, "level_06_dc_frontend", "Level 6 - DC input front end (12 V nominal, 9-20 V)",
               ["Barrel jack -> fuse -> TVS -> reverse-polarity PFET -> load switch -> out; + fan driver",
                "Lesson: high current paths (wide copper/pours), heat spreading, protection order"]) as s:
        s.flag("VIN_RAW", "GND")
        build_frontend(s)
