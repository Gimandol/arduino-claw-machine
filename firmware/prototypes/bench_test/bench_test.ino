/*
 * ============================================================================
 * Claw Machine - All-in-One Bench Test Sketch (Single Arduino Uno R3)
 * 크레인게임 벤치 단품 검증용 통합 테스트 스케치 (설계상담용)
 *
 * Pin Map Reference: docs/electronics/arduino-pin-map.md
 * Serial Monitor:    9600 baud (Line ending: Newline or No line ending)
 *
 * SAFETY:
 *   - NEVER power motors or solenoid from Arduino 5V.
 *   - Always connect Common GND between Arduino and external motor PSU (L298N).
 *   - Install reverse-parallel flyback diode (e.g., 1N4007) across CBS12400320
 *     before applying DC 12V to solenoid!
 *   - Motor bursts auto-stop after 1000 ms (X/Y) or 700 ms (Z).
 *   - Send '0' at any time for immediate ALL STOP.
 * ============================================================================
 */

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// =====================================
// Pin Map (Single Arduino Uno R3)
// =====================================
const int JOY_X = A0;
const int JOY_Y = A1;

const int START_BTN = 2;
const int GRAB_BTN  = 3;

const int SENSOR_1 = 4; // 10 pts
const int SENSOR_2 = 5; // 20 pts
const int SENSOR_3 = 6; // 30 pts

const int X_FORWARD  = 7;  // L298N #1 IN1
const int X_BACKWARD = 8;  // L298N #1 IN2

const int Y_FORWARD  = 9;  // L298N #1 IN3
const int Y_BACKWARD = 10; // L298N #1 IN4

const int Z_DOWN = 11;     // L298N #2 IN1+IN3 (parallel)
const int Z_UP   = 12;     // L298N #2 IN2+IN4 (parallel)

const int RELAY_PIN  = 13; // Solenoid Relay IN
const int BUZZER_PIN = A2; // Passive Buzzer

// =====================================
// Test Parameters
// =====================================
const unsigned long MOTOR_BURST_XY_MS = 1000UL;
const unsigned long MOTOR_BURST_Z_MS  = 700UL;
const unsigned long MONITOR_PERIOD_MS = 250UL;

// =====================================
// Runtime State
// =====================================
bool liveMonitor = false;
unsigned long lastMonitorMs = 0;
int joyXMin = 1023, joyXMax = 0;
int joyYMin = 1023, joyYMax = 0;

bool relayActiveLow = false; // Toggle with 't' after TST-SOL-01

// =====================================
// Safety Helpers
// =====================================
void stopMotors() {
  digitalWrite(X_FORWARD, LOW);
  digitalWrite(X_BACKWARD, LOW);
  digitalWrite(Y_FORWARD, LOW);
  digitalWrite(Y_BACKWARD, LOW);
  digitalWrite(Z_DOWN, LOW);
  digitalWrite(Z_UP, LOW);
}

void setRelayLogical(bool on) {
  if (relayActiveLow) {
    digitalWrite(RELAY_PIN, on ? LOW : HIGH);
  } else {
    digitalWrite(RELAY_PIN, on ? HIGH : LOW);
  }
}

void emergencyStopAll() {
  stopMotors();
  setRelayLogical(false);
  noTone(BUZZER_PIN);
  liveMonitor = false;
  Serial.println(F("\n[STOP] All motors OFF, relay OFF, buzzer OFF."));
}

// Wait while checking Serial for '0' (immediate abort)
bool safeDelayCheckAbort(unsigned long durationMs) {
  unsigned long start = millis();
  while (millis() - start < durationMs) {
    if (Serial.available() > 0) {
      char c = Serial.peek();
      if (c == '0') {
        Serial.read();
        emergencyStopAll();
        return true; // Aborted
      }
    }
    delay(5);
  }
  return false; // Completed normally
}

