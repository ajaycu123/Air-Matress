
#include "BluetoothSerial.h"

BluetoothSerial SerialBT;

#define MLF1 14
#define MLF2 12

#define MLR1 27
#define MLR2 26

#define MRF1 2
#define MRF2 4

#define MRR1 18 
#define MRR2 19

char incoming;

void Forward() {
  digitalWrite(MLF1, HIGH);
  digitalWrite(MLF2, LOW);
  digitalWrite(MLR1, HIGH);
  digitalWrite(MLR2, LOW);
  digitalWrite(MRF1, HIGH);
  digitalWrite(MRF2, LOW);
  digitalWrite(MRR1, HIGH);
  digitalWrite(MRR2, LOW);
  Serial.println("FWD");
}
void Backward() {
  digitalWrite(MLF1, LOW);
  digitalWrite(MLF2, HIGH);
  digitalWrite(MLR1, LOW);
  digitalWrite(MLR2, HIGH);
  digitalWrite(MRF1, LOW);
  digitalWrite(MRF2, HIGH);
  digitalWrite(MRR1, LOW);
  digitalWrite(MRR2, HIGH);
  Serial.println("BKD");
}
void Left() {
  digitalWrite(MLF1, HIGH);
  digitalWrite(MLF2, LOW);
  digitalWrite(MLR1, LOW);
  digitalWrite(MLR2, HIGH);
  digitalWrite(MRF1, HIGH);
  digitalWrite(MRF2, LOW);
  digitalWrite(MRR1, LOW);
  digitalWrite(MRR2, HIGH);

  //  digitalWrite(MR1, HIGH);
  //  digitalWrite(MR2, LOW);
  //  digitalWrite(ML1, LOW);
  //  digitalWrite(ML2, HIGH);
  Serial.println("lft");
}
void Right() {

  digitalWrite(MLF1, LOW);
  digitalWrite(MLF2, HIGH);
  digitalWrite(MLR1, HIGH);
  digitalWrite(MLR2, LOW);
  digitalWrite(MRF1, LOW);
  digitalWrite(MRF2, HIGH);
  digitalWrite(MRR1, HIGH);
  digitalWrite(MRR2, LOW);

  //  digitalWrite(MR1, LOW);
  //  digitalWrite(MR2, HIGH);
  //  digitalWrite(ML1, HIGH);
  //  digitalWrite(ML2, LOW);
  Serial.println("right");
}
void Stop() {
  digitalWrite(MLF1, LOW);
  digitalWrite(MLF2, LOW);
  digitalWrite(MLR1, LOW);
  digitalWrite(MLR2, LOW);
  digitalWrite(MRF1, LOW);
  digitalWrite(MRF2, LOW);
  digitalWrite(MRR1, LOW);
  digitalWrite(MRR2, LOW);

  //
  //  digitalWrite(MR1, LOW);
  //  digitalWrite(MR2, LOW);
  //  digitalWrite(ML1, LOW);
  //  digitalWrite(ML2, LOW);
  Serial.println("Stop");
}
//void Horn() {
//  digitalWrite (H, HIGH);
//  delay(1000);
//  digitalWrite (H, LOW);
//  Serial.println("horn");
//}
void setup() {

  Serial.begin(115200); //Start Serial monitor in 9600
  SerialBT.begin("Car123");

  Serial.println("Bluetooth Device is Ready to Pair");

  pinMode(MLF1,OUTPUT);
  pinMode(MLF2,OUTPUT);
  pinMode(MLR1,OUTPUT);
  pinMode(MLR2,OUTPUT);
  pinMode(MRF1,OUTPUT);
  pinMode(MRF2,OUTPUT);
  pinMode(MRR1,OUTPUT);
  pinMode(MRR2,OUTPUT);

  //  pinMode(MR1, OUTPUT);
  //  pinMode(MR2, OUTPUT);
  //  pinMode(ML1, OUTPUT);
  //  pinMode(ML2, OUTPUT);
  //pinMode(H, OUTPUT);
  Stop();
}

void loop() {
  if (SerialBT.available()) //Check if we receive anything from Bluetooth
  {
    incoming = SerialBT.read(); //Read what we recevive
    Serial.write(incoming);
    Serial.print("Received:"); Serial.println(incoming);
  }
  if (incoming == 'S')
  {
    Stop();

  }

  else if (incoming == 'F')
  {
    Forward();


  }

  else if (incoming == 'B')
  {
    Backward();


  }

  else if (incoming == 'R')
  {
    Right();

  }

  else  if (incoming == 'L')
  {
    Left();
  }
  else if (incoming == 'V')
  {
//    Horn();
  }

  delay(20);
}
