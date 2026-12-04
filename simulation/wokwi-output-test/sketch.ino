
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// LCD: I2C address 0x27
LiquidCrystal_I2C lcd(0x27, 16, 2);

// Motor direction LEDs
const int X_IN1 = 2;
const int X_IN2 = 4;

const int Y_IN1 = 7;
const int Y_IN2 = 8;

const int Z_IN1 = 10;
const int Z_IN2 = 12;

// Other outputs
const int RELAY_PIN = 11;
const int BUZZER_PIN = 13;

// Z-axis limit switches
const int Z_UPPER = A2;
const int Z_LOWER = A3;

void stopAllMotors() {
  digitalWrite(X_IN1, LOW);
  digitalWrite(X_IN2, LOW);

  digitalWrite(Y_IN1, LOW);
  digitalWrite(Y_IN2, LOW);

  digitalWrite(Z_IN1, LOW);
  digitalWrite(Z_IN2, LOW);
}

void setup() {
  Serial.begin(115200);

  pinMode(X_IN1, OUTPUT);
  pinMode(X_IN2, OUTPUT);

  pinMode(Y_IN1, OUTPUT);
  pinMode(Y_IN2, OUTPUT);

  pinMode(Z_IN1, OUTPUT);
  pinMode(Z_IN2, OUTPUT);

  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  pinMode(Z_UPPER, INPUT_PULLUP);
  pinMode(Z_LOWER, INPUT_PULLUP);
  stopAllMotors();

  digitalWrite(RELAY_PIN, LOW);
  noTone(BUZZER_PIN);

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0, 0);
  lcd.print("OUTPUT BOARD");
  lcd.setCursor(0, 1);
  lcd.print("TEST START");

  Serial.println("OUTPUT BOARD TEST START");
}

void loop() {
  // Display limit switch states
  int upper = digitalRead(Z_UPPER);
  int lower = digitalRead(Z_LOWER);

  Serial.print("Z_UPPER: ");
  Serial.print(upper);

  Serial.print(" | Z_LOWER: ");
  Serial.println(lower);

  delay(200);
  lcd.setCursor(0, 0);
  lcd.print("UP:");
  lcd.print(upper);
  lcd.print(" DOWN:");
  lcd.print(lower);
  lcd.print("   ");

  // X-axis forward
  Serial.println("X FORWARD");
  digitalWrite(X_IN1, HIGH);
  digitalWrite(X_IN2, LOW);
  delay(1500);
  stopAllMotors();
  delay(500);

  // X-axis reverse
  Serial.println("X REVERSE");
  digitalWrite(X_IN1, LOW);
  digitalWrite(X_IN2, HIGH);
  delay(1500);
  stopAllMotors();
  delay(500);

  // Y-axis forward
  Serial.println("Y FORWARD");
  digitalWrite(Y_IN1, HIGH);
  digitalWrite(Y_IN2, LOW);
  delay(1500);
  stopAllMotors();
  delay(500);

  // Y-axis reverse
  Serial.println("Y REVERSE");
  digitalWrite(Y_IN1, LOW);
  digitalWrite(Y_IN2, HIGH);
  delay(1500);
  stopAllMotors();
  delay(500);

  // Z-axis down
  if (digitalRead(Z_LOWER) == HIGH) {
    Serial.println("Z DOWN");
    digitalWrite(Z_IN1, HIGH);
    digitalWrite(Z_IN2, LOW);
    delay(1500);
  }
  stopAllMotors();
  delay(500);

  // Z-axis up
  if (digitalRead(Z_UPPER) == HIGH) {
    Serial.println("Z UP");
    digitalWrite(Z_IN1, LOW);
    digitalWrite(Z_IN2, HIGH);
    delay(1500);
  }
  stopAllMotors();
  delay(500);

  // Solenoid relay
  Serial.println("RELAY ON");
  digitalWrite(RELAY_PIN, HIGH);
  delay(1500);

  digitalWrite(RELAY_PIN, LOW);
  Serial.println("RELAY OFF");
  delay(500);

  // Buzzer
  Serial.println("BUZZER");
  tone(BUZZER_PIN, 1000);
  delay(500);
  noTone(BUZZER_PIN);

  delay(1000);
}