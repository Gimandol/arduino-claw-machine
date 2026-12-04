/*
 * ============================================================================
 * Doshisha University – Mechanical Systems Engineering
 * Arduino Claw Machine Controller (Single Arduino Uno R3 Architecture)
 *
 * [IMPORTANT NOTICE / 중요 안내 / 重要事項]
 * This file is a RECONSTRUCTED IMPLEMENTATION based on the current single-board
 * specification (Phase 5+). It is NOT an unverified historical original file.
 * - Initial timing values (Z_DOWN_TIME, Z_UP_TIME = 700 ms) are placeholders
 *   and MUST be calibrated on physical hardware.
 * - LCD I2C address (0x27), TCRT5000 active polarity, relay trigger polarity,
 *   and motor direction polarity MUST be verified before full-power operation.
 * ============================================================================
 */

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// ============================================================================
// ピン定義 (핀 정의)
// ============================================================================
const int PIN_JOY_X        = A0; // ジョイスティックX軸 (조이스틱 X축)
const int PIN_JOY_Y        = A1; // ジョイスティックY軸 (조이스틱 Y축)
const int PIN_BUZZER       = A2; // パッシブブザー (패시브 부저)
// A3: 予備ピン (예비 핀)
// A4: I2C SDA, A5: I2C SCL

const int PIN_BTN_START    = 2;  // STARTボタン (START 버튼, INPUT_PULLUP)
const int PIN_BTN_GRAB     = 3;  // GRAB/RELEASE統合ボタン (통합 버튼, INPUT_PULLUP)

const int PIN_SENSOR_1     = 4;  // 得点センサ1 (득점 센서 1: 10점)
const int PIN_SENSOR_2     = 5;  // 得点センサ2 (득점 센서 2: 20점)
const int PIN_SENSOR_3     = 6;  // 得点センサ3 (득점 센서 3: 30점)

const int PIN_X_IN1        = 7;  // L298N #1 IN1 (X軸モータ)
const int PIN_X_IN2        = 8;  // L298N #1 IN2 (X軸モータ)
const int PIN_Y_IN1        = 9;  // L298N #1 IN3 (Y軸モータ)
const int PIN_Y_IN2        = 10; // L298N #1 IN4 (Y軸モータ)
const int PIN_Z_IN1        = 11; // L298N #2 IN1 (Z軸モータ)
const int PIN_Z_IN2        = 12; // L298N #2 IN2 (Z軸モータ)

const int PIN_SOLENOID     = 13; // ソレノイドリレー制御 (솔레노이드 릴레이 제어)

// ============================================================================
// 設定パラメータ・極性定数 (설정 파라미터 및 극성 상수 - 실기 검증 필요)
// ============================================================================
const unsigned long GAME_TIME    = 60000UL; // 制限時間60秒 (제한 시간 60초)
const unsigned long Z_DOWN_TIME  = 700UL;   // Z軸下降時間・初期値 (Z축 하강 시간·초기값)
const unsigned long Z_UP_TIME    = 700UL;   // Z軸上昇時間・初期値 (Z축 상승 시간·초기값)
const unsigned long DEBOUNCE_MS  = 40UL;    // ボタンチャタリング防止 (버튼 디바운스)
const unsigned long SERIAL_MS    = 500UL;   // デバッグ出力周期 (시리얼 디버그 주기)

const int JOY_CENTER             = 512;
const int JOY_DEADZONE           = 120;     // ジョイスティック不感帯 (조이스틱 데드존)

// 実機テストで極性を確認すること (실기 테스트로 극성 확인 필수)
const int SENSOR_ACTIVE_STATE    = LOW;     // TCRT5000検出時の出力 (검출 시 출력 극성)
const int RELAY_ON_STATE         = HIGH;    // リレーON極性 (릴레이 ON 극성)
const int RELAY_OFF_STATE        = LOW;     // リレーOFF極性 (릴레이 OFF 극성)

