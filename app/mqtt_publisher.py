import os
import json
import ssl
import threading
import paho.mqtt.client as mqtt

from dotenv import load_dotenv

load_dotenv()

AWS_ENDPOINT = os.getenv("AWS_IOT_ENDPOINT")
CLIENT_ID = os.getenv("AWS_IOT_CLIENT_ID")
MQTT_TOPIC = os.getenv("AWS_IOT_TOPIC")

CERT_FOLDER = "certs"

CERTIFICATE = next(
    os.path.join(CERT_FOLDER, file)
    for file in os.listdir(CERT_FOLDER)
    if file.endswith("-certificate.pem.crt")
)

PRIVATE_KEY = next(
    os.path.join(CERT_FOLDER, file)
    for file in os.listdir(CERT_FOLDER)
    if file.endswith("-private.pem.key")
)

ROOT_CA = os.path.join(CERT_FOLDER, "AmazonRootCA1.pem")

mqtt_client = None
connection_event = threading.Event()
connection_error = None


def on_connect(client, userdata, flags, reason_code, properties):
    global connection_error

    if reason_code.is_failure:
        connection_error = str(reason_code)
    else:
        connection_error = None

    connection_event.set()


def create_mqtt_client():

    global mqtt_client, connection_error

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=CLIENT_ID,
        protocol=mqtt.MQTTv311
    )

    client.on_connect = on_connect

    client.tls_set(
        ca_certs=ROOT_CA,
        certfile=CERTIFICATE,
        keyfile=PRIVATE_KEY,
        tls_version=ssl.PROTOCOL_TLS_CLIENT
    )

    connection_event.clear()
    connection_error = None

    client.connect(AWS_ENDPOINT, 8883, 60)
    client.loop_start()

    if not connection_event.wait(timeout=10):
        client.loop_stop()
        client.disconnect()
        raise TimeoutError("AWS MQTT connection timed out")

    if connection_error:
        client.loop_stop()
        client.disconnect()
        raise ConnectionError(connection_error)

    mqtt_client = client

    print("Connected to AWS IoT Core")

    return client


def publish_reading(reading):

    global mqtt_client

    if mqtt_client is None or not mqtt_client.is_connected():
        create_mqtt_client()

    message = json.dumps(reading)

    result = mqtt_client.publish(
        MQTT_TOPIC,
        message,
        qos=1
    )

    result.wait_for_publish(timeout=10)

    if not result.is_published():
        raise TimeoutError("AWS MQTT publish timed out")

    print("SmartAir reading published to AWS:")
    print(message)


def disconnect_mqtt():

    global mqtt_client

    if mqtt_client is not None:
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        mqtt_client = None

        print("Disconnected from AWS IoT Core")
