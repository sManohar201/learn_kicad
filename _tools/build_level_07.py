from course import *  # noqa: F403

USBA = "Connector_USB:USB_A_Molex_67643_Horizontal"


def build_hub(s):
    """USB 2.0 hub: USB-C upstream, 2 x USB-A downstream (USB2514B, ports 3/4 disabled)."""
    s.group("1. Upstream USB-C", "U2 (ESD) sits right behind J1: connector -> ESD -> rest of board.\n"
                                 "UP_P/UP_N are a 90-ohm differential pair.")
    j1 = s.add("Connector:USB_C_Receptacle_USB2.0_16P", "J1", "USB_C_UP",
               fp="Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal")
    s.tie(j1, {"VBUS": "VBUS", "GND": "GND", "SHIELD": "GND", "CC1": "CC1", "CC2": "CC2",
               "D+": "UP_P", "D-": "UP_N", "SBU1": None, "SBU2": None})
    R(s, "R1", "5.1k", "CC1", "GND")
    R(s, "R2", "5.1k", "CC2", "GND")
    esd = s.add("Power_Protection:USBLC6-2SC6", "U2", "USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6")
    s.tie(esd, {"I/O1": "UP_N", "I/O2": "UP_P", "VBUS": "VBUS", "GND": "GND"})
    f1 = s.add("Device:Polyfuse", "F1", "1.5A", fp="Fuse:Fuse_1206_3216Metric")
    s.tie(f1, {"1": "VBUS", "2": "+5V"})
    C(s, "C1", "10u", "+5V", fp=C0805)
    s.flag("VBUS", "GND", "+5V")

    s.group("2. 3.3 V for the hub")
    u3 = s.add("Regulator_Linear:AP2112K-3.3", "U3", "AP2112K-3.3", fp="Package_TO_SOT_SMD:SOT-23-5")
    s.tie(u3, {"VIN": "+5V", "EN": "+5V", "GND": "GND", "VOUT": "+3V3", "NC": None})
    C(s, "C2", "1u", "+5V")
    C(s, "C3", "4.7u", "+3V3", fp=C0805)
    R(s, "R3", "1k", "+3V3", "LED_A")
    LED(s, "D1", "GREEN", "LED_A")

    s.group("3. Hub IC", "One 100n per VDD pin (C4-C9), each on its own pin. Y1 + C10/C11 tight to pins 32/33.\n"
                         "Ports 3/4 are disabled by pulling their D+/D- to 3.3 V.")
    u1 = s.add("Interface_USB:USB2514B_Bi", "U1", "USB2514B",
               fp="Package_DFN_QFN:QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm")
    s.tie(u1, {"VDDA33": "+3V3", "VDD33": "+3V3", "VSS": "GND", "TEST": "GND",
               "USBDP_UP": "UP_P", "USBDM_UP": "UP_N",
               "USBDP_DN1/PRT_DIS_P1": "DN1_P", "USBDM_DN1/PRT_DIS_M1": "DN1_N",
               "USBDP_DN2/PRT_DIS_P2": "DN2_P", "USBDM_DN2/PRT_DIS_M2": "DN2_N",
               "USBDP_DN3/PRT_DIS_P3": "+3V3", "USBDM_DN3/PRT_DIS_M3": "+3V3",
               "USBDP_DN4/PRT_DIS_P4": "+3V3", "USBDM_DN4/PRT_DIS_M4": "+3V3",
               "PRTPWR1/BC_EN1": "PRTPWR1", "PRTPWR2/BC_EN2": "PRTPWR2",
               "PRTPWR3/BC_EN3": None, "PRTPWR4/BC_EN4": None,
               "OCS_N1": "OCS1_N", "OCS_N2": "OCS2_N", "OCS_N3": "+3V3", "OCS_N4": "+3V3",
               "CRFILT": "CRFILT", "PLLFILT": "PLLFILT", "RBIAS": "RBIAS",
               "XTALIN/CLKIN": "XTAL_IN", "XTALOUT": "XTAL_OUT",
               "RESET_N": "RESET_N", "VBUS_DET": "VBUS_DET",
               "SDA/SMBDATA/NON_REM1": "STRAP1", "SCL/SMBCLK/CFG_SEL0": "STRAP2",
               "HS_IND/CFG_SEL1": "STRAP3", "SUSP_IND/LOCAL_PWR/NON_REM0": "STRAP4"})
    for i in range(4, 10):
        C(s, "C%d" % i, "100n", "+3V3", fp=C0402)
    C(s, "C12", "1u", "CRFILT", fp=C0402)
    C(s, "C13", "1u", "PLLFILT", fp=C0402)
    R(s, "R4", "12k 1%", "RBIAS", "GND", fp=R0402)
    for i, strap in enumerate(("STRAP1", "STRAP2", "STRAP3", "STRAP4"), 5):
        R(s, "R%d" % i, "10k", strap, "GND", fp=R0402)
    R(s, "R9", "10k", "+3V3", "RESET_N", fp=R0402)
    C(s, "C14", "100n", "RESET_N", fp=C0402)
    R(s, "R10", "100k", "VBUS", "VBUS_DET", fp=R0402)
    R(s, "R11", "100k", "VBUS_DET", "GND", fp=R0402)

    s.group("4. Crystal")
    y1 = s.add("Device:Crystal_GND24", "Y1", "24MHz", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm")
    s.tie(y1, {"1": "XTAL_IN", "3": "XTAL_OUT", "2": "GND", "4": "GND"})
    R(s, "R12", "1M", "XTAL_IN", "XTAL_OUT", fp=R0402)
    C(s, "C10", "18p", "XTAL_IN", fp=C0402)
    C(s, "C11", "18p", "XTAL_OUT", fp=C0402)

    for n in (1, 2):
        s.group("%d. Downstream port %d" % (4 + n, n),
                "Order along the pair: U1 -> ESD (U%d) -> J%d. Switch U%d feeds VBUS_DN%d."
                % (5 + n, 1 + n, 3 + n, n))
        sw = s.add("Power_Management:AP2171W", "U%d" % (3 + n), "AP2171W", fp="Package_TO_SOT_SMD:SOT-23-5")
        s.tie(sw, {"IN": "+5V", "GND": "GND", "EN": "PRTPWR%d" % n, "~{FLG}": "OCS%d_N" % n,
                   "OUT": "VBUS_DN%d" % n})
        R(s, "R%d" % (12 + n), "10k", "+3V3", "OCS%d_N" % n, fp=R0402)
        C(s, "C%d" % (14 + 2 * n - 1), "22u", "VBUS_DN%d" % n, fp=C1206)
        C(s, "C%d" % (14 + 2 * n), "100n", "VBUS_DN%d" % n)
        e = s.add("Power_Protection:USBLC6-2SC6", "U%d" % (5 + n), "USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6")
        s.tie(e, {"I/O1": "DN%d_N" % n, "I/O2": "DN%d_P" % n, "VBUS": "VBUS_DN%d" % n, "GND": "GND"})
        j = s.add("Connector:USB_A", "J%d" % (1 + n), "USB_A", fp=USBA)
        s.tie(j, {"VBUS": "VBUS_DN%d" % n, "D-": "DN%d_N" % n, "D+": "DN%d_P" % n,
                  "GND": "GND", "Shield": "GND"})


if __name__ == "__main__":
    with Level(7, "level_07_usb_hub", "Level 7 - USB 2.0 hub (2 layers)",
               ["USB-C upstream -> USB2514B hub -> 2 x USB-A downstream",
                "Lesson: first differential pairs (90 ohm), ESD at the connector, crystal placement"]) as s:
        build_hub(s)
