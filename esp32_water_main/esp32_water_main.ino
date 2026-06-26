/*
  ESP32 -> ThingSpeak two YF-S201 sensors (final corrected)
  - No duplicate ThingSpeak object
  - Uses NTPClient for ISO timestamp (UTC)
  - intervalMs = 15000 (ThingSpeak free)
  - THRESHOLD_LPM = 1.0
  - Prints CSV: timestamp,flow1_L_min,total1_L,flow2_L_min,total2_L,diff_flow_L_min,leak_status
*/

#include <WiFi.h>
#include <WiFiUdp.h>
#include "ThingSpeak.h"
#include <NTPClient.h>

///// === USER CONFIGURE ===
const char* ssid = "Test Wifi";
const char* password = "12345678";

unsigned long channelID = 3156271;           // <-- REPLACE with your ThingSpeak channel ID
const char* writeAPIKey = "O5YUHWA63FF9TIY7"; // <-- REPLACE with your Write API Key

const int sensor1Pin = 23;   // yellow wire sensor 1
const int sensor2Pin = 22;   // yellow wire sensor 2
const float calibrationFactor = 450.0; // pulses per liter - adjust after calibration

const unsigned long intervalMs = 20000UL; // 15 seconds - ThingSpeak free minimum
const float THRESHOLD_LPM = 1.0; // Leak threshold: <=1.0 L/min = normal

///// === END USER CONFIG ===

WiFiClient client;
WiFiUDP ntpUDP;
NTPClient timeClient(ntpUDP, "in.pool.ntp.org", 19800);  // UTC+5:30 = 19800 s offset (Kolkata)

volatile unsigned long pulseCount1 = 0;
volatile unsigned long pulseCount2 = 0;

float totalLiters1 = 0.0;
float totalLiters2 = 0.0;

unsigned long startMillis = 0;
unsigned long lastSend = 0;

void IRAM_ATTR ISR1() { pulseCount1++; }
void IRAM_ATTR ISR2() { pulseCount2++; }

void connectWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.print("Connecting to Wi-Fi");
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 30000UL) {
    Serial.print(".");
    delay(300);
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWi-Fi connected.");
    Serial.print("IP: "); Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWi-Fi connect timeout");
  }
}

// convert epoch to ISO timestamp YYYY-MM-DDTHH:MM:SS (UTC)
String epochToISO(unsigned long epochSec) {
  time_t raw = (time_t) epochSec;
  struct tm ts;
  gmtime_r(&raw, &ts); // UTC
  char buf[25];
  strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%S", &ts);
  return String(buf);
}

void sendToThingSpeak(const String &ts_iso, float flow1, float t1, float flow2, float t2, float diffFlow, const String &leakStatus) {
  // ThingSpeak global object is provided by the library; do not declare another.
  ThingSpeak.setField(1, ts_iso);   // field1 as string (ThingSpeak accepts string field)
  ThingSpeak.setField(2, flow1);
  ThingSpeak.setField(3, t1);
  ThingSpeak.setField(4, flow2);
  ThingSpeak.setField(5, t2);
  ThingSpeak.setField(6, diffFlow);
  ThingSpeak.setField(7, leakStatus);

  int response = ThingSpeak.writeFields(channelID, writeAPIKey);
  if (response == 200) {
    Serial.println("ThingSpeak: write successful");
  } else {
    Serial.print("ThingSpeak: write failed, HTTP code=");
    Serial.println(response);
    if (response == 401 || response == -401) {
      Serial.println("  -> Check Write API Key and ensure interval >= 15s.");
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(200);
  pinMode(sensor1Pin, INPUT_PULLUP);
  pinMode(sensor2Pin, INPUT_PULLUP);

  attachInterrupt(digitalPinToInterrupt(sensor1Pin), ISR1, RISING);
  attachInterrupt(digitalPinToInterrupt(sensor2Pin), ISR2, RISING);

  connectWiFi();
  ThingSpeak.begin(client);

  // Start NTP client and get initial time
  timeClient.begin();
  timeClient.update(); // first update

  startMillis = millis();
  lastSend = startMillis;

  // Print header to Serial (timestamp used instead of elapsed)
  Serial.println("timestamp,flow1_L_min,total1_L,flow2_L_min,total2_L,diff_flow_L_min,leak_status");
}

void loop() {
  unsigned long now = millis();
  if (now - lastSend >= intervalMs) {
    // capture pulses
    noInterrupts();
    unsigned long c1 = pulseCount1;
    unsigned long c2 = pulseCount2;
    pulseCount1 = 0;
    pulseCount2 = 0;
    interrupts();

    float flow1 = ((float)c1 / calibrationFactor) * 60.0; // L/min
    float flow2 = ((float)c2 / calibrationFactor) * 60.0; // L/min

    totalLiters1 += (float)c1 / calibrationFactor;
    totalLiters2 += (float)c2 / calibrationFactor;

    float diffFlow = fabs(flow1 - flow2);

    // Determine leak status according to your rule:
    String leakStatus = "Normal";
    if (flow1 - flow2 > THRESHOLD_LPM) {
      leakStatus = "Leak (sensor1>sensor2)";
    } else if (flow2 - flow1 > THRESHOLD_LPM) {
      leakStatus = "Balance (sensor2>sensor1)";
    } else {
      leakStatus = "Normal";
    }

    // Build ISO timestamp using NTP epoch
    timeClient.update();
    unsigned long epoch = timeClient.getEpochTime();
    String isoTimestamp = epochToISO(epoch); // "YYYY-MM-DDTHH:MM:SS" (UTC)

    // Print CSV-format local line (timestamp first)
    Serial.printf("%s,%.3f,%.3f,%.3f,%.3f,%.3f,%s\n",
                  isoTimestamp.c_str(), flow1, totalLiters1, flow2, totalLiters2, diffFlow, leakStatus.c_str());

    // Send to ThingSpeak
    sendToThingSpeak(isoTimestamp, flow1, totalLiters1, flow2, totalLiters2, diffFlow, leakStatus);

    lastSend = now;
  }

  // ensure Wi-Fi is up
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }

  delay(10);
}
