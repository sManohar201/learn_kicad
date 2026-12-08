"""Jetson Orin Nano / Orin NX module (260-pin SO-DIMM) as a multi-unit symbol.

Pin names/numbers taken from antmicro's open-source Jetson Orin Baseboard
(https://github.com/antmicro/jetson-orin-baseboard, Apache-2.0), which follows
NVIDIA's pinout. TEACHING USE: before any real build, re-check every pin against
NVIDIA's "Jetson Orin NX Series and Orin Nano Series Data Sheet" + pinmux sheet.

    from jetson import add_jetson
    add_jetson(s, {"GBE_MDI0_P": "MDI0_P", ...})   # every other signal pin -> no-connect
"""
import re
from kisch import make_block_symbol

FOOTPRINT = "Connector_PCBEdge:SODIMM-260_DDR4_H4.0-5.2_OrientationStd_Socket"
LIB_ID = "Course:Jetson_Orin_SODIMM260"

PINTXT = """
1:GND 2:GND 3:CSI1_D0_N 4:CSI0_D0_N 5:CSI1_D0_P 6:CSI0_D0_P 7:GND 8:GND 
9:CSI1_CLK_N 10:CSI0_CLK_N 11:CSI1_CLK_P 12:CSI0_CLK_P 13:GND 14:GND 15:CSI1_D1_N 16:CSI0_D1_N 
17:CSI1_D1_P 18:CSI0_D1_P 19:GND 20:GND 21:CSI3_D0_N 22:CSI2_D0_N 23:CSI3_D0_P 24:CSI2_D0_P 
25:GND 26:GND 27:CSI3_CLK_N 28:CSI2_CLK_N 29:CSI3_CLK_P 30:CSI2_CLK_P 31:GND 32:GND 
33:CSI3_D1_N 34:CSI2_D1_N 35:CSI3_D1_P 36:CSI2_D1_P 37:GND 38:GND 39:USBSS1_RX_N 40:PCIE2_RX0_N 
41:USBSS1_RX_P 42:PCIE2_RX0_P 43:GND 44:GND 45:USBSS1_TX_N 46:PCIE2_TX0_N 47:USBSS1_TX_P 48:PCIE2_TX0_P 
49:GND 50:GND 51:USBSS2_RX_N 52:PCIE2_CLK_N 53:USBSS2_RX_P 54:PCIE2_CLK_P 55:GND 56:GND 
57:USBSS2_TX_N 58:PCIE3_RX0_N 59:USBSS2_TX_P 60:PCIE3_RX0_P 61:GND 62:GND 63:DP1_TXD0_N 64:PCIE3_TX0_N 
65:DP1_TXD0_P 66:PCIE3_TX0_P 67:GND 68:GND 69:DP1_TXD1_N 70:DSI_D0_N 71:DP1_TXD1_P 72:DSI_D0_P 
73:GND 74:GND 75:DP1_TXD2_N 76:DSI_CLK_N 77:DP1_TXD2_P 78:DSI_CLK_P 79:GND 80:GND 
81:DP1_TXD3_N 82:DSI_D1_N 83:DP1_TXD3_P 84:DSI_D1_P 85:GND 86:GND 87:USB_VBUS_EN0/GPIO00 88:DP0_HPD 
89:SPI0_MOSI 90:DP0_AUX_N 91:SPI0_SCK 92:DP0_AUX_P 93:SPI0_MISO 94:HDMI_CEC 95:~{SPI0_CS0} 96:DP1_HPD 
97:~{SPI0_CS1} 98:DP1_AUX_N 99:UART0_TXD 100:DP1_AUX_P 101:UART0_RXD 102:GND 103:~{UART0_RTS} 104:SPI1_MOSI 
105:~{UART0_CTS} 106:SPI1_SCK 107:GND 108:SPI1_MISO 109:USB0_D_N 110:~{SPI1_CS0} 111:USB0_D_P 112:~{SPI1_CS1} 
113:GND 114:CAM0_PWDN 115:USB1_D_N 116:CAM0_MCLK 117:USB1_D_P 118:GPIO01/CLK 119:GND 120:CAM1_PWDN 
121:USB2_D_N 122:CAM1_MCLK 123:USB2_D_P 124:GPIO02 125:GND 126:GPIO03 127:GPIO04 128:GPIO05 
129:GND 130:GPIO06 131:PCIE0_RX0_N 132:GND 133:PCIE0_RX0_P 134:PCIE0_TX0_N 135:GND 136:PCIE0_TX0_P 
137:PCIE0_RX1_N 138:GND 139:PCIE0_RX1_P 140:PCIE0_TX1_N 141:GND 142:PCIE0_TX1_P 143:CAN_RX 144:GND 
145:CAN_TX 146:GND 147:GND 148:PCIE0_TX2_N 149:PCIE0_RX2_N 150:PCIE0_TX2_P 151:PCIE0_RX2_P 152:GND 
153:GND 154:PCIE0_TX3_N 155:PCIE0_RX3_N 156:PCIE0_TX3_P 157:PCIE0_RX3_P 158:GND 159:GND 160:PCIE0_CLK_N 
161:USBSS0_RX_N 162:PCIE0_CLK_P 163:USBSS0_RX_P 164:GND 165:GND 166:USBSS0_TX_N 167:PCIE1_RX0_N 168:USBSS0_TX_P 
169:PCIE1_RX0_P 170:GND 171:GND 172:PCIE1_TX0_N 173:PCIE1_CLK_N 174:PCIE1_TX0_P 175:PCIE1_CLK_P 176:GND 
177:GND 178:~{MOD_SLEEP} 179:~{PCIE_WAKE} 180:~{PCIE0_CLKREQ} 181:~{PCIE0_RST} 182:~{PCIE1_CLKREQ} 183:~{PCIE1_RST} 184:GBE_MDI0_N 
185:I2C0_SCL 186:GBE_MDI0_P 187:I2C0_SDA 188:GBE_LED_LINK 189:I2C1_SCL 190:GBE_MDI1_N 191:I2C1_SDA 192:GBE_MDI1_P 
193:I2S0_DOUT 194:GBE_LED_ACT 195:I2S0_DIN 196:GBE_MDI2_N 197:I2S0_FS 198:GBE_MDI2_P 199:I2S0_SCLK 200:GND 
201:GND 202:GBE_MDI3_N 203:UART1_TXD 204:GBE_MDI3_P 205:UART1_RXD 206:GPIO07/PWM 207:~{UART1_RTS} 208:Fan_Tach/GPIO08 
209:~{UART1_CTS} 210:CLK_32K_OUT 211:GPIO09/AUD_MCLK 212:GPIO10 213:CAM_I2C_SCL 214:~{FORCE_RECOVERY} 215:CAM_I2C_SDA 216:GPIO11/CLK 
217:MODULE_ID 218:GPIO12/PWM 219:~{PCIE2_RST} 220:I2S1_DOUT 221:~{PCIE2_CLKREQ} 222:I2S1_DIN 223:~{PCIE3_RST} 224:I2S1_FS 
225:~{PCIE3_CLKREQ} 226:I2S1_SCLK 227:PCIE3_CLK_N 228:GPIO13/PWM 229:PCIE3_CLK_P 230:GPIO14/PWM 231:GND 232:I2C2_SCL 
233:~{SHUTDOWN_REQ} 234:I2C2_SDA 235:PMIC_BBAT 236:UART2_TXD 237:POWER_EN 238:UART2_RXD 239:~{SYS_RESET} 240:SLEEP/~{WAKE} 
241:GND 242:GND 243:GND 244:GND 245:GND 246:GND 247:GND 248:GND 
249:GND 250:GND 251:VDD_IN 252:VDD_IN 253:VDD_IN 254:VDD_IN 255:VDD_IN 256:VDD_IN 
257:VDD_IN 258:VDD_IN 259:VDD_IN 260:VDD_IN 261:MP 262:MP 261:MP 262:MP
"""

