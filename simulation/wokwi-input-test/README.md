# Stage 2 (Input Board): Wokwi Project – Independent Input-Side Board Test (Archived) / 2단계(입력 보드): 독립 입력 보드 테스트(보존)

![Stage 2 Input Board](board.png)

- **Original Wokwi Link:** https://wokwi.com/projects/480317286008085505
- **Architecture Stage:** Stage 2 (Input Side) — Paired with the independent output-side board (`480317243630920705`) when the team explored splitting input and output responsibilities onto two separate Arduino Uno R3 boards.
- **Archived Original Files:**
  - `board.png` (captured Wokwi circuit diagram)
  - `sketch.ino` (`INPUT BOARD UART TEST`: `SoftwareSerial link(3, 2)` @ 9600 baud, Joystick `A0/A1`, `START=D4`, `GRAB=D5`, `SCORE_1..3=D6..D8`, `X_LEFT/X_RIGHT=D9/D10`, `Y_FRONT/Y_BACK=D11/D12`)
  - `diagram.json` (original Wokwi circuit layout)
  - `l298n.chip.json`, `l298n.chip.c`
- **Important:** Superseded by the final single-Arduino build (`simulation/wokwi-current/`). Do **not** use these pin assignments for the current single-board physical build.