const int SENSOR_PINS[3]         = { PIN_SENSOR_1, PIN_SENSOR_2, PIN_SENSOR_3 };
const int SENSOR_POINTS[3]       = { 10, 20, 30 };

// LCDアドレス 0x27 は暫定値 (0x3F の可能性あり、実機で確認)
LiquidCrystal_I2C lcd(0x27, 16, 2);

// ============================================================================
// ゲーム状態定義 (게임 상태 정의)
// ============================================================================
enum GameState {
  WAIT_START,
  READY,
  GRABBED,
  RELEASE_DOWN,
  RELEASE_UP,
  GAME_OVER
};

GameState currentState = WAIT_START;

// ============================================================================
// 状態変数 (상태 변수)
// ============================================================================
unsigned long gameStartMillis  = 0;
unsigned long zPhaseStartMillis = 0;
unsigned long lastSerialMillis = 0;

unsigned long score            = 0;
int lastDisplayedSec           = -1;
unsigned long lastDisplayedScore = 999999UL;
GameState lastDisplayedState   = GAME_OVER;

// センサ開始時誤検知防止用フラグ (센서 시작 시 오검출 방지 플래그)
bool scoreSensorsArmed         = false;
bool prevSensorActive[3]       = { false, false, false };

// ボタンデバウンス構造体 (버튼 디바운스 구조체)
struct DebouncedButton {
  int pin;
  bool lastReading;
  bool stableState;
  unsigned long lastChangeMillis;
};

DebouncedButton btnStart = { PIN_BTN_START, HIGH, HIGH, 0 };
DebouncedButton btnGrab  = { PIN_BTN_GRAB,  HIGH, HIGH, 0 };

// ============================================================================
// ヘルパー関数: ボタン・モータ・ソレノイド (헬퍼 함수: 버튼·모터·솔레노이드)
// ============================================================================

// ボタンの押下エッジ(HIGH -> LOW)を1ループにつき1回だけ検出する
// (버튼의 눌림 에지(HIGH -> LOW)를 루프당 1회만 검출한다)
bool pollButtonPressed(DebouncedButton &btn, unsigned long now) {
  bool reading = digitalRead(btn.pin);
  if (reading != btn.lastReading) {
    btn.lastChangeMillis = now;
    btn.lastReading = reading;
  }
  if ((now - btn.lastChangeMillis) >= DEBOUNCE_MS) {
    if (reading != btn.stableState) {
      btn.stableState = reading;
      if (btn.stableState == LOW) {
        return true;
      }
    }
  }
  return false;
}

// ソレノイドリレーの出力を設定する
// (솔레노이드 릴레이 출력을 설정한다)
void setSolenoid(bool on) {
  digitalWrite(PIN_SOLENOID, on ? RELAY_ON_STATE : RELAY_OFF_STATE);
}

// X/Y軸モータを停止する
// (X/Y축 모터를 정지한다)
void stopXYMotors() {
  digitalWrite(PIN_X_IN1, LOW);
  digitalWrite(PIN_X_IN2, LOW);
  digitalWrite(PIN_Y_IN1, LOW);
  digitalWrite(PIN_Y_IN2, LOW);
}

// Z軸モータを停止する
// (Z축 모터를 정지한다)
void stopZMotor() {
  digitalWrite(PIN_Z_IN1, LOW);
  digitalWrite(PIN_Z_IN2, LOW);
}

// 全モータを停止する
// (모든 모터를 정지한다)
void stopAllMotors() {
  stopXYMotors();
  stopZMotor();
}

// ============================================================================
// 主要制御関数 (주요 제어 함수)
// ============================================================================

// ゲーム開始時の初期化処理
// (게임 시작 시 초기화 처리)
void startGame(unsigned long now) {
  stopAllMotors();
  setSolenoid(false);

  score = 0;
  gameStartMillis = now;
  scoreSensorsArmed = false;
  for (int i = 0; i < 3; i++) {
    prevSensorActive[i] = false;
  }

  currentState = READY;
  lastDisplayedSec = -1;
  lastDisplayedScore = 999999UL;

  tone(PIN_BUZZER, 1200, 120);
  Serial.println(F("[EVENT] GAME START"));
}

