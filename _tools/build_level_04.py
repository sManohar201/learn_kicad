from course import *  # noqa: F403

with Level(4, "level_04_stm32", "Level 4 - STM32F103 minimal board",
           ["5V in -> 3.3V LDO -> STM32F103C8 (LQFP-48), 8 MHz crystal, SWD, LED, GPIO header",
            "Lesson: decoupling at every VDD pin, crystal tight to the MCU, fine-pitch fanout"]) as s:
    s.group("1. Power", "J1 = 5 V + UART. U2 makes 3.3 V.")
    HEADER(s, "J1", "PWR_UART", ["+5V", "GND", "UART_TX", "UART_RX"])
    u2 = s.add("Regulator_Linear:AP2112K-3.3", "U2", "AP2112K-3.3", fp="Package_TO_SOT_SMD:SOT-23-5")
    s.tie(u2, {"VIN": "+5V", "EN": "+5V", "GND": "GND", "VOUT": "+3V3", "NC": None})
    C(s, "C11", "1u", "+5V")
    C(s, "C12", "10u", "+3V3", fp=C0805)
    s.flag("+5V", "GND")

    s.group("2. MCU", "One 100n per VDD pin (C1-C3) + VBAT (C6). VDDA gets its own filter: FB1 + C4 + C5.")
    u1 = s.add("MCU_ST_STM32F1:STM32F103C8Tx", "U1", "STM32F103C8T6", fp="Package_QFP:LQFP-48_7x7mm_P0.5mm")
    ties = {"VDD": "+3V3", "VBAT": "+3V3", "VSS": "GND", "VSSA": "GND", "VDDA": "+3V3A",
            "NRST": "NRST", "BOOT0": "BOOT0", "PB2": "BOOT1",
            "PD0": "OSC_IN", "PD1": "OSC_OUT", "PC13": "LED_PIN",
            "PA13": "SWDIO", "PA14": "SWCLK", "PA9": "UART_TX", "PA10": "UART_RX",
            "PB6": "I2C_SCL", "PB7": "I2C_SDA"}
    for i in range(8):
        ties["PA%d" % i] = "PA%d" % i
    s.tie(u1, ties, nc_rest=True)
    for i in (1, 2, 3):
        C(s, "C%d" % i, "100n", "+3V3")
    FB(s, "FB1", "600R@100M", "+3V3", "+3V3A")
    C(s, "C4", "1u", "+3V3A")
    C(s, "C5", "100n", "+3V3A")
    s.flag("+3V3A")
    C(s, "C6", "100n", "+3V3")
    C(s, "C7", "4.7u", "+3V3", fp=C0805)

    s.group("3. Clock, reset, boot", "Y1 + C9/C10 as close to pins 5/6 as physically possible.")
    y1 = s.add("Device:Crystal_GND24", "Y1", "8MHz", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm")
    s.tie(y1, {"1": "OSC_IN", "3": "OSC_OUT", "2": "GND", "4": "GND"})
    C(s, "C9", "20p", "OSC_IN", fp=C0402)
    C(s, "C10", "20p", "OSC_OUT", fp=C0402)
    C(s, "C8", "100n", "NRST")
    sw = s.add("Switch:SW_Push", "SW1", "RESET", fp="Button_Switch_SMD:SW_SPST_TL3342")
    s.tie(sw, {"1": "NRST", "2": "GND"})
    R(s, "R1", "10k", "BOOT0", "GND")
    R(s, "R2", "10k", "BOOT1", "GND")

    s.group("4. Debug, LED, GPIO", "J2 = SWD (to an ST-Link). J3 breaks out PA0-PA7 + I2C.")
    HEADER(s, "J2", "SWD", ["+3V3", "SWDIO", "SWCLK", "NRST", "GND"])
    LED(s, "D1", "GREEN", "+3V3", "LED_K")
    R(s, "R3", "1k", "LED_K", "LED_PIN")
    j3 = s.add("Connector_Generic:Conn_02x06_Odd_Even", "J3", "GPIO", fp=HDR2 % 6)
    s.tie(j3, {"1": "PA0", "2": "PA1", "3": "PA2", "4": "PA3", "5": "PA4", "6": "PA5",
               "7": "PA6", "8": "PA7", "9": "I2C_SCL", "10": "I2C_SDA", "11": "+3V3", "12": "GND"})
