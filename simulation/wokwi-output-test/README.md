# Stage 2: Wokwi Project B – Independent Output-Side Board Test (Archived) / 2단계: 독립 입출력 분리 테스트(보존)

![Stage 2 Wokwi Board](board.png)

- **Original Wokwi Link:** https://wokwi.com/projects/480317243630920705
- **Architecture Stage:** Stage 2 — After deciding that linking two Arduino boards over UART would be difficult to run reliably, the team explored dividing responsibilities into independent input-side and output-side boards (independent coding and operation). This circuit tested the output-side board independently.
- **Recovered Original Files:**
  - `board.png` (captured Wokwi circuit diagram)
  - `sketch.ino` (tests 6 motor-direction LEDs on `D2/D4`, `D7/D8`, `D10/D12`, `RELAY_PIN=11`, `BUZZER_PIN=13`, `Z_UPPER=A2`, `Z_LOWER=A3`, and `LiquidCrystal_I2C(0x27, 16, 2)`)
  - `diagram.json` (original Wokwi circuit layout)
  - `libraries.txt` (`LiquidCrystal I2C`)
  - `l298n.chip.json`, `l298n.chip.c`
- **Important:** The 6 motor-direction LEDs and limit switches (`A2/A3`) are **archived simulation/test features** and are NOT part of the current physical BOM or single-board pin map.
