/*
 * Standalone I2C Scanner + 1602 LCD + Passive Buzzer Bench Test
 * Target: Single Arduino Uno R3 (docs/electronics/arduino-pin-map.md)
 * Covers: TST-LCD-01, TST-LCD-02, TST-BUZ-01
 *
 * Wiring:
 *   - 1602 LCD + HW-61 (PCF8574T) I2C Backpack: SDA -> A4, SCL -> A5, VCC -> 5V, GND -> GND
 *   - Passive Buzzer: + -> A2, - -> GND
 *
 * Usage:
 *   1. Upload and open Serial Monitor at 115200 baud.
 *   2. Confirm detected I2C address (0x27 expected for HW-61 with A0-A2 open; fallback 0x3F).
 *   3. Adjust blue contrast potentiometer on the I2C backpack if screen shows solid blocks/blank.
 */

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int BUZZER_PIN = A2;
const uint8_t FALLBACK_LCD_ADDR = 0x27;

LiquidCrystal_I2C* lcd = nullptr;
uint8_t detectedAddr = 0;
unsigned long lastTickMs = 0;
int demoSeconds = 60;
int demoScore = 0;

uint8_t scanI2C() {
  Serial.println(F("[I2C] Scanning 0x03..0x77..."));
  uint8_t firstFound = 0;
  int count = 0;

  for (uint8_t addr = 0x03; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    uint8_t err = Wire.endTransmission();
    if (err == 0) {
      Serial.print(F("[I2C] Found device at 0x"));
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      if (firstFound == 0) firstFound = addr;
      count++;
    }
  }

  if (count == 0) {
    Serial.println(F("[I2C] No devices found! Check SDA(A4)/SCL(A5)/5V/GND wiring."));
  } else {
    Serial.print(F("[I2C] Scan complete. Devices found: "));
    Serial.println(count);
  }
  return firstFound;
}

void playStartupChime() {
  tone(BUZZER_PIN, 1047, 100); // C6
  delay(130);
  tone(BUZZER_PIN, 1319, 100); // E6
  delay(130);
  tone(BUZZER_PIN, 1568, 160); // G6
  delay(180);
  noTone(BUZZER_PIN);
}

void setup() {
  Serial.begin(115200);
  pinMode(BUZZER_PIN, OUTPUT);
  Wire.begin();

  Serial.println(F("=== Claw Machine LCD & Buzzer Bench Test ==="));
  detectedAddr = scanI2C();
  uint8_t lcdAddr = (detectedAddr != 0) ? detectedAddr : FALLBACK_LCD_ADDR;

  lcd = new LiquidCrystal_I2C(lcdAddr, 16, 2);
  lcd->init();
  lcd->backlight();
  lcd->clear();

  lcd->setCursor(0, 0);
  lcd->print(F("CLAW LCD TEST"));
  lcd->setCursor(0, 1);
  lcd->print(F("I2C ADDR: 0x"));
  if (lcdAddr < 16) lcd->print('0');
  lcd->print(lcdAddr, HEX);

  Serial.println(F("[BUZ] Playing startup chime on A2..."));
  playStartupChime();
  delay(1500);
  lcd->clear();
}

void loop() {
  unsigned long now = millis();
  if (now - lastTickMs >= 1000UL) {
    lastTickMs = now;

    // Verify flicker-free HUD formatting matching claw_machine.ino
    char line0[17];
    char line1[17];
    snprintf(line0, sizeof(line0), "TIME: %2d sec    ", demoSeconds);
    snprintf(line1, sizeof(line1), "SCORE: %06d   ", demoScore);

    lcd->setCursor(0, 0);
    lcd->print(line0);
    lcd->setCursor(0, 1);
    lcd->print(line1);

    demoSeconds = (demoSeconds > 0) ? (demoSeconds - 1) : 60;
    demoScore = (demoScore + 10) % 1000;
  }
}
