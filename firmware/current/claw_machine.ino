/*
 * ============================================================================
 * Doshisha University – Mechanical Systems Engineering
 * Arduino Claw Machine Controller (Final Single Arduino Uno R3 Architecture)
 *
 * Base Source: Official Wokwi Project 480946866927629313
 *   https://wokwi.com/projects/480946866927629313
 *   (Untouched Wokwi snapshot: simulation/wokwi-current/sketch.ino)
 *
 * Improvements applied over the Wokwi snapshot for physical hardware:
 *   1. updateSensors(): Allow scoring during RELEASE_DOWN and RELEASE_UP
 *      (only skip WAIT_START and GAME_OVER) so balls dropped during the
 *      Z-axis release sequence are not missed.
 *   2. scoreSensorsArmed: Wait until all 3 sensors read inactive after
 *      startGame() to prevent false scoring on startup.
 *   3. updateJoystick(): Use explicit if/else if/else per axis to prevent
 *      microsecond LOW glitches on L298N IN1-IN4 during held joystick inputs.
 *
 * 2026-12-05 Design Alignment:
 *   - [CONFIRMED] X/Y axes: Direct joystick drive (forward/reverse), stop on
 *     neutral. No separate mechanical stoppers, no virtual coordinates, no
 *     software position/distance tracking, no auto-centering/auto-homing.
 *   - [CONFIRMED] Z axis: Fixed-time open-loop control via top-level constants
 *     (Z_DOWN_TIME, Z_UP_TIME).
 *   - [TEMPORARY] Z_DOWN_TIME = 700 ms and Z_UP_TIME = 700 ms are uncalibrated
 *     placeholder values (NOT a finalized specification). Determine final
 *     values experimentally after receiving physical parts.
 *   - [PENDING] Actual DC motor specs & L298N suitability, experimental Z-axis
 *     down/up times, solenoid repeated-operation reliability & heating, and
 *     full physical hardware validation.
 *
 * 2026-12-09 L298N Protection & CAD Alignment:
 *   - [CONFIRMED] X/Y 1-axis priority (larger joystick deflection wins) +
 *     non-blocking 80 ms direction-reversal dead-time (MOTOR_REVERSE_DEADTIME)
 *     to suppress L298N #1 inrush current and heat under 540K300 load.
 *   - [CONFIRMED] L298N #2 Ch A + Ch B parallel wiring for Z-axis (4 A / 6 A).
 *
 * 2026-12-17 Mario-Style Buzzer Melodies (Non-Blocking):
 *   - Replaced single tones on GAME START, SENSOR_1/2/3, and GAME OVER with
 *     Super Mario-style melodies (Start Intro, Coin, Mid Fanfare, 1UP,
 *     Game Over) driven by a millis()-based non-blocking sequencer so Z-axis
 *     timing, joystick control, and sensors are never blocked by delay().
 *
 * Pre-operation hardware checks:
 *   - Verify LCD I2C address (0x27 vs 0x3F), SENSOR_ACTIVE_STATE,
 *     RELAY_ACTIVE_LOW, and X/Y/Z motor directions.
 *   - Determine Z_DOWN_TIME and Z_UP_TIME experimentally on hardware.
 * ============================================================================
 */

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// =====================================
// LCD
// =====================================
LiquidCrystal_I2C lcd(0x27, 16, 2);

// =====================================
// Input pins
// =====================================
const int JOY_X = A0;
const int JOY_Y = A1;

const int START_BTN = 2;
const int GRAB_BTN  = 3;

const int SENSOR_1 = 4;
const int SENSOR_2 = 5;
const int SENSOR_3 = 6;

// =====================================
// Output pins
// =====================================
const int X_FORWARD  = 7;
const int X_BACKWARD = 8;

const int Y_FORWARD  = 9;
const int Y_BACKWARD = 10;

const int Z_DOWN = 11;
const int Z_UP   = 12;

const int RELAY_PIN  = 13;
const int BUZZER_PIN = A2;

// =====================================
// Settings
// =====================================