// ゲーム終了時の安全停止処理
// (게임 종료 시 안전 정지 처리)
void endGame() {
  stopAllMotors();
  setSolenoid(false);
  currentState = GAME_OVER;

  tone(PIN_BUZZER, 600, 300);
  Serial.print(F("[EVENT] GAME OVER | FINAL SCORE: "));
  Serial.println(score);
}

// 残り時間の更新とタイムアップ判定（最優先）
// (남은 시간 갱신 및 타임업 판정 - 최우선)
void updateGameTimer(unsigned long now) {
  if (currentState == WAIT_START || currentState == GAME_OVER) {
    return;
  }
  if ((now - gameStartMillis) >= GAME_TIME) {
    endGame();
  }
}

// ジョイスティックによるX/Y軸手動制御
// (조이스틱에 의한 X/Y축 수동 제어)
void updateJoystick() {
  // READY と GRABBED 状態のみX/Y移動を許可
  // (READY 및 GRABBED 상태에서만 X/Y 이동 허용)
  if (currentState != READY && currentState != GRABBED) {
    stopXYMotors();
    return;
  }

  int joyX = analogRead(PIN_JOY_X);
  int joyY = analogRead(PIN_JOY_Y);

  // X軸方向制御 (X축 방향 제어)
  if (joyX < (JOY_CENTER - JOY_DEADZONE)) {
    digitalWrite(PIN_X_IN1, HIGH);
    digitalWrite(PIN_X_IN2, LOW);
  } else if (joyX > (JOY_CENTER + JOY_DEADZONE)) {
    digitalWrite(PIN_X_IN1, LOW);
    digitalWrite(PIN_X_IN2, HIGH);
  } else {
    digitalWrite(PIN_X_IN1, LOW);
    digitalWrite(PIN_X_IN2, LOW);
  }

  // Y軸方向制御 (Y축 방향 제어)
  if (joyY < (JOY_CENTER - JOY_DEADZONE)) {
    digitalWrite(PIN_Y_IN1, HIGH);
    digitalWrite(PIN_Y_IN2, LOW);
  } else if (joyY > (JOY_CENTER + JOY_DEADZONE)) {
    digitalWrite(PIN_Y_IN1, LOW);
    digitalWrite(PIN_Y_IN2, HIGH);
  } else {
    digitalWrite(PIN_Y_IN1, LOW);
    digitalWrite(PIN_Y_IN2, LOW);
  }
}

// GRAB/RELEASE 統合ボタンの状態遷移処理
// (GRAB/RELEASE 통합 버튼 상태 전이 처리)
void handleGrabRelease(bool grabPressed, unsigned long now) {
  if (!grabPressed) {
    return;
  }

  if (currentState == READY) {
    // 1回目押下: ソレノイドを連続ONにし、GRABBED状態へ
    // (1차 입력: 솔레노이드를 연속 ON하고 GRABBED 상태로 전이)
    setSolenoid(true);
    currentState = GRABBED;
    tone(PIN_BUZZER, 1500, 80);
    Serial.println(F("[STATE] READY -> GRABBED (Solenoid ON)"));
  } else if (currentState == GRABBED) {
    // 2回目押下: ソレノイドをOFFにし、Z軸下降シーケンス開始
    // (2차 입력: 솔레노이드를 OFF하고 Z축 하강 시퀀스 시작)
    setSolenoid(false);
    stopXYMotors();
    digitalWrite(PIN_Z_IN1, HIGH);
    digitalWrite(PIN_Z_IN2, LOW);
    zPhaseStartMillis = now;
    currentState = RELEASE_DOWN;
    tone(PIN_BUZZER, 1000, 80);
    Serial.println(F("[STATE] GRABBED -> RELEASE_DOWN (Solenoid OFF)"));
  }
  // RELEASE_DOWN / RELEASE_UP 中の追加押下は無視する
  // (RELEASE_DOWN / RELEASE_UP 중 추가 입력은 무시)
}