PINS = {}
for tok in PINTXT.split():
    num, name = tok.split(":", 1)
    PINS[num] = name
PINS.pop("261"), PINS.pop("262")
PINS["MP"] = "MP"   # socket mounting pads

UNITS = [  # (title, matcher)
    ("POWER", lambda n: n in ("GND", "VDD_IN", "MP")),
    ("SYSTEM", lambda n: n.strip("~{}") in ("POWER_EN", "SYS_RESET", "SHUTDOWN_REQ", "FORCE_RECOVERY",
                                           "MOD_SLEEP", "SLEEP/~{WAKE", "PMIC_BBAT", "CLK_32K_OUT", "MODULE_ID")
     or n.startswith("SLEEP")),
    ("ETHERNET", lambda n: n.startswith("GBE")),
    ("USB", lambda n: n.startswith("USB") and not n.startswith("USB_VBUS")),
    ("PCIE", lambda n: "PCIE" in n),
    ("DISPLAY", lambda n: n.startswith(("DP", "DSI", "HDMI"))),
    ("CAMERA", lambda n: n.startswith(("CSI", "CAM"))),
    ("IO", lambda n: True),
]


def _key(n):
    # natural sort so pairs (x_P / x_N) and numbered lanes sit together
    base = n.replace("~{", "").replace("}", "")
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", base)]


