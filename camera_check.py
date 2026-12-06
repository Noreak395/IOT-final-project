import serial
import time

ser = serial.Serial("COM3", 74880, timeout=1)

print("Listening at 74880 baud...")
print("Press RST now.")

try:
    while True:
        data = ser.read(ser.in_waiting or 1)
        if data:
            print(repr(data))
        time.sleep(0.1)

except KeyboardInterrupt:
    print("Stopped.")

finally:
    ser.close()