// 릴레이 작동 논리
const bool RELAY_ACTIVE_LOW = false;

// 센서 감지 논리
// 센서 값이 LOW일 때 감지되면 LOW 유지
// HIGH일 때 감지되면 HIGH로 변경
const int SENSOR_ACTIVE_STATE = LOW;

// 게임 제한 시간
const unsigned long GAME_TIME = 60000UL; // 60초

// 득점
const int SCORE_1 = 10;
const int SCORE_2 = 20;
const int SCORE_3 = 30;

// [TEMPORARY] Z축 이동 시간 (임시 설정값 - 확정 사양 아님, 부품 수령 후 실험으로 결정 예정)
// CAD(540K300 @ 54-55 rpm, φ20 mm 糸巻) 기준 약 56.5 mm/s (700 ms ≈ 40 mm 이동)
const unsigned long Z_DOWN_TIME = 700;
const unsigned long Z_UP_TIME   = 700;

// 조이스틱 임계값
const int JOY_LOW    = 350;
const int JOY_CENTER = 512;
const int JOY_HIGH   = 670;

// 방향 급반전 돌입전류 방지 대기 시간 (ms)
const unsigned long MOTOR_REVERSE_DEADTIME = 80;

// 버튼 채터링 방지
const unsigned long DEBOUNCE_TIME = 40;

// =====================================
// Buzzer melodies (Super Mario style)
// =====================================
// 【START】マリオ地上BGMイントロ風（ミ5-ミ5-休-ミ5-休-ド5-ミ5-ソ5, 実機テンポ ~200 BPM）
const int MELODY_START_NOTES[]     = { 659, 659, 0,   659, 0,   523, 659, 784 };
const int MELODY_START_DURATIONS[] = { 135, 135, 135, 135, 135, 135, 270, 420 };
const int MELODY_START_LENGTH      = 8;

// 【低】SCORE_1 (+10): コイン音風（シ5 → ミ6）
const int MELODY_COIN_NOTES[]     = { 988, 1319 };
const int MELODY_COIN_DURATIONS[] = { 100, 400  };
const int MELODY_COIN_LENGTH      = 2;

// 【中】SCORE_2 (+20): 中当たり・ファンファーレ風（ド5 → ミ5 → ソ5 → ド6）
const int MELODY_MID_NOTES[]     = { 523, 659, 784, 1047 };
const int MELODY_MID_DURATIONS[] = { 90,  90,  90,  350  };
const int MELODY_MID_LENGTH      = 4;

// 【高】SCORE_3 (+30): 大当たり・1UP音（ミ6 → ソ6 → ミ7 → ド7 → レ7 → ソ7）
const int MELODY_1UP_NOTES[]     = { 1319, 1568, 2637, 2093, 2349, 3136 };
const int MELODY_1UP_DURATIONS[] = { 125,  125,  125,  125,  125,  125  };
const int MELODY_1UP_LENGTH      = 6;

// 【GAME OVER】マリオ ゲームオーバー風（実機テンポ ~3.7 s）
const int MELODY_GAME_OVER_NOTES[]     = {
  523, 0,   392, 0,   330,
  440, 494, 440,
  415, 466, 415,
  392, 370, 392
};
const int MELODY_GAME_OVER_DURATIONS[] = {
  260, 120, 260, 120, 380,
  210, 210, 210,
  210, 210, 210,
  170, 170, 650
};
const int MELODY_GAME_OVER_LENGTH      = 14;

// =====================================
// Game state
// =====================================
enum GameState {
  WAIT_START,
  READY,
  GRABBED,
  RELEASE_DOWN,
  RELEASE_UP,
  GAME_OVER
};

GameState gameState = WAIT_START;

unsigned long gameStartTime  = 0;
unsigned long stateStartTime = 0;

unsigned long remainingTime = GAME_TIME;

int score = 0;

// =====================================
// Button states
// =====================================
bool startStable = HIGH;
bool grabStable  = HIGH;

bool startLastReading = HIGH;
bool grabLastReading  = HIGH;

