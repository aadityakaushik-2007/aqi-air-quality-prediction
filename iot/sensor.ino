#include <ESP8266WiFi.h>
#include <ThingSpeak.h>
#include <DHT.h>
#include <SoftwareSerial.h>

#define DHTPIN D8
#define DHTTYPE DHT11

#define BUZZER_PIN D6
#define LED_PIN D7

#define MQ_PIN A0

// PMS5003 UART
SoftwareSerial pmsSerial(D5, D6); // RX, TX

const char* ssid = "LC";
const char* password = "lc@tiet1";

unsigned long channelID = 3259669;
const char* writeAPIKey = "GFQCVT9V1O4PXN1U";

DHT dht(DHTPIN, DHTTYPE);
WiFiClient client;

float tempBuffer[5] = {0};
float humBuffer[5] = {0};

int bufferIndex = 0;

unsigned long lastUpload = 0;
const unsigned long uploadInterval = 15000;

float pm25 = 0;
float pm10 = 0;
int mqValue = 0;

void connectWiFi() {

  if (WiFi.status() == WL_CONNECTED) return;

  Serial.println("Connecting to WiFi...");

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected!");
}

void readDHT(float &temp, float &hum) {

  temp = dht.readTemperature();
  hum = dht.readHumidity();

  if (isnan(temp) || isnan(hum)) {
    Serial.println("DHT read failed!");
    return;
  }

  tempBuffer[bufferIndex] = temp;
  humBuffer[bufferIndex] = hum;

  bufferIndex = (bufferIndex + 1) % 5;
}

void readMQSensor() {

  mqValue = analogRead(MQ_PIN);

}

void readPMS5003() {

  if (pmsSerial.available()) {

    byte buffer[32];

    pmsSerial.readBytes(buffer, 32);

    pm25 = (buffer[12] << 8) | buffer[13];
    pm10 = (buffer[14] << 8) | buffer[15];

  }

}

float computeComfort(float temp, float hum) {

  float idealTemp = 24.0;
  float idealHum = 50.0;

  float tempPenalty = (temp - idealTemp) * (temp - idealTemp) * 1.2;
  float humPenalty = (hum - idealHum) * (hum - idealHum) * 0.04;

  float score = 100 - (tempPenalty + humPenalty);

  if (score < 0) score = 0;
  if (score > 100) score = 100;

  return score;
}

float predictComfort() {

  float avgTemp = 0;
  float avgHum = 0;

  for (int i = 0; i < 5; i++) {
    avgTemp += tempBuffer[i];
    avgHum += humBuffer[i];
  }

  avgTemp /= 5;
  avgHum /= 5;

  return computeComfort(avgTemp, avgHum);
}

int classifyEnvironment(float temp, float hum) {

  if (temp >= 20 && temp <= 26 && hum >= 35 && hum <= 65)
    return 0;

  if (temp > 32 && hum > 65)
    return 6;

  if (temp > 26 && hum < 35)
    return 4;

  if (temp < 20 && hum > 65)
    return 5;

  if (temp > 26)
    return 2;

  if (temp < 20)
    return 3;

  return 1;
}

void uploadData(float temp,
                float hum,
                float comfort,
                float predicted,
                int envCode) {

  ThingSpeak.setField(1, temp);
  ThingSpeak.setField(2, hum);
  ThingSpeak.setField(3, pm25);
  ThingSpeak.setField(4, pm10);
  ThingSpeak.setField(5, mqValue);
  ThingSpeak.setField(6, comfort);
  ThingSpeak.setField(7, predicted);
  ThingSpeak.setField(8, envCode);

  int status = ThingSpeak.writeFields(channelID, writeAPIKey);

  if (status == 200) {
    Serial.println("ThingSpeak upload successful");
  } else {
    Serial.print("ThingSpeak error: ");
    Serial.println(status);
  }
}

void checkAlerts(float comfort) {

  if (comfort < 40) {
    digitalWrite(BUZZER_PIN, HIGH);
    digitalWrite(LED_PIN, HIGH);
  } else {
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_PIN, LOW);
  }
}

void setup() {

  Serial.begin(115200);

  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);

  dht.begin();

  pmsSerial.begin(9600);

  connectWiFi();

  ThingSpeak.begin(client);

  Serial.println("Air Quality Monitoring Node Ready");

}

void loop() {

  if (millis() - lastUpload >= uploadInterval) {

    connectWiFi();

    float temp, hum;

    readDHT(temp, hum);

    readMQSensor();

    readPMS5003();

    float comfort = computeComfort(temp, hum);
    float predicted = predictComfort();

    int envCode = classifyEnvironment(temp, hum);

    Serial.print("Temp: ");
    Serial.print(temp);

    Serial.print(" Hum: ");
    Serial.print(hum);

    Serial.print(" PM2.5: ");
    Serial.print(pm25);

    Serial.print(" PM10: ");
    Serial.print(pm10);

    Serial.print(" MQ: ");
    Serial.println(mqValue);

    uploadData(temp, hum, comfort, predicted, envCode);

    checkAlerts(comfort);

    lastUpload = millis();
  }

  delay(10000);
}