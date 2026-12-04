# Wokwi Project A – Input-Side Test (Archived) / 입력 측 시뮬레이션(보존)

- **Original Wokwi Link:** https://wokwi.com/projects/480097044793910273
- **Architecture Stage:** Earlier two-Arduino Uno R3 UART architecture (superseded by single-board design).
- **Recovered Original Files:**
  - `sketch.ino` (`SoftwareSerial link(3, 2)` @ 9600 baud, reads `JOY_X=A0`, `JOY_Y=A1` every 100 ms and transmits `x,y`)
  - `diagram.json` (original Wokwi circuit layout)
  - `l298n.chip.json`, `l298n.chip.c` (custom Wokwi L298N chip stub)
- **Important:** Do **not** use these pin assignments for the current single-board physical build.
