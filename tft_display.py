import time
import lgpio

PIN_RST = 23  # Physical Pin 16
PIN_CS  = 24  # Physical Pin 18
PIN_RS  = 25  # Physical Pin 22
PIN_WR  = 12  # Physical Pin 32

CTRL_PINS = [PIN_RST, PIN_CS, PIN_RS, PIN_WR]
DATA_PINS = [4, 17, 27, 22, 5, 6, 13, 26]  # D0..D7

h = lgpio.gpiochip_open(0)
for p in CTRL_PINS:
    lgpio.gpio_claim_output(h, p, 1)
lgpio.group_claim_output(h, DATA_PINS, [0] * 8)

def write_byte(val):
    lgpio.group_write(h, DATA_PINS[0], val, 0xFF)
    lgpio.gpio_write(h, PIN_WR, 0)
    time.sleep(0.00001)  # Extra pulse width for breadboard jumper capacitance
    lgpio.gpio_write(h, PIN_WR, 1)

def write_cmd8(cmd):
    lgpio.gpio_write(h, PIN_RS, 0)
    write_byte(cmd)

def write_data8(data):
    lgpio.gpio_write(h, PIN_RS, 1)
    write_byte(data)

def write_reg16(reg, val):
    lgpio.gpio_write(h, PIN_RS, 0)
    write_byte(reg >> 8)
    write_byte(reg & 0xFF)
    lgpio.gpio_write(h, PIN_RS, 1)
    write_byte(val >> 8)
    write_byte(val & 0xFF)

def hw_reset():
    lgpio.gpio_write(h, PIN_CS, 1)
    lgpio.gpio_write(h, PIN_RST, 1)
    time.sleep(0.05)
    lgpio.gpio_write(h, PIN_RST, 0)
    time.sleep(0.1)
    lgpio.gpio_write(h, PIN_RST, 1)
    time.sleep(0.15)
    lgpio.gpio_write(h, PIN_CS, 0)

try:
    # --- TEST 1: ILI9341 / ST7789 / ILI9342 (Cyan) ---
    print("Test 1: Testing ILI9341 family (Should turn CYAN)...")
    hw_reset()
    write_cmd8(0x01); time.sleep(0.15)
    write_cmd8(0x11); time.sleep(0.15)
    write_cmd8(0x3A); write_data8(0x55)
    write_cmd8(0x36); write_data8(0x28)
    write_cmd8(0x29); time.sleep(0.05)
    write_cmd8(0x2C)
    lgpio.gpio_write(h, PIN_RS, 1)
    for _ in range(320 * 240):
        write_byte(0x07); write_byte(0xFF)  # Cyan
    time.sleep(2)

    # --- TEST 2: ILI9325 / SPFD5408 / ILI9328 (Bright Green) ---
    print("Test 2: Testing ILI9325 / SPFD5408 family (Should turn GREEN)...")
    hw_reset()
    write_reg16(0x0001, 0x0100)
    write_reg16(0x0002, 0x0700)
    write_reg16(0x0003, 0x1030)
    write_reg16(0x0004, 0x0000)
    write_reg16(0x0008, 0x0207)
    write_reg16(0x0009, 0x0000)
    write_reg16(0x0010, 0x0000)
    write_reg16(0x0011, 0x0007)
    write_reg16(0x0012, 0x0000)
    write_reg16(0x0013, 0x0000)
    time.sleep(0.1)
    write_reg16(0x0010, 0x1690)
    write_reg16(0x0011, 0x0227)
    time.sleep(0.1)
    write_reg16(0x0012, 0x001D)
    time.sleep(0.1)
    write_reg16(0x0013, 0x0800)
    write_reg16(0x0029, 0x0014)
    time.sleep(0.1)
    write_reg16(0x0020, 0x0000)
    write_reg16(0x0021, 0x0000)
    write_reg16(0x0050, 0x0000)
    write_reg16(0x0051, 0x00EF)
    write_reg16(0x0052, 0x0000)
    write_reg16(0x0053, 0x013F)
    write_reg16(0x0060, 0xA700)
    write_reg16(0x0061, 0x0001)
    write_reg16(0x0090, 0x0010)
    write_reg16(0x0007, 0x0133)  # Display ON
    time.sleep(0.05)
    # Write to GRAM register 0x0022
    lgpio.gpio_write(h, PIN_RS, 0)
    write_byte(0x00); write_byte(0x22)
    lgpio.gpio_write(h, PIN_RS, 1)
    for _ in range(320 * 240):
        write_byte(0x07); write_byte(0xE0)  # Green
    time.sleep(2)

    # --- TEST 3: HX8347-D / HX8347-G (Bright Blue) ---
    print("Test 3: Testing HX8347 family (Should turn BLUE)...")
    hw_reset()
    for reg, val in [(0x18,0x36),(0x19,0x01),(0x01,0x00),(0x1F,0x88),(0x1F,0x80),
                     (0x1F,0x90),(0x1F,0xD0),(0x17,0x05),(0x28,0x38),(0x28,0x3C)]:
        write_cmd8(reg); write_data8(val); time.sleep(0.01)
    write_cmd8(0x22)
    lgpio.gpio_write(h, PIN_RS, 1)
    for _ in range(320 * 240):
        write_byte(0x00); write_byte(0x1F)  # Blue

    print("All 3 tests finished!")
finally:
    lgpio.gpio_write(h, PIN_CS, 1)
    lgpio.gpiochip_close(h)