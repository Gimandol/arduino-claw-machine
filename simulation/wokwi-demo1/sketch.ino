
#include <SoftwareSerial.h>

// RX = D3, TX = D2
SoftwareSerial link(3, 2);

const int JOY_X = A0;
const int JOY_Y = A1;

unsigned long previousMillis = 0;
const unsigned long sendInterval = 100;

void setup() {
  link.begin(9600);
}

void loop() {
  unsigned long currentMillis = millis();

  if (currentMillis - previousMillis >= sendInterval) {
    previousMillis = currentMillis;

    int x = analogRead(JOY_X);
    int y = analogRead(JOY_Y);

    // X,Y 값을 쉼표로 구분하여 전송
    link.print(x);
    link.print(",");
    link.println(y);
  }
}