def unit_of(name):
    for i, (t, m) in enumerate(UNITS, 1):
        if m(name):
            return i
    raise AssertionError(name)


def _build():
    groups = {i: {} for i in range(1, len(UNITS) + 1)}
    for num, name in PINS.items():
        groups[unit_of(name)].setdefault(name, []).append(num)
    units = []
    for i, (title, _) in enumerate(UNITS, 1):
        names = sorted(groups[i], key=_key)
        entries = [(sorted(groups[i][n], key=lambda x: (len(x), x)), n) for n in names]
        if title == "POWER":
            units.append({"title": title, "left": [e for e in entries if e[1] == "VDD_IN"],
                          "right": [e for e in entries if e[1] != "VDD_IN"]})
            continue
        half = (len(entries) + 1) // 2
        units.append({"title": title, "left": entries[:half], "right": entries[half:]})
    return make_block_symbol(LIB_ID, units, ref="J", value="Jetson_Orin_Module", fp=FOOTPRINT,
                             description="NVIDIA Jetson Orin Nano/NX 260-pin SO-DIMM module (teaching symbol)")


def add_jetson(s, ties, ref="J1", units=None, group_title="Jetson Orin module (J1)"):
    """Place the module, tie the given pin-name -> net map, NC everything else.

    units: unit titles that matter on this board (default all). They go in one group;
    the other units are still placed (all pins no-connect) in a group at the bottom.
    """
    _build()
    s.group(group_title, "Only the pins used on this board are wired; the rest are no-connect (X).")
    late = ("Jetson module: unused units", [], "Every pin here is no-connect on this board.")
    parts = []
    for i, (title, _) in enumerate(UNITS, 1):
        used = not units or title in units
        s.target = None if used else late[1]
        p = s.add(LIB_ID, ref, "Jetson_Orin_Module", fp=FOOTPRINT, unit=i)
        names = {pp["name"] for pp in p.pinmap.values()}
        s.tie(p, {k: v for k, v in ties.items() if k in names}, nc_rest=True)
        parts.append(p)
    s.target = None
    if late[1]:
        s.late_groups.append(late)
    used = {pp["name"] for p in parts for pp in p.pinmap.values()}
    unknown = set(ties) - used
    if unknown:
        raise KeyError("Jetson pins not found: %s" % sorted(unknown))
    return parts


def write_library(root):
    """Write _lib/course.kicad_sym so KiCad finds the 'Course' library (and you can reuse it)."""
    import os
    from kisch import CUSTOM
    _build()
    os.makedirs(os.path.join(root, "_lib"), exist_ok=True)
    body = "".join("\t" + raw.replace('(symbol "Course:', '(symbol "', 1).replace("\n", "\n\t") + "\n"
                   for lid, raw in sorted(CUSTOM.items()) if lid.startswith("Course:"))
    with open(os.path.join(root, "_lib", "course.kicad_sym"), "w", encoding="utf-8", newline="\n") as f:
        f.write('(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "kisch")\n\t(generator_version "10.0")\n'
                + body + ")\n")
