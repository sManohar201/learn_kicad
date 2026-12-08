from course import *  # noqa: F403

FPC22 = "Connector_FFC-FPC:Hirose_FH12-22S-0.5SH_1x22-1MP_P0.50mm_Horizontal"
# 22-pin 0.5 mm camera pinout (Raspberry Pi CM / Jetson devkit style).
PINOUT = {1: "GND", 2: "D0_N", 3: "D0_P", 4: "GND", 5: "D1_N", 6: "D1_P", 7: "GND", 8: "CK_N", 9: "CK_P",
          10: "GND", 11: "D2_N", 12: "D2_P", 13: "GND", 14: "D3_N", 15: "D3_P", 16: "GND",
          17: "PWDN", 18: "MCLK", 19: "GND", 20: "SCL", 21: "SDA", 22: "+3V3"}
# camera lane -> module CSI pins. Each camera is 4-lane: two CSI bricks, clock from the first.
CAMS = {0: {"D0": "CSI0_D0", "D1": "CSI0_D1", "CK": "CSI0_CLK", "D2": "CSI1_D0", "D3": "CSI1_D1",
            "PWDN": "CAM0_PWDN", "MCLK": "CAM0_MCLK", "SCL": "CAM_I2C_SCL", "SDA": "CAM_I2C_SDA"},
        1: {"D0": "CSI2_D0", "D1": "CSI2_D1", "CK": "CSI2_CLK", "D2": "CSI3_D0", "D3": "CSI3_D1",
            "PWDN": "CAM1_PWDN", "MCLK": "CAM1_MCLK", "SCL": "I2C2_SCL", "SDA": "I2C2_SDA"}}


def csi_ties():
    t = {}
    for c, m in CAMS.items():
        for lane in ("D0", "D1", "CK", "D2", "D3"):
            for pol in "PN":
                t["%s_%s" % (m[lane], pol)] = "CAM%d_%s_%s" % (c, lane, pol)
        for sig in ("PWDN", "MCLK", "SCL", "SDA"):
            t[m[sig]] = "CAM%d_%s" % (c, sig)
    return t


def build_csi(s):
    for c in CAMS:
        s.group("Camera %d (J%d)" % (c, 3 + c),
                "5 pairs (4 data + clock). Match each pair's P/N, then match all data lanes to the clock.")
        j = s.add("Connector_Generic_MountingPin:Conn_01x22_MountingPin", "J%d" % (3 + c), "CAM%d" % c, fp=FPC22)
        jt = {"MP": "GND"}
        for pin, sig in PINOUT.items():
            jt[str(pin)] = sig if sig in ("GND", "+3V3") else "CAM%d_%s" % (c, sig)
        s.tie(j, jt)
        b = 10 + 10 * c
        R(s, "R%d" % (b + 1), "2.2k", "+3V3", "CAM%d_SCL" % c, fp=R0402)
        R(s, "R%d" % (b + 2), "2.2k", "+3V3", "CAM%d_SDA" % c, fp=R0402)
        C(s, "C%d" % (b + 1), "10u", "+3V3", fp=C0805)
        C(s, "C%d" % (b + 2), "100n", "+3V3", fp=C0402)


if __name__ == "__main__":
    jetson_slice(12, "level_12_csi", "Level 12 - Two 4-lane MIPI CSI cameras (Jetson slice)",
                 ["2 x 22-pin 0.5 mm FPC camera connectors, 4 data lanes + clock each",
                  "Lesson: many pairs - intra-pair and inter-pair length matching"],
                 csi_ties(), ["CAMERA", "IO"], build_csi)