unsigned long startChangeTime = 0;
unsigned long grabChangeTime  = 0;

// =====================================
// Sensor states
// =====================================
bool scoreSensorsArmed = false;
bool sensor1WasActive  = false;
bool sensor2WasActive  = false;
bool sensor3WasActive  = false;

// =====================================
// Update timers
// =====================================
unsigned long lastDisplayTime = 0;
unsigned long lastSerialTime  = 0;

// =====================================
// Motor reversal dead-time states
// =====================================
int lastXDir = 0;
int lastYDir = 0;
bool xInDeadtime = false;
bool yInDeadtime = false;
unsigned long xDeadtimeStart = 0;
unsigned long yDeadtimeStart = 0;

// =====================================
// Buzzer melody states (non-blocking)
// =====================================
const int *activeMelodyNotes     = nullptr;
const int *activeMelodyDurations = nullptr;
int activeMelodyLength           = 0;
int activeMelodyIndex            = 0;
unsigned long melodyNoteStart    = 0;
unsigned long melodyNoteStepMs   = 0;
bool melodyPlaying               = false;

// =====================================
// Buzzer control (non-blocking)
// =====================================
void stopMelody() {
  melodyPlaying         = false;
  activeMelodyNotes     = nullptr;
  activeMelodyDurations = nullptr;
  activeMelodyLength    = 0;
  activeMelodyIndex     = 0;
  melodyNoteStepMs      = 0;
  noTone(BUZZER_PIN);
}

void startMelodyNote(int index, unsigned long now) {
  int freq     = activeMelodyNotes[index];
  int duration = activeMelodyDurations[index];

  if (freq > 0) {
    tone(BUZZER_PIN, freq, duration);
  } else {
    noTone(BUZZER_PIN);
  }

  melodyNoteStart  = now;
  // 元の提案の delay(durations[i] * 1.1) と同等の音間インターバル
  melodyNoteStepMs = ((unsigned long)duration * 11UL) / 10UL;
}

void startMelody(const int melody[], const int durations[], int length) {
  if (melody == nullptr || durations == nullptr || length <= 0) {
    stopMelody();
    return;
  }

  noTone(BUZZER_PIN);
  activeMelodyNotes     = melody;
  activeMelodyDurations = durations;
  activeMelodyLength    = length;
  activeMelodyIndex     = 0;
  melodyPlaying         = true;

  startMelodyNote(0, millis());
}

void playStartSound() {
  startMelody(MELODY_START_NOTES, MELODY_START_DURATIONS, MELODY_START_LENGTH);
}

void playCoinSound() {
  startMelody(MELODY_COIN_NOTES, MELODY_COIN_DURATIONS, MELODY_COIN_LENGTH);
}

void playMidSound() {
  startMelody(MELODY_MID_NOTES, MELODY_MID_DURATIONS, MELODY_MID_LENGTH);
}

void play1UPSound() {
  startMelody(MELODY_1UP_NOTES, MELODY_1UP_DURATIONS, MELODY_1UP_LENGTH);
}

void playGameOverSound() {
  startMelody(MELODY_GAME_OVER_NOTES, MELODY_GAME_OVER_DURATIONS, MELODY_GAME_OVER_LENGTH);
}

void updateBuzzer() {
  if (!melodyPlaying) {
    return;
  }

  unsigned long now = millis();
  if (now - melodyNoteStart < melodyNoteStepMs) {
    return;
  }

  activeMelodyIndex++;
  if (activeMelodyIndex >= activeMelodyLength) {
    stopMelody();
    return;
  }

  startMelodyNote(activeMelodyIndex, now);
}

// =====================================
// Basic control
// =====================================
void allMotorLedsOff() {
  digitalWrite(X_FORWARD, LOW);
  digitalWrite(X_BACKWARD, LOW);

  digitalWrite(Y_FORWARD, LOW);
  digitalWrite(Y_BACKWARD, LOW);

  digitalWrite(Z_DOWN, LOW);
  digitalWrite(Z_UP, LOW);

  lastXDir = 0;
  lastYDir = 0;
}