// Z軸の時間制御昇降シーケンス
// (Z축 시간 기반 승강 시퀀스)
void updateZAxis(unsigned long now) {
  if (currentState == RELEASE_DOWN) {
    if ((now - zPhaseStartMillis) >= Z_DOWN_TIME) {
      stopZMotor();
      digitalWrite(PIN_Z_IN1, LOW);
      digitalWrite(PIN_Z_IN2, HIGH);
      zPhaseStartMillis = now;
      currentState = RELEASE_UP;
      Serial.println(F("[STATE] RELEASE_DOWN -> RELEASE_UP"));
    }
  } else if (currentState == RELEASE_UP) {
    if ((now - zPhaseStartMillis) >= Z_UP_TIME) {
      stopZMotor();
      currentState = READY;
      Serial.println(F("[STATE] RELEASE_UP -> READY"));
    }
  }
}

// 得点センサの読み取り・Arming・立ち上がりエッジ検出
// (득점 센서 읽기·Arming·상승 에지 검출)
void updateSensors() {
  if (currentState == WAIT_START || currentState == GAME_OVER) {
    return;
  }

  bool activeNow[3];
  bool anyActive = false;
  for (int i = 0; i < 3; i++) {
    activeNow[i] = (digitalRead(SENSOR_PINS[i]) == SENSOR_ACTIVE_STATE);
    if (activeNow[i]) {
      anyActive = true;
    }
  }

  // 開始時誤検知防止: 全センサが非検出状態になるまでArmしない
  // (시작 시 오검출 방지: 모든 센서가 비검출 상태가 될 때까지 Arm 보류)
  if (!scoreSensorsArmed) {
    if (!anyActive) {
      scoreSensorsArmed = true;
      for (int i = 0; i < 3; i++) {
        prevSensorActive[i] = false;
      }
      Serial.println(F("[SENSOR] All sensors clear -> ARMED"));
    }
    return;
  }

  // 非検出 -> 検出の遷移時のみ1回加算
  // (비검출 -> 검출 전이 시에만 1회 가산)
  for (int i = 0; i < 3; i++) {
    if (activeNow[i] && !prevSensorActive[i]) {
      score += SENSOR_POINTS[i];
      tone(PIN_BUZZER, 1800, 100);
      Serial.print(F("[SCORE] Sensor "));
      Serial.print(i + 1);
      Serial.print(F(" +"));
      Serial.print(SENSOR_POINTS[i]);
      Serial.print(F(" -> Total: "));
      Serial.println(score);
    }
    prevSensorActive[i] = activeNow[i];
  }
}

// LCD表示の更新（ちらつき防止のため変化時のみ描画）
// (LCD 표시 갱신 - 깜빡임 방지를 위해 값 변경 시에만 출력)
void updateLCD(unsigned long now) {
  if (currentState == WAIT_START) {
    if (lastDisplayedState != WAIT_START) {
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("CLAW MACHINE");
      lcd.setCursor(0, 1);
      lcd.print("PRESS START");
      lastDisplayedState = WAIT_START;
    }
    return;
  }

  if (currentState == GAME_OVER) {
    if (lastDisplayedState != GAME_OVER) {
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("GAME OVER");
      lcd.setCursor(0, 1);
      char buf[17];
      snprintf(buf, sizeof(buf), "SCORE: %06lu", score);
      lcd.print(buf);
      lastDisplayedState = GAME_OVER;
    }
    return;
  }

  unsigned long elapsed = now - gameStartMillis;
  int remainingSec = (elapsed >= GAME_TIME) ? 0 : (int)((GAME_TIME - elapsed + 999UL) / 1000UL);

  if (lastDisplayedState == WAIT_START || lastDisplayedState == GAME_OVER) {
    lcd.clear();
    lastDisplayedSec = -1;
    lastDisplayedScore = 999999UL;
  }
  lastDisplayedState = currentState;

  if (remainingSec != lastDisplayedSec) {
    char line0[17];
    snprintf(line0, sizeof(line0), "TIME: %2d sec    ", remainingSec);
    lcd.setCursor(0, 0);
    lcd.print(line0);
    lastDisplayedSec = remainingSec;
  }

  if (score != lastDisplayedScore) {
    char line1[17];
    snprintf(line1, sizeof(line1), "SCORE: %06lu   ", score);
    lcd.setCursor(0, 1);
    lcd.print(line1);
    lastDisplayedScore = score;
  }
}

