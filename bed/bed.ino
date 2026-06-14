#include "secrets.h"
#include <WiFiClientSecure.h>
#include <MQTTClient.h>
#include <ArduinoJson.h>

#include "WiFi.h"
#define valve 4
#define switch_ 2 
// The MQTT topics that this device should publish/subscribe
#define AWS_IOT_SUBSCRIBE_TOPIC "solinoid"

WiFiClientSecure net = WiFiClientSecure();
MQTTClient client = MQTTClient(256);

void connectAWS()
{
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  Serial.println("Connecting to Wi-Fi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n\n=====================");
  Serial.println("Connected to Wi-Fi");
  Serial.println("=====================");
   Serial.println("IP Address:");
  Serial.print(WiFi.localIP());
  // Configure WiFiClientSecure to use the AWS IoT device credentials
  net.setCACert(AWS_CERT_CA);
  net.setCertificate(AWS_CERT_CRT);
  net.setPrivateKey(AWS_CERT_PRIVATE);

  // Connect to the MQTT broker on the AWS endpoint we defined earlier
  client.begin(AWS_IOT_ENDPOINT, 8883, net);

  // Create a message handler
 client.onMessage(messageHandler);
Serial.println("\n\n=====================");
  Serial.print("Connecting to AWS IOT");
  Serial.println("=====================");


  
  while (!client.connect(THINGNAME)) {
    Serial.print(".");
    delay(100);
  }

  if (!client.connected()) {
    Serial.println("AWS IoT Timeout!");
    return;
  }
Serial.println("\n\n=====================");
  Serial.println("AWS IoT Connected!");\
  Serial.println("=====================");
  // Subscribe to a topic
  client.subscribe(AWS_IOT_SUBSCRIBE_TOPIC);
Serial.println("\n\n=====================");
  Serial.println("subscribed to : ");
  Serial.println(AWS_IOT_SUBSCRIBE_TOPIC);
  Serial.println("=====================");
}
void solinoid_on(){
  digitalWrite(valve,LOW);
  Serial.println("solinoid is on");
}
void solinoid_off(){
  digitalWrite(valve,HIGH);
   Serial.println("solinoid is off");
}
void compressor_on(){
  digitalWrite(switch_,LOW);
  Serial.println("blower on");
}
void compressor_off(){
  digitalWrite(switch_,HIGH);
  Serial.println("blower off");
}
void messageHandler(String &topic, String &payload) {
 
String message = payload;
Serial.println(message);
  if (message == "1"){
    compressor_on();
    delay(3000);
   solinoid_on();
    }
    else if(message == "0"){
   solinoid_off();
 delay(5000);
 compressor_off();
}
}

void setup() {
pinMode(valve,OUTPUT);
pinMode(switch_,OUTPUT);
digitalWrite(valve,HIGH);
digitalWrite(switch_,HIGH);
  Serial.begin(115200);
  connectAWS();
}

void loop() {
  
  client.loop();
}
