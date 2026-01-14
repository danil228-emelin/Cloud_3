# edge-sensor/sensor.py
import random
import time
import paho.mqtt.client as mqtt

BROKER = "mosquitto-cloud"
PORT = 1883
TOPIC = "factory/sensor/temp"
CLIENT_ID = "edge-sensor"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Edge sensor connected to MQTT broker")
    else:
        print(f"❌ Failed to connect, return code {rc}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "client-id")
client.on_connect = on_connect
client.connect(BROKER, PORT, 60)

client.loop_start()

try:
    while True:
        temp = round(random.uniform(60.0, 100.0), 2)
        client.publish(TOPIC, str(temp))
        print(f"📤 Published temp: {temp}°C")
        time.sleep(1)
except KeyboardInterrupt:
    print("🛑 Stopping sensor...")
    client.loop_stop()
    client.disconnect()