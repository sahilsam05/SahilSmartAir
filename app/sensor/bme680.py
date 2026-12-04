import time
import bme680 as bme680_library


class BME680Sensor:
    def __init__(self, address=0x76):
        self.sensor = bme680_library.BME680(address)

        self.sensor.set_humidity_oversample(
            bme680_library.OS_2X
        )

        self.sensor.set_pressure_oversample(
            bme680_library.OS_4X
        )

        self.sensor.set_temperature_oversample(
            bme680_library.OS_8X
        )

        self.sensor.set_filter(
            bme680_library.FILTER_SIZE_3
        )

    def read_sensor(self):
        while not self.sensor.get_sensor_data():
            time.sleep(0.1)

        data = self.sensor.data

        return {
            "temperature": round(data.temperature, 2),
            "humidity": round(data.humidity, 2),
            "pressure": round(data.pressure, 2),
            "gas_resistance": round(data.gas_resistance, 2)
        }