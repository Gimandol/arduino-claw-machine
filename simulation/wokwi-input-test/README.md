# Stage 1: Wokwi Project A – Initial Two-Board Demo ("Crane game Demo-1", Archived) / 1단계: 초기 2보드 연동 구상(보존)

![Stage 1 Wokwi Board](board.png)

- **Original Wokwi Link:** https://wokwi.com/projects/480097044793910273
- **Architecture Stage:** Stage 1 — Initial two-Arduino Uno R3 interconnected concept (`SoftwareSerial` UART) including full X-limit, Y-limit, and Z-limit switches.
- **Recovered Original Files:**
  - `board.png` (captured Wokwi circuit diagram)
  - `sketch.ino` (`SoftwareSerial link(3, 2)` @ 9600 baud, reads `JOY_X=A0`, `JOY_Y=A1` every 100 ms and transmits `x,y`)
  - `diagram.json` (original Wokwi circuit layout)
  - `l298n.chip.json`, `l298n.chip.c` (custom Wokwi L298N chip stub)
- **Evolution Note:** After judging that inter-board linking/synchronization would be difficult to operate reliably in practice, the team next explored splitting input/output into independent boards (Stage 2) before finally consolidating onto a single Arduino Uno R3 without limit switches (Stage 3).
- **Important:** Do **not** use these pin assignments for the current single-board physical build.
