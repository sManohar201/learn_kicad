from course import *  # noqa: F403

# DP1 runs in HDMI (TMDS) mode. Lane mapping as in antmicro's open Orin baseboard:
# DP1_TXD0 -> HDMI D2, TXD1 -> D1, TXD2 -> D0, TXD3 -> CLK.
LANES = [(0, "D2"), (1, "D1"), (2, "D0"), (3, "CK")]


def hdmi_ties():
    t = {"DP1_HPD": "HPD_MOD", "DP1_AUX_P": "DDC_SCL", "DP1_AUX_N": "DDC_SDA", "HDMI_CEC": "HDMI_CEC"}
    for i, _ in LANES:
        t["DP1_TXD%d_P" % i] = "DP1_TX%d_P" % i
        t["DP1_TXD%d_N" % i] = "DP1_TX%d_N" % i
    return t


def build_hdmi(s):
    s.group("TMDS lanes: AC caps", "C10-C17: the two caps of a lane sit side by side, at the same spot along both lines.")
    k = 10
    for i, lane in LANES:
        for pol in "PN":
            C(s, "C%d" % k, "100n", "DP1_TX%d_%s" % (i, pol), "HDMI_%s_%s" % (lane, pol), fp=C0402)
            k += 1

    s.group("ESD at the connector", "Flow-through parts: the pair runs straight across the pads, no stubs.")
    for ref, (a, b) in (("U10", ("D2", "D1")), ("U11", ("D0", "CK"))):
        u = s.add("Power_Protection:TPD4E05U06DQA", ref, "TPD4E05U06", fp="Package_SON:USON-10_2.5x1.0mm_P0.5mm")
        s.tie(u, {"D1+": "HDMI_%s_P" % a, "D1-": "HDMI_%s_N" % a, "D2+": "HDMI_%s_P" % b,
                  "D2-": "HDMI_%s_N" % b, "GND": "GND"}, nc_rest=True)

    s.group("HDMI connector")
    j = s.add("Connector:HDMI_A", "J3", "HDMI_A", fp="Connector_Video:HDMI_A_Molex_208658-1001_Horizontal")
    jt = {"D2S": "GND", "D1S": "GND", "D0S": "GND", "CKS": "GND", "GND": "GND", "SH": "GND",
          "+5V": "HDMI_5V", "HPD": "HPD_5V", "SCL": "DDC_SCL_5V", "SDA": "DDC_SDA_5V",
          "CEC": "HDMI_CEC", "UTILITY": None}
    for _, lane in LANES:
        nm = "CK" if lane == "CK" else lane
        jt[nm + "+"] = "HDMI_%s_P" % lane
        jt[nm + "-"] = "HDMI_%s_N" % lane
    s.tie(j, jt)

    s.group("DDC level shift (3.3 V <-> 5 V) + HPD + 5 V", "Slow signals: keep them away from the TMDS pairs.")
    for ref, sig in (("Q10", "SCL"), ("Q11", "SDA")):
        q = s.add("Transistor_FET:BSS138", ref, "BSS138", fp="Package_TO_SOT_SMD:SOT-23")
        s.tie(q, {"G": "+3V3", "S": "DDC_%s" % sig, "D": "DDC_%s_5V" % sig})
    R(s, "R10", "4.7k", "+3V3", "DDC_SCL", fp=R0402)
    R(s, "R11", "4.7k", "+3V3", "DDC_SDA", fp=R0402)
    R(s, "R12", "2.2k", "HDMI_5V", "DDC_SCL_5V", fp=R0402)
    R(s, "R13", "2.2k", "HDMI_5V", "DDC_SDA_5V", fp=R0402)
    R(s, "R14", "10k", "HPD_5V", "HPD_MOD", fp=R0402)
    R(s, "R15", "20k", "HPD_MOD", "GND", fp=R0402)
    R(s, "R16", "27k", "+3V3", "HDMI_CEC", fp=R0402)
    f = s.add("Device:Polyfuse", "F10", "0.5A", fp="Fuse:Fuse_0805_2012Metric")
    s.tie(f, {"1": "+5V", "2": "HDMI_5V_F"})
    d = s.add("Device:D_Schottky", "D10", "BAT54", fp="Diode_SMD:D_SOD-323")
    s.tie(d, {"A": "HDMI_5V_F", "K": "HDMI_5V"})
    C(s, "C18", "100n", "HDMI_5V")
    s.flag("HDMI_5V")


if __name__ == "__main__":
    jetson_slice(11, "level_11_hdmi", "Level 11 - HDMI output (Jetson slice)",
                 ["Module DP1 lanes in HDMI mode -> AC caps -> ESD -> HDMI-A; DDC level shift; HPD",
                  "Lesson: 4 high-speed lanes into one connector, ESD placement, slow vs fast signals"],
                 hdmi_ties(), ["DISPLAY"], build_hdmi)