void relayControl(bool on) {
  if (RELAY_ACTIVE_LOW) {
    digitalWrite(RELAY_PIN, on ? LOW : HIGH);
  } else {
    digitalWrite(RELAY_PIN, on ? HIGH : LOW);
  }
}

void stopAllOutputs() {
  allMotorLedsOff();
  relayControl(false);
  stopMelody();
}

// =====================================
// Button debounce
// =====================================
bool buttonPressed(
  int pin,
  bool &stableState,
  bool &lastReading,
  unsigned long &changeTime
) {
  bool reading = digitalRead(pin);

  if (reading != lastReading) {
    changeTime = millis();
    lastReading = reading;
  }

  if (millis() - changeTime >= DEBOUNCE_TIME) {
    if (reading != stableState) {
      stableState = reading;

      if (stableState == LOW) {
        return true;
      }
    }
  }

  return false;
}

// =====================================
// Start game
// =====================================
void startGame() {
  stopAllOutputs();

  score = 0;
  remainingTime = GAME_TIME;

  scoreSensorsArmed = false;
  sensor1WasActive  = false;
  sensor2WasActive  = false;
  sensor3WasActive  = false;

  xInDeadtime = false;
  yInDeadtime = false;

  gameStartTime = millis();

  gameState = READY;

  playStartSound();

  Serial.println("GAME START");
}

// =====================================
// GRAB / RELEASE control
// =====================================
void handleGrabRelease() {
  if (gameState == READY) {
    // 첫 번째 입력: GRAB
    // 솔레노이드 ON 상태를 계속 유지
    relayControl(true);

    gameState = GRABBED;

    if (!melodyPlaying) {
      tone(BUZZER_PIN, 1200, 100);
    }

    Serial.println("GRAB: SOLENOID ON");
  }
  else if (gameState == GRABBED) {
    // 두 번째 입력: RELEASE
    // 솔레노이드 OFF
    relayControl(false);

    // Z축 하강 시작
    allMotorLedsOff();

    digitalWrite(Z_DOWN, HIGH);

    gameState = RELEASE_DOWN;
    stateStartTime = millis();

    if (!melodyPlaying) {
      tone(BUZZER_PIN, 800, 100);
    }

    Serial.println("RELEASE: SOLENOID OFF, Z DOWN");
  }
}

// =====================================
// Z-axis sequence
// =====================================
void updateZAxis() {
  unsigned long now = millis();

  switch (gameState) {
    case RELEASE_DOWN:
      if (now - stateStartTime >= Z_DOWN_TIME) {
        digitalWrite(Z_DOWN, LOW);
        digitalWrite(Z_UP, HIGH);

        gameState = RELEASE_UP;
        stateStartTime = now;

        Serial.println("Z UP");
      }
      break;

    case RELEASE_UP:
      if (now - stateStartTime >= Z_UP_TIME) {
        digitalWrite(Z_UP, LOW);

        gameState = READY;

        Serial.println("RELEASE COMPLETE");
      }
      break;

    default:
      break;
  }
}

