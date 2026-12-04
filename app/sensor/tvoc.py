import serial


class TVOCSensor:
    def __init__(self):
        self.sensor = serial.Serial(
            port="/dev/ttyAMA0",
            baudrate=115200,
            timeout=2
        )

    def read_sensor(self):
        while True:
            header = self.sensor.read(1)

            if header != b"\xfe":
                continue

            remaining = self.sensor.read(10)

            if len(remaining) != 10:
                continue

            frame = header + remaining

            if frame[10] != 0x16:
                continue

            checksum = sum(frame[3:9]) & 0xFF

            if checksum != frame[9]:
                continue

            co2 = int.from_bytes(frame[3:5], "big")
            formaldehyde = int.from_bytes(frame[5:7], "big")
            tvoc = int.from_bytes(frame[7:9], "big") / 1000

            return {
                "air_quality": frame[1],
                "co2": co2,
                "formaldehyde": formaldehyde,
                "tvoc": tvoc
            }

    def close(self):
        self.sensor.close()