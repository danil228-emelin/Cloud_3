# cloud-dashboard/app.py
from flask import Flask, render_template_string
import paho.mqtt.client as mqtt
from threading import Lock
import json

app = Flask(__name__)

ALERTS = []
alerts_lock = Lock()

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Cloud dashboard connected to MQTT")
        client.subscribe("cloud/alerts")
    else:
        print(f"❌ MQTT connection failed: {rc}")

def on_message(client, userdata, msg):
    try:
        temp = float(msg.payload.decode())
        alert = {
            "temperature": temp,
            "topic": msg.topic,
            "timestamp": time.time()
        }
        with alerts_lock:
            ALERTS.insert(0, alert)
            if len(ALERTS) > 50:
                ALERTS.pop()
        print(f"🚨 Alert received: {temp}°C")
    except Exception as e:
        print(f"⚠️ Error parsing message: {e}")

# Инициализация MQTT клиента
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "cloud-dashboard")
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect("mosquitto-cloud", 1883, 60)
mqtt_client.loop_start()

# Простая HTML-страница
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>🔥 Critical Alerts Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body { font-family: Arial; padding: 20px; background: #f0f0f0; }
        .alert { background: #ffebee; border-left: 4px solid #f44336; padding: 10px; margin: 10px 0; }
        h1 { color: #d32f2f; }
    </style>
</head>
<body>
    <h1>🚨 Critical Temperature Alerts (>80°C)</h1>
    {% if alerts %}
        {% for alert in alerts %}
            <div class="alert">
                <strong>{{ "%.2f"|format(alert.temperature) }}°C</strong>
                at {{ "%.0f"|format(alert.timestamp) }}
            </div>
        {% endfor %}
    {% else %}
        <p>No critical alerts yet.</p>
    {% endif %}
    <p><em>Page auto-refreshes every 5 seconds.</em></p>
</body>
</html>
'''

@app.route('/')
def dashboard():
    with alerts_lock:
        current_alerts = list(ALERTS)
    return render_template_string(HTML_TEMPLATE, alerts=current_alerts)

if __name__ == '__main__':
    import time
    app.run(host='0.0.0.0', port=5000, debug=False)