from course import *  # noqa: F403

MKEY = "Connector_PCBEdge:TE_M.2_M_2x38-1MP_P0.5mm"
EKEY = "Connector_PCBEdge:TE_M.2_E_2x38-1MP_P0.5mm"


def m2_ties():
    t = {"PCIE0_CLK_P": "M2M_REFCLK_P", "PCIE0_CLK_N": "M2M_REFCLK_N",
         "~{PCIE0_RST}": "M2M_PERST_N", "~{PCIE0_CLKREQ}": "M2M_CLKREQ_N",
         "PCIE1_CLK_P": "M2E_REFCLK_P", "PCIE1_CLK_N": "M2E_REFCLK_N",
         "~{PCIE1_RST}": "M2E_PERST_N", "~{PCIE1_CLKREQ}": "M2E_CLKREQ_N",
         "~{PCIE_WAKE}": "PCIE_WAKE_N", "CLK_32K_OUT": "SUSCLK_32K",
         "UART1_TXD": "BT_UART_TX", "UART1_RXD": "BT_UART_RX",
         "~{UART1_RTS}": "BT_UART_RTS", "~{UART1_CTS}": "BT_UART_CTS",
         "PCIE1_TX0_P": "M2E_TX0_P", "PCIE1_TX0_N": "M2E_TX0_N",
         "PCIE1_RX0_P": "M2E_RX0_P", "PCIE1_RX0_N": "M2E_RX0_N"}
    for i in range(4):
        for pol in "PN":
            t["PCIE0_TX%d_%s" % (i, pol)] = "M2M_TX%d_%s" % (i, pol)
            t["PCIE0_RX%d_%s" % (i, pol)] = "M2M_RX%d_%s" % (i, pol)
    return t


def build_m2(s):
    s.group("Key M (NVMe SSD) - PCIe x4", "Host TX -> 220n caps (C10-C17) -> PETx. PERx come back to the module.\n"
                                         "REFCLK has no caps. Lanes are matched within each pair.")
    k = 10
    for i in range(4):
        for pol in "PN":
            C(s, "C%d" % k, "220n", "M2M_TX%d_%s" % (i, pol), "M2M_TXC%d_%s" % (i, pol), fp=C0402)
            k += 1
    jm = s.add("Connector:Bus_M.2_Socket_M", "J3", "M.2_KEY_M", fp=MKEY)
    mt = {"3.3V": "+3V3", "GND": "GND", "REFCLKp": "M2M_REFCLK_P", "REFCLKn": "M2M_REFCLK_N",
          "~{PERST}": "M2M_PERST_N", "~{CLKREQ}": "M2M_CLKREQ_N", "~{PEWAKE}": "PCIE_WAKE_N",
          "SUSCLK": "SUSCLK_32K", "DAS/~{DSS}/~{LED1}": "M2M_LED_N", "NC": None, "DEVSLP": None, "PEDET": None}
    for i in range(4):
        sfx = {0: ("PETp0/SATA-A+", "PETn0/SATA-A-", "PERp0/SATA-B-", "PERn0/SATA-B+")}.get(
            i, ("PETp%d" % i, "PETn%d" % i, "PERp%d" % i, "PERn%d" % i))
        mt[sfx[0]] = "M2M_TXC%d_P" % i
        mt[sfx[1]] = "M2M_TXC%d_N" % i
        mt[sfx[2]] = "M2M_RX%d_P" % i
        mt[sfx[3]] = "M2M_RX%d_N" % i
    s.tie(jm, mt)
    C(s, "C18", "22u", "+3V3", fp=C0805)
    C(s, "C19", "22u", "+3V3", fp=C0805)
    C(s, "C20", "100n", "+3V3", fp=C0402)
    R(s, "R10", "10k", "+3V3", "M2M_CLKREQ_N", fp=R0402)
    R(s, "R11", "10k", "+3V3", "PCIE_WAKE_N", fp=R0402)
    R(s, "R12", "1k", "+3V3", "M2M_LED_A", fp=R0402)
    LED(s, "D10", "GREEN", "M2M_LED_A", "M2M_LED_N")
    h = s.add("Mechanical:MountingHole_Pad", "H10", "2280 standoff", fp="MountingHole:MountingHole_2.7mm_M2.5_Pad_Via")
    s.tie(h, {"1": "GND"})

    s.group("Key E (Wi-Fi/BT card) - PCIe x1 + UART", "Same rules, one lane. BT talks over UART1.")
    C(s, "C21", "220n", "M2E_TX0_P", "M2E_TXC0_P", fp=C0402)
    C(s, "C22", "220n", "M2E_TX0_N", "M2E_TXC0_N", fp=C0402)
    je = s.add("Connector:Bus_M.2_Socket_E", "J4", "M.2_KEY_E", fp=EKEY)
    s.tie(je, {"3.3V": "+3V3", "GND": "GND", "PETp0": "M2E_TXC0_P", "PETn0": "M2E_TXC0_N",
               "PERp0": "M2E_RX0_P", "PERn0": "M2E_RX0_N",
               "REFCLKp0": "M2E_REFCLK_P", "REFCLKn0": "M2E_REFCLK_N",
               "~{PERST0}": "M2E_PERST_N", "~{CLKREQ0}": "M2E_CLKREQ_N", "~{PEWAKE0}": "PCIE_WAKE_N",
               "SUSCLK": "M2E_SUSCLK", "UART_RXD": "BT_UART_TX", "UART_TXD": "BT_UART_RX",
               "UART_CTS": "BT_UART_RTS", "UART_RTS": "BT_UART_CTS",
               "~{W_DISABLE1}": "M2E_WDIS1_N", "~{W_DISABLE2}": "M2E_WDIS2_N"}, nc_rest=True)
    C(s, "C23", "22u", "+3V3", fp=C0805)
    C(s, "C24", "100n", "+3V3", fp=C0402)
    R(s, "R13", "10k", "+3V3", "M2E_CLKREQ_N", fp=R0402)
    R(s, "R14", "10k", "+3V3", "M2E_WDIS1_N", fp=R0402)
    R(s, "R15", "10k", "+3V3", "M2E_WDIS2_N", fp=R0402)
    R(s, "R16", "33", "SUSCLK_32K", "M2E_SUSCLK", fp=R0402)
    h = s.add("Mechanical:MountingHole_Pad", "H11", "2230 standoff", fp="MountingHole:MountingHole_2.7mm_M2.5_Pad_Via")
    s.tie(h, {"1": "GND"})


if __name__ == "__main__":
    jetson_slice(13, "level_13_m2", "Level 13 - M.2 Key M (NVMe) + Key E (Wi-Fi) (Jetson slice)",
                 ["PCIe x4 to an NVMe SSD, PCIe x1 + UART to a Wi-Fi/BT card",
                  "Lesson: PCIe - AC caps, refclk, lane/pair matching, mechanical standoffs"],
                 m2_ties(), ["PCIE", "SYSTEM", "IO"], build_m2)
