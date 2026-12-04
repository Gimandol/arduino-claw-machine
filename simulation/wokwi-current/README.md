# Stage 3 (Final): Wokwi Current Single-Arduino Simulation ("Final one") / 3단계(최종): 단일 아두이노 시뮬레이션

![Stage 3 Final Wokwi Board](board.png)

- **Official Wokwi Link:** https://wokwi.com/projects/480946866927629313
- **Architecture Stage:** Stage 3 (Final) — Due to realistic fabrication and build constraints, the entire system was consolidated onto a **single Arduino Uno R3**, and all X/Y/Z axis end-stop limit switches were intentionally removed to fit the single-board pin budget.
- **Archived Official Files:**
  - `board.png` (captured Wokwi circuit diagram)
  - `sketch.ino` (untouched official Wokwi sketch snapshot)
  - `diagram.json` (complete single-Arduino circuit diagram)
  - `libraries.txt` (`LiquidCrystal I2C`)
  - `l298n.chip.json`, `l298n.chip.c`
- **Physical Firmware:** See [firmware/current/claw_machine.ino](../../firmware/current/claw_machine.ino) for the hardware-ready version derived from this sketch (with scoring enabled during `RELEASE_DOWN`/`RELEASE_UP` and startup sensor arming).
