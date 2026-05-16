import json
#import requests
#import numpy as np
import paho.mqtt.client as mqtt
import joblib
import pandas as pd
import time

#Load My trained Custom NN model
model = joblib.load("model.pkl")
encoder = joblib.load("encoder.pkl")

print(" Custom NN model loaded")

# -----------------------------
# MQTT CONFIGURATION
# -----------------------------
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_SENSOR_TOPIC = "smartcampus/env/wartsila/sensor/data"
OUTPUT_TOPIC = "smartcampus/env/wartsila/actuator/tv"


# -----------------------------
# STATE LABELS 
# -----------------------------
STATES = ["SLEEP", "CALM", "INFO", "ALERT"]


# -----------------------------
# MQTT CALLBACK: CONNECT
# -----------------------------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(" Connected to MQTT broker")
        client.subscribe(MQTT_SENSOR_TOPIC)
        print(f" Subscribed to topic: {MQTT_SENSOR_TOPIC}")
    else:
        print(" MQTT connection failed with code:", rc)


# -----------------------------
# MQTT CALLBACK: MESSAGE RECEIVED
# -----------------------------
def on_message(client, userdata, msg):
    try:
        # -----------------------------
        #  PARSE SENSOR DATA
        # -----------------------------

        data = json.loads(msg.payload.decode())

        light = data.get("light", 0)
        noise = data.get("noise", 0)
        motion = data.get("motion", 0)

        print("\n Sensor Data:")
        print("Light:", light, "Noise:", noise, "Motion:", motion)

       #-----------------------------------
       # For training;  Save To Dataset
       #-----------------------------------

        #with open("dataset.csv", "a") as file:
          # file.write(str(light) + "," + str(noise) + "," + str(motion) + ",\n")

   # except Exception as e:
       # print("Error:", e)

        # -----------------------------
        # Normalize  NN INPUT (Match Training)
        # -----------------------------
        light_norm = light / 4095.0
        noise_norm = noise /100.0
        motion_norm = motion

        nn_input = pd.DataFrame([[light_norm, noise_norm, motion_norm]],columns=["light", "noise", "motion"])

        # PREDICT STATE
        prediction = model.predict(nn_input)
        state = encoder.inverse_transform(prediction)[0]

        print(" Predicted State:", state)

       # CREATE OUTPUT MESSAGE
        output = {
          "state": state,
          "light": light,
          "noise": noise,
          "motion": motion
        }
       # CSV data collection
        timestamp = int(time.time())

        with open("live_data.csv", "a") as f:
            f.write(f"{timestamp},{light},{noise},{motion},{state}\n")

        # -----------------------------
        # PUBLISH TO MQTT
        # -----------------------------
        client.publish(OUTPUT_TOPIC,json.dumps(output))

        print("Sent to actuator/tv")

    except Exception as e:
        print(" Error:", e)


# -----------------------------
# MQTT CLIENT SETUP
# -----------------------------
client = mqtt.Client()

client.on_connect = on_connect
client.on_message = on_message

print("Connecting to MQTT broker...")

client.connect(MQTT_BROKER, MQTT_PORT, 60)

print(" Systen Running...")

client.loop_forever()
