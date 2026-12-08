from course import *  # noqa: F403

with Level(3, "level_03_io_sensor", "Level 3 - Buttons, LEDs, I2C sensor (2 layers)",
           ["Host header -> BME280 sensor on I2C, 2 buttons, 2 LEDs",
            "Lesson: solid GND pour on the bottom, vias next to every GND pad, return paths"]) as s:
    s.group("1. Host connector", "Everything enters and leaves through J1. Note the two GND pins.")
    j1 = s.add("Connector_Generic:Conn_02x05_Odd_Even", "J1", "HOST", fp=HDR2 % 5)
    s.tie(j1, {"1": "+3V3", "2": "GND", "3": "SDA", "4": "SCL", "5": "BTN1",
               "6": "BTN2", "7": "LED1", "8": "LED2", "9": "GND", "10": "+3V3"})
    C(s, "C1", "10u", "+3V3", fp=C0805)
    s.flag("+3V3", "GND")

    s.group("2. Sensor (I2C)", "C2/C3 sit on U1's VDD/VDDIO pads. R1/R2 = I2C pull-ups, R7 sets the address.")
    u1 = s.add("Sensor:BME280", "U1", "BME280",
               fp="Package_LGA:Bosch_LGA-8_2.5x2.5mm_P0.65mm_ClockwisePinNumbering")
    s.tie(u1, {"VDD": "+3V3", "VDDIO": "+3V3", "GND": "GND", "CSB": "+3V3",
               "SDI": "SDA", "SCK": "SCL", "SDO": "ADDR"})
    C(s, "C2", "100n", "+3V3")
    C(s, "C3", "100n", "+3V3")
    R(s, "R1", "4.7k", "+3V3", "SDA")
    R(s, "R2", "4.7k", "+3V3", "SCL")
    R(s, "R7", "10k", "ADDR", "GND")   # SDO low = I2C address 0x76

    s.group("3. Buttons", "Pull-up + RC debounce. Pressing shorts the line to GND.")
    for i in (1, 2):
        sw = s.add("Switch:SW_Push", "SW%d" % i, "BTN%d" % i, fp="Button_Switch_SMD:SW_SPST_TL3342")
        s.tie(sw, {"1": "BTN%d" % i, "2": "GND"})
        R(s, "R%d" % (2 + i), "10k", "+3V3", "BTN%d" % i)
        C(s, "C%d" % (3 + i), "100n", "BTN%d" % i)

    s.group("4. LEDs", "Host drives LED1/LED2 high to light them.")
    for i in (1, 2):
        R(s, "R%d" % (4 + i), "330", "LED%d" % i, "LED%d_A" % i)
        LED(s, "D%d" % i, "GREEN" if i == 1 else "RED", "LED%d_A" % i)
