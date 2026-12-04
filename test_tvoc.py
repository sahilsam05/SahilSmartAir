import serial
import time

sensor = serial.Serial(
    port="/dev/serial0",
    baudrate=115200,
    timeout=2
)

print("Listening for TVOC sensor data...")

try:
    while True:
        data = sensor.read(64)

        if data:
            print("Received:", data.hex(" "))

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Test stopped")

finally:
    sensor.close()