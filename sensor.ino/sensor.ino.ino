#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// WiFi
const char* ssid = "ICTlab1";
const char* password = "WIFI PASSWORD"; //Get from teacher

// MQTT
const char* mqtt_server = "YOUR SERVER NAME"; //Server IP
const char* mqtt_user = "mqttuser";
const char* mqtt_password = "YOUR PASSWORD"; //get from teacher 


WiFiClient espClient;
PubSubClient client(espClient);

// Pins
int lightPin = 35;
int noisePin = 34;
int motionPin = 32;
int ledPin = 2;

void setup() {
  Serial.begin(115200);
  
  pinMode(motionPin, INPUT);
  pinMode(ledPin, OUTPUT);

  Serial.println("Connecting to WiFi...");
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(500);
  }

  Serial.println("\nWiFi Connected!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
  Serial.print("ESP32 IP Address: ");
  Serial.println(WiFi.localIP());

  client.setServer(mqtt_server, 1883);
}

void reconnect() {
  while (!client.connected()) {
    Serial.println("Connecting to MQTT...");

    if (client.connect("ESP32Client", mqtt_user, mqtt_password)) {
      Serial.println("MQTT Connected!");
    } else {
      Serial.print("Failed, rc=");
      Serial.print(client.state());
      Serial.println(" retrying...");
      delay(2000);
    }
  }
}

// 🔊 Noise Processing (Peak-to-Peak)
int readNoiseLevel() {
  unsigned int sampleWindow = 50;
  unsigned int signalMax = 0;
  unsigned int signalMin = 4095;
  unsigned long startMillis = millis();

  while (millis() - startMillis < sampleWindow) {
    int sample = analogRead(noisePin);

    if (sample < 4096) {
      if (sample > signalMax) signalMax = sample;
      else if (sample < signalMin) signalMin = sample;
    }
  }

  int peakToPeak = signalMax - signalMin;
  return peakToPeak;
}

void loop() {
  if (!client.connected()) reconnect();
  client.loop();

  int light = analogRead(lightPin);
  int motion = digitalRead(motionPin);

  // 🔊 Get processed noise
  int rawNoise = readNoiseLevel();

  // 🔄 Normalize to 0–100
  int noise = constrain(map(rawNoise, 50, 2000, 0, 100), 0, 100);

  unsigned long timestamp = millis();

  // 🧾 Create JSON payload
  StaticJsonDocument<200> doc;

  doc["light"] = light;
  doc["noise"] = noise;
  doc["motion"] = motion;
  doc["timestamp"] = timestamp;

  String payload;
  serializeJson(doc, payload);
  // 📡 Publish ONE clean message
  if (client.publish("smartcampus/env/wartsila/sensor/data", payload.c_str())) {
    Serial.println("Message sent:");
  } else {
    Serial.println("Publish failed!");
  }
    // Debug
  Serial.println(payload);

  delay(500);
}