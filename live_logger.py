import paho.mqtt.client as mqtt
import json
import csv
import os
from datetime import datetime

# =========================
# MQTT CONFIGURATION
# =========================

BROKER = "10.31.61.14"
PORT = 1883
USERNAME = "mqttuser"
PASSWORD = "StrongSecret123"

INPUT_TOPIC = "smartcampus/env/wartsila/sensor/data"
OUTPUT_TOPIC = "smartcampus/env/wartsila/actuator/tv"

CSV_FILE = "live_data.csv"

# =========================
# STORE LATEST SENSOR DATA
# =========================

latest_sensor = {
    "light": None,
    "noise": None,
    "motion": None
}

# =========================
# CREATE CSV IF NOT EXISTS
# =========================

if not os.path.exists(CSV_FILE):

    with open(CSV_FILE, mode='w', newline='') as file:

        writer = csv.writer(file)

        writer.writerow([
            "timestamp",
            "light",
            "noise",
            "motion",
            "state"
        ])

# =========================
# MQTT CALLBACKS
# =========================

def on_connect(client, userdata, flags, rc):

    if rc == 0:
        print("Connected to MQTT Broker")

        client.subscribe(INPUT_TOPIC)
        client.subscribe(OUTPUT_TOPIC)

    else:
        print("Connection failed:", rc)

# =========================

def on_message(client, userdata, msg):

    global latest_sensor

    try:

        topic = msg.topic
        payload = json.loads(msg.payload.decode())

        # =====================
        # SENSOR INPUT
        # =====================

        if topic == INPUT_TOPIC:

            latest_sensor["light"] = payload.get("light", 0)
            latest_sensor["noise"] = payload.get("noise", 0)
            latest_sensor["motion"] = payload.get("motion", 0)

            print("Sensor Updated:", latest_sensor)

        # =====================
        # NN OUTPUT
        # =====================

        elif topic == OUTPUT_TOPIC:

            state = payload.get("state", "UNKNOWN")

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            row = [
                timestamp,
                latest_sensor["light"],
                latest_sensor["noise"],
                latest_sensor["motion"],
                state
            ]

            with open(CSV_FILE, mode='a', newline='') as file:

                writer = csv.writer(file)
                writer.writerow(row)

            print("Saved:", row)

    except Exception as e:
        print("Error:", e)

# =========================
# MAIN
# =========================

client = mqtt.Client()

client.username_pw_set(USERNAME, PASSWORD)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)

client.loop_forever()
