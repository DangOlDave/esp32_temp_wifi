//runs on ESP32S NodeMCU- highly vibecoded
//reads a DHT22, prints data out serial port, sends data to a flask server, the one in this repository

#include <WiFi.h>
#include <HTTPClient.h>
#include "DHT.h"

// ===== USER CONFIG =====
#define WIFI_SSID     "Kinetic_809253"
#define WIFI_PASSWORD "z28sr4b4cq"

// Python server IP (same LAN as ESP32)
#define SERVER_URL "http://192.168.254.113:5000/data"

// DHT setup
#define DHTPIN 4        // GPIO pin
#define DHTTYPE DHT22
DHT dht(DHTPIN, DHTTYPE);

// Timing
unsigned long lastSend = 0;
const unsigned long interval = 2000; // ms

void setup() {
  Serial.begin(115200);
  delay(1000);

  dht.begin();

  Serial.println("Connecting to WiFi...");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected");
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  if (millis() - lastSend >= interval) {
    lastSend = millis();

    float humidity = dht.readHumidity();
    float temperature = dht.readTemperature(); // Celsius

    if (isnan(humidity) || isnan(temperature)) {
      Serial.println("Failed to read DHT22");
      return;
    }

    // Print to Serial
    Serial.print("Temp: ");
    Serial.print(temperature);
    Serial.print(" °C | Humidity: ");
    Serial.print(humidity);
    Serial.println(" %");

    // Send JSON to Python server
    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      http.begin(SERVER_URL);
      http.addHeader("Content-Type", "application/json");

      String json =
        "{"
        "\"temperature\":" + String(temperature, 2) + ","
        "\"humidity\":" + String(humidity, 2) +
        "}";

      int httpResponseCode = http.POST(json);
      Serial.print("HTTP response: ");
      Serial.println(httpResponseCode);

      http.end();
    }
  }
}