// =====================================
// Menu
// =====================================
void printMenu() {
  Serial.println(F("\n============================================"));
  Serial.println(F("  CLAW MACHINE BENCH TEST MENU (9600 baud)"));
  Serial.println(F("============================================"));
  Serial.println(F("  [0] ALL STOP (Emergency Stop)"));
  Serial.println(F("  [1] I2C Scanner + 1602 LCD Test (TST-LCD-01)"));
  Serial.println(F("  [2] Toggle Live Input/Sensor Monitor (BTN/JOY/TCRT5000)"));
  Serial.println(F("  [3] Passive Buzzer Test (TST-BUZ-01)"));
  Serial.println(F("  --- Relay & Solenoid (D13) ---"));
  Serial.println(F("  [h] Relay D13 = HIGH (Raw pin test)"));
  Serial.println(F("  [l] Relay D13 = LOW  (Raw pin test)"));
  Serial.println(F("  [t] Toggle RELAY_ACTIVE_LOW (now: see status)"));
  Serial.println(F("  [p] Solenoid 5x Pulse Test (500ms ON / 1000ms OFF)"));
  Serial.println(F("  --- Motor Safe Bursts (Auto-Stop) ---"));
  Serial.println(F("  [x]/[X] X-axis FWD / BWD (D7/D8, 1.0s)"));
  Serial.println(F("  [y]/[Y] Y-axis FWD / BWD (D9/D10, 1.0s)"));
  Serial.println(F("  [z]/[Z] Z-axis DOWN / UP (D11/D12, 0.7s)"));
  Serial.println(F("  [m] Show this menu again"));
  Serial.print(F("  Current RELAY_ACTIVE_LOW = "));
  Serial.println(relayActiveLow ? F("true (Active LOW)") : F("false (Active HIGH)"));
  Serial.println(F("============================================"));
}

// =====================================
// 1. I2C Scanner + LCD Test (TST-LCD-01)
// =====================================
void runI2CAndLcdTest() {
  Serial.println(F("\n[TST-LCD-01] Scanning I2C bus (A4=SDA, A5=SCL)..."));
  byte foundCount = 0;
  byte lcdAddr = 0;

  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    byte err = Wire.endTransmission();
    if (err == 0) {
      Serial.print(F("  -> Found I2C device at 0x"));
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      foundCount++;
      if (addr == 0x27 || addr == 0x3F || lcdAddr == 0) {
        lcdAddr = addr;
      }
    }
  }

  if (foundCount == 0) {
    Serial.println(F("  [FAIL] No I2C devices found! Check VCC/GND/SDA(A4)/SCL(A5) & soldering."));
    return;
  }

  Serial.print(F("  Testing 1602 LCD at 0x"));
  if (lcdAddr < 16) Serial.print('0');
  Serial.println(lcdAddr, HEX);

  LiquidCrystal_I2C lcd(lcdAddr, 16, 2);
  lcd.init();
  lcd.backlight();
  lcd.clear();

  char line1[17];
  snprintf(line1, sizeof(line1), "I2C OK: 0x%02X    ", lcdAddr);
  lcd.setCursor(0, 0);
  lcd.print(line1);
  lcd.setCursor(0, 1);
  lcd.print("BENCH TEST READY");

  Serial.println(F("  [OK] Sent text to LCD. If blank, adjust blue contrast pot on HW-61."));
}

// =====================================
// 2. Live Input & Sensor Monitor
// =====================================
void resetJoyMinMax() {
  joyXMin = 1023; joyXMax = 0;
  joyYMin = 1023; joyYMax = 0;
}

void printLiveInputs() {
  int jx = analogRead(JOY_X);
  int jy = analogRead(JOY_Y);
  if (jx < joyXMin) joyXMin = jx;
  if (jx > joyXMax) joyXMax = jx;
  if (jy < joyYMin) joyYMin = jy;
  if (jy > joyYMax) joyYMax = jy;

  int bStart = digitalRead(START_BTN); // INPUT_PULLUP: 0 = pressed
  int bGrab  = digitalRead(GRAB_BTN);  // INPUT_PULLUP: 0 = pressed
  int s1     = digitalRead(SENSOR_1);
  int s2     = digitalRead(SENSOR_2);
  int s3     = digitalRead(SENSOR_3);

  Serial.print(F("JOY X=")); Serial.print(jx);
  Serial.print(F(" [")); Serial.print(joyXMin); Serial.print('-'); Serial.print(joyXMax);
  Serial.print(F("] Y=")); Serial.print(jy);
  Serial.print(F(" [")); Serial.print(joyYMin); Serial.print('-'); Serial.print(joyYMax);
  Serial.print(F("] | BTN ST=")); Serial.print(bStart == LOW ? F("PRESS") : F("open "));
  Serial.print(F(" GR=")); Serial.print(bGrab == LOW ? F("PRESS") : F("open "));
  Serial.print(F(" | SEN D4=")); Serial.print(s1);
  Serial.print(F(" D5=")); Serial.print(s2);
  Serial.print(F(" D6=")); Serial.println(s3);
}

