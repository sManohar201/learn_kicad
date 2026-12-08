from course import *  # noqa: F403

XAL6060 = "Inductor_SMD:L_Coilcraft_XAL6060-XXX"
XAL4020 = "Inductor_SMD:L_Coilcraft_XAL4020-XXX"


def power_ties():
    return {"VDD_IN": "+5V", "GND": "GND", "MP": "GND",
            "POWER_EN": "POWER_EN", "~{SYS_RESET}": "SYS_RESET_N", "~{FORCE_RECOVERY}": "FORCE_RECOVERY_N",
            "PMIC_BBAT": "PMIC_BBAT", "GPIO14/PWM": "FAN_PWM_3V3", "Fan_Tach/GPIO08": "FAN_TACH_3V3",
            "UART2_TXD": "DEBUG_TX", "UART2_RXD": "DEBUG_RX", "USB0_D_P": "USB0_D_P", "USB0_D_N": "USB0_D_N"}


def build_power(s, vin="VIN"):
    s.group("1. 5 V / 4 A buck -> module VDD_IN + USB/HDMI 5 V",
            "Same hot-loop rules as Level 5, bigger currents. C3 + C4 hug U1 VIN/GND.\n"
            "Teaching simplification: Orin NX at 25 W wants more than 4 A - use a bigger buck there.")
    C(s, "C1", "22u/35V", vin, fp=C1210)
    C(s, "C2", "22u/35V", vin, fp=C1210)
    C(s, "C3", "100n/50V", vin)
    u1 = s.add("Regulator_Switching:LMR33640ADDA", "U1", "LMR33640ADDA",
               fp="Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias")
    s.tie(u1, {"VIN": vin, "GND": "GND", "EN": "EN_5V", "PG": "PG_5V", "FB": "FB_5V",
               "VCC": "VCC_5V", "BOOT": "BOOT_5V", "SW": "SW_5V"})
    R(s, "R1", "100k", vin, "EN_5V")
    C(s, "C4", "1u", "VCC_5V")
    C(s, "C5", "100n", "BOOT_5V", "SW_5V")
    L(s, "L1", "4.7uH", "SW_5V", "+5V", fp=XAL6060)
    for i in (6, 7, 8):
        C(s, "C%d" % i, "22u", "+5V", fp=C1210)
    C(s, "C9", "100n", "+5V")
    R(s, "R2", "100k", "+5V", "FB_5V")
    R(s, "R3", "24.9k", "FB_5V", "GND")
    R(s, "R4", "100k", "+5V", "PG_5V")
    s.flag("+5V")

    s.group("2. 3.3 V / 3 A buck (carrier rail: M.2, cameras, pull-ups)",
            "Enabled by SYS_RESET_N: the carrier rail comes up only after the module releases reset.\n"
            "Vout = 0.8 V * (1 + R5/R6) = 3.33 V. 2.5 MHz -> tiny loop, keep it tight.")
    u2 = s.add("Regulator_Switching:TPS62130", "U2", "TPS62130",
               fp="Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm_ThermalVias")
    s.tie(u2, {"VIN": "+5V", "GND": "GND", "EN": "SYS_RESET_N", "SW": "SW_3V3", "VOS": "+3V3",
               "FB": "FB_3V3", "PG": "PG_3V3", "FSW": "GND", "DEF": "GND", "SS/TR": "SS_3V3"})
    C(s, "C10", "10u", "+5V", fp=C0805)
    C(s, "C11", "100n", "+5V")
    C(s, "C12", "3.3n", "SS_3V3")
    L(s, "L2", "2.2uH", "SW_3V3", "+3V3", fp=XAL4020)
    C(s, "C13", "22u", "+3V3", fp=C0805)
    C(s, "C14", "22u", "+3V3", fp=C0805)
    R(s, "R5", "316k", "+3V3", "FB_3V3", fp=R0402)
    R(s, "R6", "100k", "FB_3V3", "GND", fp=R0402)
    R(s, "R7", "100k", "+3V3", "PG_3V3", fp=R0402)
    R(s, "R8", "1k", "+3V3", "PWR_LED_A")
    LED(s, "D1", "GREEN", "PWR_LED_A")
    s.flag("+3V3")

    s.group("3. Module bulk caps + control", "C15-C18 sit right at the VDD_IN pins (251-260).\n"
            "Teaching simplification: auto power-on (R9 pulls POWER_EN up; jumper J5 holds the module off).")
    for i in range(15, 19):
        C(s, "C%d" % i, "22u", "+5V", fp=C1206)
    R(s, "R9", "100k", "+5V", "POWER_EN", fp=R0402)
    C(s, "C19", "100n", "POWER_EN", fp=C0402)
    HEADER(s, "J5", "NO_AUTO_ON", ["POWER_EN", "GND"])
    for ref, val, net in (("SW1", "RESET", "SYS_RESET_N"), ("SW2", "RECOVERY", "FORCE_RECOVERY_N")):
        sw = s.add("Switch:SW_Push", ref, val, fp="Button_Switch_SMD:SW_SPST_TL3342")
        s.tie(sw, {"1": net, "2": "GND"})
    bt = s.add("Device:Battery_Cell", "BT1", "CR1220", fp="Battery:BatteryHolder_Keystone_3000_1x12mm")
    s.tie(bt, {"+": "RTC_BAT", "-": "GND"})
    R(s, "R10", "1k", "RTC_BAT", "RTC_BAT_R", fp=R0402)
    d = s.add("Device:D_Schottky", "D2", "BAT54", fp="Diode_SMD:D_SOD-323")
    s.tie(d, {"A": "RTC_BAT_R", "K": "PMIC_BBAT"})

    s.group("4. Fan (5 V, 4-pin PWM) with level shifters", "Q1/Q2: 3.3 V module side <-> 5 V fan side.")
    for ref, sig in (("Q1", "PWM"), ("Q2", "TACH")):
        q = s.add("Transistor_FET:BSS138", ref, "BSS138", fp="Package_TO_SOT_SMD:SOT-23")
        s.tie(q, {"G": "+3V3", "S": "FAN_%s_3V3" % sig, "D": "FAN_%s_5V" % sig})
    R(s, "R11", "10k", "+3V3", "FAN_PWM_3V3", fp=R0402)
    R(s, "R12", "10k", "+3V3", "FAN_TACH_3V3", fp=R0402)
    R(s, "R13", "10k", "+5V", "FAN_PWM_5V", fp=R0402)
    R(s, "R14", "10k", "+5V", "FAN_TACH_5V", fp=R0402)
    jf = s.add("Connector_Generic_MountingPin:Conn_01x04_MountingPin", "J6", "FAN",
               fp="Connector_Molex:Molex_PicoBlade_53398-0471_1x04-1MP_P1.25mm_Vertical")
    s.tie(jf, {"1": "GND", "2": "+5V", "3": "FAN_TACH_5V", "4": "FAN_PWM_5V", "MP": "GND"})

    s.group("5. Bring-up: recovery USB-C (USB0) + debug UART",
            "Flash the module through J7 while holding RECOVERY. J8 = serial console.")
    j7 = s.add("Connector:USB_C_Receptacle_USB2.0_16P", "J7", "USB_C_RECOVERY",
               fp="Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal")
    s.tie(j7, {"VBUS": "VBUS_REC", "GND": "GND", "SHIELD": "GND", "CC1": "REC_CC1", "CC2": "REC_CC2",
               "D+": "USB0_D_P", "D-": "USB0_D_N", "SBU1": None, "SBU2": None})
    R(s, "R15", "5.1k", "REC_CC1", "GND", fp=R0402)
    R(s, "R16", "5.1k", "REC_CC2", "GND", fp=R0402)
    R(s, "R17", "100k", "VBUS_REC", "GND", fp=R0402)
    e = s.add("Power_Protection:USBLC6-2SC6", "U3", "USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6")
    s.tie(e, {"I/O1": "USB0_D_N", "I/O2": "USB0_D_P", "VBUS": "VBUS_REC", "GND": "GND"})
    HEADER(s, "J8", "DEBUG_UART", ["DEBUG_TX", "DEBUG_RX", "GND"])

    s.group("6. Mechanics", "H1-H4: board corners (M3). H5/H6: module standoffs (M2.5) - place them from\n"
                            "NVIDIA's module drawing. Keep the heatsink/fan area above the module free of tall parts.")
    for i in range(1, 5):
        h = s.add("Mechanical:MountingHole_Pad", "H%d" % i, "M3", fp="MountingHole:MountingHole_3.2mm_M3_Pad_Via")
        s.tie(h, {"1": "GND"})
    for i in (5, 6):
        h = s.add("Mechanical:MountingHole_Pad", "H%d" % i, "M2.5 module", fp="MountingHole:MountingHole_2.7mm_M2.5_Pad_Via")
        s.tie(h, {"1": "GND"})


if __name__ == "__main__":
    from jetson import add_jetson
    with Level(14, "level_14_module_power", "Level 14 - Module socket + power tree + mechanics",
               ["VIN (9-20 V) -> 5 V/4 A buck -> module; 5 V -> 3.3 V buck; power/reset/recovery; fan; RTC",
                "Lesson: 260-pin SO-DIMM fanout, power tree placement, standoffs + heatsink keep-out"]) as s:
        s.group("0. Input (from Level 6's front end)")
        j = s.add("Connector_Generic:Conn_01x02", "J2", "VIN_9-20V",
                  fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal")
        s.tie(j, {"1": "VIN", "2": "GND"})
        s.flag("VIN", "GND")
        add_jetson(s, power_ties(), units=["POWER", "SYSTEM", "USB", "IO"])
        build_power(s, vin="VIN")
