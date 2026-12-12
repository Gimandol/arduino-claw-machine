/*
 * Standalone Single-Arduino Actuator Bench Test (Motors + Solenoid Relay + Buzzer)
 * Target: Single Arduino Uno R3 (docs/electronics/arduino-pin-map.md)
 * Covers: TST-MOT-01, TST-MOT-02, TST-MOT-03, TST-SOL-01, TST-SOL-02
 *
 * SAFETY BEFORE POWERING ON:
 *   1. Keep external motor PSU and 12 V solenoid PSU OFF until Arduino boots safely.
 *   2. Confirm common GND between Arduino and L298N logic ground.
 *   3. Confirm reverse-parallel flyback diode (e.g., 1N4007) across CBS12400320 coil.
 *   4. All motor jogs are SHORT TIMED PULSES (default 500 ms) and auto-stop.
 *   5. Press '0' or SPACE at any time for immediate ALL-STOP.
 *
 * Serial Monitor (115200 baud) Commands:
 *   1 : X-axis FORWARD  (D7=HIGH, D8=LOW)  for MOTOR_PULSE_MS
 *   2 : X-axis BACKWARD (D7=LOW,  D8=HIGH) for MOTOR_PULSE_MS
 *   3 : Y-axis FORWARD  (D9=HIGH, D10=LOW) for MOTOR_PULSE_MS
 *   4 : Y-axis BACKWARD (D9=LOW,  D10=HIGH) for MOTOR_PULSE_MS
 *   5 : Z-axis DOWN     (D11=HIGH, D12=LOW) for MOTOR_PULSE_MS
 *   6 : Z-axis UP       (D11=LOW,  D12=HIGH) for MOTOR_PULSE_MS
 *   s : Solenoid relay ON pulse (D13) for SOLENOID_PULSE_MS
 *   b : Passive buzzer test beep (A2)
 *   0 / SPACE : Emergency ALL-STOP (motors OFF + solenoid OFF)
 *   ? : Print command menu
 */

const int X_FORWARD  = 7;
const int X_BACKWARD = 8;
const int Y_FORWARD  = 9;
const int Y_BACKWARD = 10;
const int Z_DOWN     = 11;
const int Z_UP       = 12;

const int RELAY_PIN  = 13;
const int BUZZER_PIN = A2;

// Match claw_machine.ino default; change to true if relay board is Active-LOW
const bool RELAY_ACTIVE_LOW = false;

// Conservative bench-test pulse durations (ms)
const unsigned long MOTOR_PULSE_MS         = 500UL;
const unsigned long SOLENOID_PULSE_MS      = 1000UL;
const unsigned long MOTOR_REVERSE_DEADTIME = 80UL;

bool pulseActive = false;
unsigned long pulseEndMs = 0;

void setSolenoid(bool on) {
  if (RELAY_ACTIVE_LOW) {
    digitalWrite(RELAY_PIN, on ? LOW : HIGH);
  } else {
    digitalWrite(RELAY_PIN, on ? HIGH : LOW);
  }
}

void stopAllMotors() {
  digitalWrite(X_FORWARD,  LOW);
  digitalWrite(X_BACKWARD, LOW);
  digitalWrite(Y_FORWARD,  LOW);
  digitalWrite(Y_BACKWARD, LOW);
  digitalWrite(Z_DOWN,     LOW);
  digitalWrite(Z_UP,       LOW);
}

void emergencyStopAll(const __FlashStringHelper* reason) {
  stopAllMotors();
  setSolenoid(false);
  noTone(BUZZER_PIN);
  pulseActive = false;
  Serial.print(F("[STOP] All outputs OFF ("));
  Serial.print(reason);
  Serial.println(F(")"));
}

void runMotorPulse(int pinHigh, int pinLow, const __FlashStringHelper* label) {
  // Enforce dead-time before energizing any motor direction (DR-012)
  stopAllMotors();
  delay(MOTOR_REVERSE_DEADTIME);

  digitalWrite(pinLow, LOW);
  digitalWrite(pinHigh, HIGH);
  pulseActive = true;
  pulseEndMs = millis() + MOTOR_PULSE_MS;

  Serial.print(F("[MOTOR] "));
  Serial.print(label);
  Serial.print(F(" ON for "));
  Serial.print(MOTOR_PULSE_MS);
  Serial.println(F(" ms"));
}

void runSolenoidPulse() {
  stopAllMotors();
  setSolenoid(true);
  pulseActive = true;
  pulseEndMs = millis() + SOLENOID_PULSE_MS;

  Serial.print(F("[SOLENOID] Relay ON (D13, activeLow="));
  Serial.print(RELAY_ACTIVE_LOW ? F("true") : F("false"));
  Serial.print(F(") for "));
  Serial.print(SOLENOID_PULSE_MS);
  Serial.println(F(" ms"));
}

void printMenu() {
  Serial.println(F("\n=== Claw Machine Single-Arduino Actuator Bench Test ==="));
  Serial.println(F("1: X_FWD(D7)  2: X_BWD(D8)  | 3: Y_FWD(D9)  4: Y_BWD(D10)"));
  Serial.println(F("5: Z_DOWN(D11) 6: Z_UP(D12) | s: SOLENOID(D13)  b: BUZZER(A2)"));
  Serial.println(F("0 or SPACE: Emergency ALL-STOP | ?: Show menu\n"));
}

void setup() {
  Serial.begin(115200);

  pinMode(X_FORWARD,  OUTPUT);
  pinMode(X_BACKWARD, OUTPUT);
  pinMode(Y_FORWARD,  OUTPUT);
  pinMode(Y_BACKWARD, OUTPUT);
  pinMode(Z_DOWN,     OUTPUT);
  pinMode(Z_UP,       OUTPUT);
  pinMode(RELAY_PIN,  OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  emergencyStopAll(F("boot"));
  printMenu();
}

void loop() {
  if (pulseActive && (long)(millis() - pulseEndMs) >= 0) {
    emergencyStopAll(F("pulse complete"));
  }

  if (Serial.available() > 0) {
    char cmd = (char)Serial.read();
    switch (cmd) {
      case '0':
      case ' ':
        emergencyStopAll(F("user command"));
        break;
      case '1':
        runMotorPulse(X_FORWARD, X_BACKWARD, F("X_FORWARD (D7)"));
        break;
      case '2':
        runMotorPulse(X_BACKWARD, X_FORWARD, F("X_BACKWARD (D8)"));
        break;
      case '3':
        runMotorPulse(Y_FORWARD, Y_BACKWARD, F("Y_FORWARD (D9)"));
        break;
      case '4':
        runMotorPulse(Y_BACKWARD, Y_FORWARD, F("Y_BACKWARD (D10)"));
        break;
      case '5':
        runMotorPulse(Z_DOWN, Z_UP, F("Z_DOWN (D11)"));
        break;
      case '6':
        runMotorPulse(Z_UP, Z_DOWN, F("Z_UP (D12)"));
        break;
      case 's':
      case 'S':
        runSolenoidPulse();
        break;
      case 'b':
      case 'B':
        Serial.println(F("[BUZZER] 1000 Hz / 200 ms on A2"));
        tone(BUZZER_PIN, 1000, 200);
        break;
      case '?':
        printMenu();
        break;
      default:
        break;
    }
  }
}