// =====================================
// Joystick control
// =====================================
void updateJoystick() {
  // 게임 중이 아니거나 Z축 동작 중이면 정지
  if (gameState != READY && gameState != GRABBED) {
    digitalWrite(X_FORWARD, LOW);
    digitalWrite(X_BACKWARD, LOW);
    digitalWrite(Y_FORWARD, LOW);
    digitalWrite(Y_BACKWARD, LOW);
    lastXDir = 0;
    lastYDir = 0;
    xInDeadtime = false;
    yInDeadtime = false;
    return;
  }

  int xValue = analogRead(JOY_X);
  int yValue = analogRead(JOY_Y);

  int xDesired = 0;
  if (xValue < JOY_LOW) {
    xDesired = -1;
  } else if (xValue > JOY_HIGH) {
    xDesired = 1;
  }

  int yDesired = 0;
  if (yValue < JOY_LOW) {
    yDesired = 1;
  } else if (yValue > JOY_HIGH) {
    yDesired = -1;
  }

  // 1축 우선 구동: 대각선 입력 시 변위가 더 큰 1축만 구동 (>= 시 X축 우선)
  if (xDesired != 0 && yDesired != 0) {
    int xMag = abs(xValue - JOY_CENTER);
    int yMag = abs(yValue - JOY_CENTER);
    if (xMag >= yMag) {
      yDesired = 0;
    } else {
      xDesired = 0;
    }
  }

  unsigned long now = millis();

  // X axis (직접 구동 + 80 ms 방향 급반전 데드타임)
  if (xInDeadtime) {
    if (now - xDeadtimeStart >= MOTOR_REVERSE_DEADTIME) {
      xInDeadtime = false;
    }
  }
  if (!xInDeadtime && xDesired != 0 && lastXDir != 0 && xDesired == -lastXDir) {
    xInDeadtime = true;
    xDeadtimeStart = now;
  }
  if (xInDeadtime) {
    digitalWrite(X_FORWARD, LOW);
    digitalWrite(X_BACKWARD, LOW);
    lastXDir = 0;
  } else if (xDesired == -1) {
    digitalWrite(X_FORWARD, LOW);
    digitalWrite(X_BACKWARD, HIGH);
    lastXDir = -1;
  } else if (xDesired == 1) {
    digitalWrite(X_FORWARD, HIGH);
    digitalWrite(X_BACKWARD, LOW);
    lastXDir = 1;
  } else {
    digitalWrite(X_FORWARD, LOW);
    digitalWrite(X_BACKWARD, LOW);
    lastXDir = 0;
  }

  // Y axis (직접 구동 + 80 ms 방향 급반전 데드타임)
  if (yInDeadtime) {
    if (now - yDeadtimeStart >= MOTOR_REVERSE_DEADTIME) {
      yInDeadtime = false;
    }
  }
  if (!yInDeadtime && yDesired != 0 && lastYDir != 0 && yDesired == -lastYDir) {
    yInDeadtime = true;
    yDeadtimeStart = now;
  }
  if (yInDeadtime) {
    digitalWrite(Y_FORWARD, LOW);
    digitalWrite(Y_BACKWARD, LOW);
    lastYDir = 0;
  } else if (yDesired == 1) {
    digitalWrite(Y_FORWARD, HIGH);
    digitalWrite(Y_BACKWARD, LOW);
    lastYDir = 1;
  } else if (yDesired == -1) {
    digitalWrite(Y_FORWARD, LOW);
    digitalWrite(Y_BACKWARD, HIGH);
    lastYDir = -1;
  } else {
    digitalWrite(Y_FORWARD, LOW);
    digitalWrite(Y_BACKWARD, LOW);
    lastYDir = 0;
  }
}

// =====================================
// Sensor scoring
// =====================================
void updateSensors() {
  // 게임 진행 중(READY, GRABBED, RELEASE_DOWN, RELEASE_UP) 모두 득점 감지
  if (gameState == WAIT_START || gameState == GAME_OVER) {
    return;
  }

  bool s1 = (digitalRead(SENSOR_1) == SENSOR_ACTIVE_STATE);
  bool s2 = (digitalRead(SENSOR_2) == SENSOR_ACTIVE_STATE);
  bool s3 = (digitalRead(SENSOR_3) == SENSOR_ACTIVE_STATE);

  // 시작 시 오검출 방지: 모든 센서가 비감지 상태일 때 Arm
  if (!scoreSensorsArmed) {
    if (!s1 && !s2 && !s3) {
      scoreSensorsArmed = true;
      sensor1WasActive  = false;
      sensor2WasActive  = false;
      sensor3WasActive  = false;
      Serial.println("SENSORS ARMED");
    }
    return;
  }

  // Sensor 1 (難易度：低 / 大きい穴 / +10)
  if (s1 && !sensor1WasActive) {
    score += SCORE_1;
    playCoinSound();
    Serial.println("SENSOR 1: +10");
  }

  // Sensor 2 (難易度：中 / 中くらいの穴 / +20)
  if (s2 && !sensor2WasActive) {
    score += SCORE_2;
    playMidSound();
    Serial.println("SENSOR 2: +20");
  }

  // Sensor 3 (難易度：高 / 小さい穴 / +30)
  if (s3 && !sensor3WasActive) {
    score += SCORE_3;
    play1UPSound();
    Serial.println("SENSOR 3: +30");
  }

  // 감지 상태 기억: 계속 가려져 있어도 중복 득점하지 않음
  sensor1WasActive = s1;
  sensor2WasActive = s2;
  sensor3WasActive = s3;
}

