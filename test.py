from machine import Pin
import time

# Trigger input from main ESP32 GPIO 25
trigger = Pin(13, Pin.IN)

print("==============================")
print(" ESP32-CAM TRIGGER TEST")
print("==============================")
print("Waiting for RFID trigger...")

last_trigger = 0

while True:
    if trigger.value() == 1:

        current_time = time.ticks_ms()

        if time.ticks_diff(current_time, last_trigger) > 1000:
            last_trigger = current_time

            print("RFID trigger received!")
            print("Camera photo trigger detected!")

        time.sleep(0.3)

    time.sleep(0.05)