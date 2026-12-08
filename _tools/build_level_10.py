from course import *  # noqa: F403

PORTS = (1, 2)   # module USBSS1 + USB1 -> port A, USBSS2 + USB2 -> port B


def usb3_ties():
    t = {"USB_VBUS_EN0/GPIO00": "USB_VBUS_EN", "GPIO02": "USB_OC_N"}
    for n in PORTS:
        t.update({"USBSS%d_TX_P" % n: "SS%d_TX_P" % n, "USBSS%d_TX_N" % n: "SS%d_TX_N" % n,
                  "USBSS%d_RX_P" % n: "SS%d_RX_P" % n, "USBSS%d_RX_N" % n: "SS%d_RX_N" % n,
                  "USB%d_D_P" % n: "USB%d_D_P" % n, "USB%d_D_N" % n: "USB%d_D_N" % n})
    return t


def build_usb3(s):
    R(s, "R10", "10k", "+3V3", "USB_OC_N", fp=R0402)
    for k, n in enumerate(PORTS):
        b = 10 * (k + 1)   # port 1 -> parts x1x, port 2 -> x2x
        s.group("USB 3 port %d (module USBSS%d + USB%d)" % (k + 1, n, n),
                "TX: module -> C%d/C%d (100n AC caps, side by side) -> ESD -> connector.\n"
                "RX comes straight from the connector. Match P/N lengths inside every pair."
                % (b + 1, b + 2))
        C(s, "C%d" % (b + 1), "100n", "SS%d_TX_P" % n, "SS%d_TXC_P" % n, fp=C0402)
        C(s, "C%d" % (b + 2), "100n", "SS%d_TX_N" % n, "SS%d_TXC_N" % n, fp=C0402)
        esd = s.add("Power_Protection:TPD4EUSB30", "U%d" % (b + 1), "TPD4EUSB30", fp="Package_SON:USON-10_2.5x1.0mm_P0.5mm")
        s.tie(esd, {"D1+": "SS%d_TXC_P" % n, "D1-": "SS%d_TXC_N" % n,
                    "D2+": "SS%d_RX_P" % n, "D2-": "SS%d_RX_N" % n, "GND": "GND"}, nc_rest=True)
        e2 = s.add("Power_Protection:USBLC6-2SC6", "U%d" % (b + 2), "USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6")
        s.tie(e2, {"I/O1": "USB%d_D_N" % n, "I/O2": "USB%d_D_P" % n, "VBUS": "VBUS%d" % n, "GND": "GND"})
        sw = s.add("Power_Management:TPS2065CDBV", "U%d" % (b + 3), "TPS2065C", fp="Package_TO_SOT_SMD:SOT-23-5")
        s.tie(sw, {"IN": "+5V", "GND": "GND", "EN": "USB_VBUS_EN", "~{FLT}": "USB_OC_N", "OUT": "VBUS%d" % n})
        C(s, "C%d" % (b + 3), "1u", "+5V")
        C(s, "C%d" % (b + 4), "47u", "VBUS%d" % n, fp=C1210)
        C(s, "C%d" % (b + 5), "100n", "VBUS%d" % n)
        j = s.add("Connector:USB3_A", "J%d" % (2 + n), "USB3_A", fp="Connector_USB:USB3_A_Molex_48393-001")
        s.tie(j, {"VBUS": "VBUS%d" % n, "D-": "USB%d_D_N" % n, "D+": "USB%d_D_P" % n, "GND": "GND",
                  "SSTX+": "SS%d_TXC_P" % n, "SSTX-": "SS%d_TXC_N" % n,
                  "SSRX+": "SS%d_RX_P" % n, "SSRX-": "SS%d_RX_N" % n,
                  "DRAIN": "GND", "SHIELD": "GND"})


if __name__ == "__main__":
    jetson_slice(10, "level_10_usb3", "Level 10 - USB 3 ports (Jetson slice)",
                 ["2 x USB 3.2 Type-A: SuperSpeed TX/RX pairs + USB 2 pair + switched VBUS",
                  "Lesson: AC caps, skew matching, clean via transitions on 85-90 ohm pairs"],
                 usb3_ties(), ["USB", "IO"], build_usb3)