// =====================================
// Game timer
// =====================================
void updateGameTimer() {
  if (gameState == WAIT_START || gameState == GAME_OVER) {
    return;
  }

  unsigned long elapsed = millis() - gameStartTime;

  if (elapsed >= GAME_TIME) {
    remainingTime = 0;

    stopAllOutputs();

    gameState = GAME_OVER;

    lcd.clear();

    Serial.println("GAME OVER");

    playGameOverSound();

    return;
  }

  remainingTime = GAME_TIME - elapsed;
}

// =====================================
// LCD display
// =====================================
void updateLCD() {
  unsigned long now = millis();

  if (now - lastDisplayTime < 200) {
    return;
  }

  lastDisplayTime = now;

  unsigned long seconds = (remainingTime + 999) / 1000;

  char line1[17];
  char line2[17];

  snprintf(line1, sizeof(line1), "TIME: %02lu sec    ", seconds);
  snprintf(line2, sizeof(line2), "SCORE: %06d   ", score);

  lcd.setCursor(0, 0);
  lcd.print(line1);

  lcd.setCursor(0, 1);
  lcd.print(line2);
}

// =====================================
// Serial Monitor
// =====================================
void updateSerial() {
  unsigned long now = millis();

  if (now - lastSerialTime < 500) {
    return;
  }

  lastSerialTime = now;

  Serial.print("TIME: ");
  Serial.print((remainingTime + 999) / 1000);

  Serial.print(" | SCORE: ");
  Serial.print(score);

  Serial.print(" | X: ");
  Serial.print(analogRead(JOY_X));

  Serial.print(" | Y: ");
  Serial.print(analogRead(JOY_Y));

  Serial.print(" | STATE: ");
  Serial.println((int)gameState);
}

// =====================================
// Setup
// =====================================
void setup() {
  Serial.begin(9600);

  pinMode(START_BTN, INPUT_PULLUP);
  pinMode(GRAB_BTN, INPUT_PULLUP);

  pinMode(SENSOR_1, INPUT);
  pinMode(SENSOR_2, INPUT);
  pinMode(SENSOR_3, INPUT);

  pinMode(X_FORWARD, OUTPUT);
  pinMode(X_BACKWARD, OUTPUT);

  pinMode(Y_FORWARD, OUTPUT);
  pinMode(Y_BACKWARD, OUTPUT);

  pinMode(Z_DOWN, OUTPUT);
  pinMode(Z_UP, OUTPUT);

  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  stopAllOutputs();

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0, 0);
  lcd.print("TIME: 60 sec    ");

  lcd.setCursor(0, 1);
  lcd.print("SCORE: 000000   ");

  Serial.println("CRANE TEST READY");
}

// =====================================
// Main loop
// =====================================
void loop() {
  // START button
  if (buttonPressed(
    START_BTN,
    startStable,
    startLastReading,
    startChangeTime
  )) {
    if (gameState == WAIT_START || gameState == GAME_OVER) {
      startGame();
    }
  }

  // GRAB / RELEASE button
  if (buttonPressed(
    GRAB_BTN,
    grabStable,
    grabLastReading,
    grabChangeTime
  )) {
    if (gameState == READY || gameState == GRABBED) {
      handleGrabRelease();
    }
  }

  updateGameTimer();
  updateBuzzer();

  // 게임 종료 시 나머지 제어 중단
  if (gameState != GAME_OVER) {
    updateZAxis();
    updateJoystick();
    updateSensors();
  }

  updateLCD();
  updateSerial();
}
