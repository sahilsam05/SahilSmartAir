from app.mqtt_publisher import create_mqtt_client, publish_reading, disconnect_mqtt

try:
    create_mqtt_client()

    test_reading = {
        "device": "SmartAir-RaspberryPi",
        "temperature": 21.5,
        "humidity": 55.0,
        "pressure": 1025.5,
        "tvoc": 0.25,
        "formaldehyde": 0,
        "co2": 520,
        "co2_type": "estimated"
    }

    publish_reading(test_reading)

finally:
    disconnect_mqtt()