// =====================================
// 3. Buzzer Test (TST-BUZ-01)
// =====================================
bool playTestMelody(const __FlashStringHelper *label, const int melody[], const int durations[], int length) {
  Serial.print(F("  Playing "));
  Serial.println(label);
  for (int i = 0; i < length; i++) {
    if (melody[i] > 0) {
      tone(BUZZER_PIN, melody[i], durations[i]);
    }
    unsigned long stepMs = ((unsigned long)durations[i] * 11UL) / 10UL;
    if (safeDelayCheckAbort(stepMs)) return true;
  }
  noTone(BUZZER_PIN);
  return false;
}

void runBuzzerTest() {
  Serial.println(F("\n[TST-BUZ-01] Playing Mario-style melodies on A2 (Start / Low / Mid / High / Game Over)..."));

  const int startMelody[]    = { 659, 659, 0,   659, 0,   523, 659, 784 };
  const int startDurations[] = { 135, 135, 135, 135, 135, 135, 270, 420 };
  if (playTestMelody(F("START Intro"), startMelody, startDurations, 8)) return;
  if (safeDelayCheckAbort(400)) return;

  const int coinMelody[]    = { 988, 1319 };
  const int coinDurations[] = { 100, 400  };
  if (playTestMelody(F("LOW (+10) Coin"), coinMelody, coinDurations, 2)) return;
  if (safeDelayCheckAbort(400)) return;

  const int midMelody[]    = { 523, 659, 784, 1047 };
  const int midDurations[] = { 90,  90,  90,  350  };
  if (playTestMelody(F("MID (+20) Fanfare"), midMelody, midDurations, 4)) return;
  if (safeDelayCheckAbort(400)) return;

  const int highMelody[]    = { 1319, 1568, 2637, 2093, 2349, 3136 };
  const int highDurations[] = { 125,  125,  125,  125,  125,  125  };
  if (playTestMelody(F("HIGH (+30) 1UP"), highMelody, highDurations, 6)) return;
  if (safeDelayCheckAbort(400)) return;

  const int gameOverMelody[]    = {
    523, 0,  392, 0,  330,
    440, 494, 440,
    415, 466, 415,
    392, 370, 392
  };
  const int gameOverDurations[] = {
    260, 120, 260, 120, 380,
    210, 210, 210,
    210, 210, 210,
    170, 170, 650
  };
  if (playTestMelody(F("GAME OVER"), gameOverMelody, gameOverDurations, 14)) return;

  noTone(BUZZER_PIN);
  Serial.println(F("  [OK] Buzzer test done."));
}

// =====================================
// 4. Relay / Solenoid 5x Pulse Test
// =====================================
void runSolenoidPulseTest() {
  Serial.println(F("\n[TST-SOL-02] 5x Pulse Test (500ms ON / 1000ms OFF). Send '0' to abort."));
  Serial.print(F("  Using RELAY_ACTIVE_LOW = "));
  Serial.println(relayActiveLow ? F("true") : F("false"));

  for (int i = 1; i <= 5; i++) {
    Serial.print(F("  Cycle ")); Serial.print(i); Serial.println(F("/5 -> ON"));
    setRelayLogical(true);
    if (safeDelayCheckAbort(500)) return;

    Serial.print(F("  Cycle ")); Serial.print(i); Serial.println(F("/5 -> OFF"));
    setRelayLogical(false);
    if (safeDelayCheckAbort(1000)) return;
  }
  Serial.println(F("  [OK] 5x pulse test complete. Check Arduino stability & coil temp."));
}

// =====================================
// 5. Motor Single-Axis Safe Burst
// =====================================
void runMotorBurst(const __FlashStringHelper *label, int pinHigh, int pinLow, unsigned long ms) {
  stopMotors();
  delay(80); // Direction-reversal dead-time

  Serial.print(F("\n[MOTOR] "));
  Serial.print(label);
  Serial.print(F(" for "));
  Serial.print(ms);
  Serial.println(F(" ms... (Send '0' to abort)"));

  digitalWrite(pinLow, LOW);
  digitalWrite(pinHigh, HIGH);

  bool aborted = safeDelayCheckAbort(ms);
  stopMotors();

  if (!aborted) {
    Serial.println(F("  [OK] Auto-stopped."));
  }
}

