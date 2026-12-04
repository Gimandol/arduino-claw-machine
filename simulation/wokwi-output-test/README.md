# Wokwi Project B – Output-Side Test (Archived) / 출력 측 시뮬레이션(보존)

- **Original Wokwi Link:** https://wokwi.com/projects/480317243630920705
- **Architecture Stage:** Earlier two-Arduino output board bench test (superseded by single-board design).
- **Recovered Original Files:**
  - `sketch.ino` (tests 6 motor-direction LEDs on `D2/D4`, `D7/D8`, `D10/D12`, `RELAY_PIN=11`, `BUZZER_PIN=13`, `Z_UPPER=A2`, `Z_LOWER=A3`, and `LiquidCrystal_I2C(0x27, 16, 2)`)
  - `diagram.json` (original Wokwi circuit layout)
  - `libraries.txt` (`LiquidCrystal I2C`)
  - `l298n.chip.json`, `l298n.chip.c`
- **Important:** The 6 motor-direction LEDs and limit switches (`A2/A3`) are **archived simulation/test features** and are NOT part of the current physical BOM or single-board pin map.
