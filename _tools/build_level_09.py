from course import *  # noqa: F403

PAIRS = ["A", "B", "C", "D"]          # line-side pair names
RJPINS = [(1, 2), (3, 6), (4, 5), (7, 8)]   # T568 pin pairs for MDI0..3


def eth_ties():
    """Module pin -> net for this slice (merged with the others in the capstone)."""
    t = {"GBE_LED_LINK": "LED_LINK_N", "GBE_LED_ACT": "LED_ACT_N"}
    for i in range(4):
        t["GBE_MDI%d_P" % i] = "MDI%d_P" % i
        t["GBE_MDI%d_N" % i] = "MDI%d_N" % i
    return t


def build_ethernet(s):
    s.group("Magnetics (isolation barrier)", "Left of T1 = module side (GND). Right of T1 = cable side (CHASSIS).\n"
                                             "Keep a copper-free gap under T1 between the two worlds.")
    t1 = s.add("Transformer:PT61020EL", "T1", "PT61020EL", fp="Transformer_SMD:Transformer_Ethernet_Bourns_PT61020EL")
    tt = {}
    for i, p in enumerate(PAIRS, 1):
        tt["TD%d+" % i] = "MDI%d_P" % (i - 1)
        tt["TD%d-" % i] = "MDI%d_N" % (i - 1)
        tt["TCT%d" % i] = "TCT%d" % i
        tt["MX%d+" % i] = "L%s_P" % p
        tt["MX%d-" % i] = "L%s_N" % p
        tt["MCT%d" % i] = "MCT%d" % i
    s.tie(t1, tt)
    for i in range(1, 5):
        C(s, "C%d" % (10 + i), "100n", "TCT%d" % i, fp=C0402)
    for i in range(1, 5):
        R(s, "R%d" % (10 + i), "75", "MCT%d" % i, "BOB_SMITH", fp=R0603)
    C(s, "C15", "1n/2kV", "BOB_SMITH", "CHASSIS", fp="Capacitor_SMD:C_1808_4520Metric")

    s.group("RJ45 jack + LEDs", "LED anodes on 3.3 V; the module sinks current through R16/R17.")
    j = s.add("Connector:RJ45_LED_Shielded", "J3", "RJ45", fp="Connector_RJ:RJ45_Amphenol_RJHSE538X")
    jt = {"SH": "CHASSIS", "10": "+3V3", "12": "+3V3", "9": "LED_ACT_K", "11": "LED_LINK_K"}
    for (a, b), p in zip(RJPINS, PAIRS):
        jt[str(a)] = "L%s_P" % p
        jt[str(b)] = "L%s_N" % p
    s.tie(j, jt)
    R(s, "R16", "200", "LED_ACT_K", "LED_ACT_N", fp=R0402)
    R(s, "R17", "200", "LED_LINK_K", "LED_LINK_N", fp=R0402)

    s.group("Chassis ground", "CHASSIS meets GND at ONE spot (C16 + R18). Mounting holes are CHASSIS.")
    C(s, "C16", "4.7n/2kV", "CHASSIS", "GND", fp="Capacitor_SMD:C_1808_4520Metric")
    R(s, "R18", "1M", "CHASSIS", "GND", fp=R1206)
    for i in (1, 2):
        mh = s.add("Mechanical:MountingHole_Pad", "H%d" % i, "M3", fp="MountingHole:MountingHole_3.2mm_M3_Pad_Via")
        s.tie(mh, {"1": "CHASSIS"})


if __name__ == "__main__":
    jetson_slice(9, "level_09_ethernet", "Level 9 - Gigabit Ethernet port (Jetson slice)",
                 ["Jetson module MDI pairs -> Gigabit magnetics -> RJ45 (with LEDs)",
                  "Lesson: isolation gap, chassis vs GND, 100-ohm pairs into a connector"],
                 eth_ties(), ["ETHERNET"], build_ethernet)
