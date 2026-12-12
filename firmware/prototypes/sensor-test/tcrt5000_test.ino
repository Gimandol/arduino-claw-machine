/*
 * Standalone TCRT5000 x3 Polarity & Threshold Calibration Sketch
 * Target: Single Arduino Uno R3 (docs/electronics/arduino-pin-map.md)
 * Covers: TST-SEN-01, TST-SEN-02, TST-SEN-03, TST-SEN-04
 *
 * Wiring:
 *   - SENSOR_1 (10 pts, phi80 hole): OUT -> D4
 *   - SENSOR_2 (20 pts, phi70 hole): OUT -> D5
 *   - SENSOR_3 (30 pts, phi60 hole): OUT -> D6
 *   - VCC -> 5V, GND -> GND
 *
 * Usage:
 *   1. Upload and open Serial Monitor at 115200 baud.
 *   2. Observe idle logic level (HIGH vs LOW) with no ball present.
 *   3. Pass the target ball across each sensor (1-25 mm) and adjust the
 *      on-board blue potentiometer until transitions are clean and repeatable.
 *   4. Record detected polarity into SENSOR_ACTIVE_STATE in claw_machine.ino.
 */

const int SENSOR_PINS[3]   = {4, 5, 6};
const int SENSOR_POINTS[3] = {10, 20, 30};

int lastState[3] = {HIGH, HIGH, HIGH};
unsigned long lastHeartbeatMs = 0;

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; i++) {
    pinMode(SENSOR_PINS[i], INPUT);
    lastState[i] = digitalRead(SENSOR_PINS[i]);
  }

  Serial.println(F("=== Claw Machine TCRT5000 Sensor Bench Test ==="));
  Serial.println(F("Pins: S1=D4 (10pt), S2=D5 (20pt), S3=D6 (30pt)"));
  Serial.print(F("Initial raw states -> S1:"));
  Serial.print(lastState[0]);
  Serial.print(F(" S2:"));
  Serial.print(lastState[1]);
  Serial.print(F(" S3:"));
  Serial.println(lastState[2]);
}

void loop() {
  unsigned long now = millis();

  for (int i = 0; i < 3; i++) {
    int current = digitalRead(SENSOR_PINS[i]);
    if (current != lastState[i]) {
      Serial.print(F("["));
      Serial.print(now);
      Serial.print(F(" ms] SENSOR_"));
      Serial.print(i + 1);
      Serial.print(F(" (D"));
      Serial.print(SENSOR_PINS[i]);
      Serial.print(F(", "));
      Serial.print(SENSOR_POINTS[i]);
      Serial.print(F("pt): "));
      Serial.print(lastState[i] == LOW ? F("LOW") : F("HIGH"));
      Serial.print(F(" -> "));
      Serial.println(current == LOW ? F("LOW") : F("HIGH"));
      lastState[i] = current;
    }
  }

  // Periodic status snapshot every 2 seconds for idle polarity confirmation
  if (now - lastHeartbeatMs >= 2000UL) {
    lastHeartbeatMs = now;
    Serial.print(F("[RAW] S1(D4)="));
    Serial.print(lastState[0] == LOW ? F("LOW ") : F("HIGH"));
    Serial.print(F(" | S2(D5)="));
    Serial.print(lastState[1] == LOW ? F("LOW ") : F("HIGH"));
    Serial.print(F(" | S3(D6)="));
    Serial.println(lastState[2] == LOW ? F("LOW") : F("HIGH"));
  }
}
