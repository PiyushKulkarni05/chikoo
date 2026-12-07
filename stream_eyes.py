import time
import serial
import cv2
import numpy as np

PORT = '/dev/ttyUSB0'  # Update if ls showed /dev/ttyACM0
ser = serial.Serial(PORT, 921600, timeout=1)
time.sleep(2)  # Wait for ESP32 auto-reset

CYAN = 0x07FF

def send_frame(gray_img, color=CYAN):
    resized = cv2.resize(gray_img, (320, 240), interpolation=cv2.INTER_AREA)
    _, binary = cv2.threshold(resized, 60, 1, cv2.THRESH_BINARY)
    packed = np.packbits(binary.flatten()).tobytes()
    header = bytes([0xAA, 0x55, (color >> 8) & 0xFF, color & 0xFF])
    ser.write(header + packed)

# Demo: Stream live generated blinking eye frames from Pi to ESP32 at ~25 FPS
print("Streaming live eye animation from Raspberry Pi to ESP32...")
try:
    heights = [110, 110, 110, 80, 40, 12, 40, 80, 110, 110]
    while True:
        for h in heights:
            frame = np.zeros((240, 320), dtype=np.uint8)
            y1 = (240 - h) // 2
            y2 = y1 + h
            cv2.rectangle(frame, (55, y1), (135, y2), 255, -1)
            cv2.rectangle(frame, (185, y1), (265, y2), 255, -1)
            send_frame(frame, CYAN)
            time.sleep(0.03)
except KeyboardInterrupt:
    ser.close()
    print("Stopped.")