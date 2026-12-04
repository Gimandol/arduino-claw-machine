
#include <SoftwareSerial.h>

// UART: RX = D3, TX = D2
SoftwareSerial link(3, 2);

// Joystick
const int JOY_X = A0;
const int JOY_Y = A1;

// Buttons
const int START_BTN = 4;
const int GRAB_BTN  = 5;

// Scoring sensors
const int SCORE_1 = 6;
const int SCORE_2 = 7;
const int SCORE_3 = 8;

// X-axis limit switches
const int X_LEFT  = 9;
const int X_RIGHT = 10;

// Y-axis limit switches
const int Y_FRONT = 11;
const int Y_BACK  = 12;

unsigned long previousMillis = 0;
const unsigned long interval = 100;

void setup() {
  Serial.begin(115200);
  link.begin(9600);

  pinMode(START_BTN, INPUT_PULLUP);
  pinMode(GRAB_BTN, INPUT_PULLUP);

  pinMode(SCORE_1, INPUT);
  pinMode(SCORE_2, INPUT);
  pinMode(SCORE_3, INPUT);

  pinMode(X_LEFT, INPUT_PULLUP);
  pinMode(X_RIGHT, INPUT_PULLUP);
  pinMode(Y_FRONT, INPUT_PULLUP);
  pinMode(Y_BACK, INPUT_PULLUP);

  Serial.println("INPUT BOARD UART TEST");
}

void loop() {
  if (millis() - previousMillis >= interval) {
    previousMillis = millis();

    int x = analogRead(JOY_X);
    int y = analogRead(JOY_Y);

    int start = digitalRead(START_BTN);
    int grab = digitalRead(GRAB_BTN);

    int s1 = digitalRead(SCORE_1);
    int s2 = digitalRead(SCORE_2);
    int s3 = digitalRead(SCORE_3);

    int xl = digitalRead(X_LEFT);
    int xr = digitalRead(X_RIGHT);
    int yf = digitalRead(Y_FRONT);
    int yb = digitalRead(Y_BACK);

    // Send all input data
    link.print(x);
    link.print(",");
    link.print(y);
    link.print(",");
    link.print(start);
    link.print(",");
    link.print(grab);
    link.print(",");
    link.print(s1);
    link.print(",");
    link.print(s2);
    link.print(",");
    link.print(s3);
    link.print(",");
    link.print(xl);
    link.print(",");
    link.print(xr);
    link.print(",");
    link.print(yf);
    link.print(",");
    link.println(yb);

    // Local monitoring
    Serial.print("TX: ");
    Serial.print(x);
    Serial.print(",");
    Serial.print(y);
    Serial.print(",");
    Serial.print(start);
    Serial.print(",");
    Serial.print(grab);

    Serial.print(" | LIMIT: ");
    Serial.print(xl);
    Serial.print(",");
    Serial.print(xr);
    Serial.print(",");
    Serial.print(yf);
    Serial.print(",");
    Serial.println(yb);
  }
}