// =====================================
// Setup & Loop
// =====================================
void setup() {
  // Set motor pins LOW immediately on boot
  pinMode(X_FORWARD, OUTPUT);  digitalWrite(X_FORWARD, LOW);
  pinMode(X_BACKWARD, OUTPUT); digitalWrite(X_BACKWARD, LOW);
  pinMode(Y_FORWARD, OUTPUT);  digitalWrite(Y_FORWARD, LOW);
  pinMode(Y_BACKWARD, OUTPUT); digitalWrite(Y_BACKWARD, LOW);
  pinMode(Z_DOWN, OUTPUT);     digitalWrite(Z_DOWN, LOW);
  pinMode(Z_UP, OUTPUT);       digitalWrite(Z_UP, LOW);

  pinMode(RELAY_PIN, OUTPUT);  digitalWrite(RELAY_PIN, LOW);
  pinMode(BUZZER_PIN, OUTPUT); noTone(BUZZER_PIN);

  pinMode(START_BTN, INPUT_PULLUP);
  pinMode(GRAB_BTN, INPUT_PULLUP);

  pinMode(SENSOR_1, INPUT);
  pinMode(SENSOR_2, INPUT);
  pinMode(SENSOR_3, INPUT);

  Serial.begin(9600);
  Wire.begin();

  delay(200);
  printMenu();
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == '\r' || cmd == '\n' || cmd == ' ') {
      return;
    }

    switch (cmd) {
      case '0':
      case 's':
        emergencyStopAll();
        break;

      case '1':
        liveMonitor = false;
        runI2CAndLcdTest();
        break;

      case '2':
        liveMonitor = !liveMonitor;
        if (liveMonitor) {
          resetJoyMinMax();
          Serial.println(F("\n[MONITOR ON] Send '2' or '0' to stop."));
        } else {
          Serial.println(F("\n[MONITOR OFF]"));
        }
        break;

      case '3':
        liveMonitor = false;
        runBuzzerTest();
        break;

      case 'h':
        liveMonitor = false;
        digitalWrite(RELAY_PIN, HIGH);
        Serial.println(F("\n[RELAY] Raw pin D13 = HIGH"));
        break;

      case 'l':
        liveMonitor = false;
        digitalWrite(RELAY_PIN, LOW);
        Serial.println(F("\n[RELAY] Raw pin D13 = LOW"));
        break;

      case 't':
        relayActiveLow = !relayActiveLow;
        setRelayLogical(false);
        Serial.print(F("\n[RELAY] RELAY_ACTIVE_LOW toggled to: "));
        Serial.println(relayActiveLow ? F("true (Active LOW)") : F("false (Active HIGH)"));
        break;

      case 'p':
        liveMonitor = false;
        runSolenoidPulseTest();
        break;

      case 'x':
        liveMonitor = false;
        runMotorBurst(F("X_FORWARD (D7)"), X_FORWARD, X_BACKWARD, MOTOR_BURST_XY_MS);
        break;

      case 'X':
        liveMonitor = false;
        runMotorBurst(F("X_BACKWARD (D8)"), X_BACKWARD, X_FORWARD, MOTOR_BURST_XY_MS);
        break;

      case 'y':
        liveMonitor = false;
        runMotorBurst(F("Y_FORWARD (D9)"), Y_FORWARD, Y_BACKWARD, MOTOR_BURST_XY_MS);
        break;

      case 'Y':
        liveMonitor = false;
        runMotorBurst(F("Y_BACKWARD (D10)"), Y_BACKWARD, Y_FORWARD, MOTOR_BURST_XY_MS);
        break;

      case 'z':
        liveMonitor = false;
        runMotorBurst(F("Z_DOWN (D11)"), Z_DOWN, Z_UP, MOTOR_BURST_Z_MS);
        break;

      case 'Z':
        liveMonitor = false;
        runMotorBurst(F("Z_UP (D12)"), Z_UP, Z_DOWN, MOTOR_BURST_Z_MS);
        break;

      case 'm':
      case '?':
        printMenu();
        break;

      default:
        Serial.print(F("Unknown command: "));
        Serial.println(cmd);
        break;
    }
  }

  if (liveMonitor && (millis() - lastMonitorMs >= MONITOR_PERIOD_MS)) {
    lastMonitorMs = millis();
    printLiveInputs();
  }
}