// シリアルモニタへの定期デバッグ出力
// (시리얼 모니터 주기적 디버그 출력)
void updateSerial(unsigned long now) {
  if ((now - lastSerialMillis) < SERIAL_MS) {
    return;
  }
  lastSerialMillis = now;

  Serial.print(F("STATE="));
  Serial.print((int)currentState);
  Serial.print(F(" | JOY=("));
  Serial.print(analogRead(PIN_JOY_X));
  Serial.print(F(","));
  Serial.print(analogRead(PIN_JOY_Y));
  Serial.print(F(") | SENS=("));
  Serial.print(digitalRead(PIN_SENSOR_1));
  Serial.print(F(","));
  Serial.print(digitalRead(PIN_SENSOR_2));
  Serial.print(F(","));
  Serial.print(digitalRead(PIN_SENSOR_3));
  Serial.print(F(") | ARMED="));
  Serial.print(scoreSensorsArmed ? 1 : 0);
  Serial.print(F(" | SCORE="));
  Serial.println(score);
}

// ============================================================================
// setup() / loop()
// ============================================================================
void setup() {
  Serial.begin(115200);

  pinMode(PIN_BTN_START, INPUT_PULLUP);
  pinMode(PIN_BTN_GRAB,  INPUT_PULLUP);

  pinMode(PIN_SENSOR_1, INPUT);
  pinMode(PIN_SENSOR_2, INPUT);
  pinMode(PIN_SENSOR_3, INPUT);

  pinMode(PIN_X_IN1, OUTPUT);
  pinMode(PIN_X_IN2, OUTPUT);
  pinMode(PIN_Y_IN1, OUTPUT);
  pinMode(PIN_Y_IN2, OUTPUT);
  pinMode(PIN_Z_IN1, OUTPUT);
  pinMode(PIN_Z_IN2, OUTPUT);

  pinMode(PIN_SOLENOID, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);

  stopAllMotors();
  setSolenoid(false);
  noTone(PIN_BUZZER);

  lcd.init();
  lcd.backlight();

  Serial.println(F("Claw Machine Controller Initialized (Reconstructed Single-Uno Firmware)"));
}

void loop() {
  unsigned long now = millis();

  // 1. ボタン読み取り（デバウンス付き・1ループ1回）
  // (버튼 읽기 - 디바운스 포함, 루프당 1회)
  bool startPressed = pollButtonPressed(btnStart, now);
  bool grabPressed  = pollButtonPressed(btnGrab, now);

  if (startPressed && (currentState == WAIT_START || currentState == GAME_OVER)) {
    startGame(now);
  }

  // 2. ゲームタイマ更新（タイムアップ最優先）
  // (게임 타이머 갱신 - 타임업 최우선)
  updateGameTimer(now);

  // 3. ジョイスティック制御 (조이스틱 제어)
  updateJoystick();

  // 4. GRAB/RELEASE状態遷移 (GRAB/RELEASE 상태 전이)
  handleGrabRelease(grabPressed, now);

  // 5. Z軸昇降シーケンス (Z축 승강 시퀀스)
  updateZAxis(now);

  // 6. 得点センサ処理 (득점 센서 처리)
  updateSensors();

  // 7. LCD表示更新 (LCD 표시 갱신)
  updateLCD(now);

  // 8. シリアルデバッグ出力 (시리얼 디버그 출력)
  updateSerial(now);
}
