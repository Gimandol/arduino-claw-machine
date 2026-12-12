# Single-Arduino Actuator Bench Test (`actuator_bench_test.ino`)

Safety-first, Serial-Monitor-controlled short-pulse bench test for the **current single Arduino Uno R3 pinout** (`docs/electronics/arduino-pin-map.md`).
Unlike the legacy 2-board `firmware/prototypes/output-test/output_test.ino`, every pin matches `firmware/current/claw_machine.ino`.

## Covered Tests
- `TST-MOT-01`: X-axis direction & L298N #1 Ch A (`D7` / `D8`)
- `TST-MOT-02`: Y-axis direction & L298N #1 Ch B (`D9` / `D10`)
- `TST-MOT-03`: Z-axis direction & L298N #2 parallel (`D11` / `D12`)
- `TST-SOL-01` & `TST-SOL-02`: Relay polarity & `CBS12400320` solenoid actuation (`D13`)

## Safety Features
- All motor pins `LOW` and solenoid relay `OFF` immediately on boot (`setup()`).
- Enforces `80 ms` direction-reversal dead-time (`DR-012`) before energizing any motor direction.
- Uses short auto-stopping pulses (`500 ms` motor jog, `1000 ms` solenoid pulse) to prevent overtravel during initial hardware bring-up.
- Press `0` or `SPACE` in Serial Monitor (`115200 baud`) for immediate **ALL-STOP**.

## Serial Commands (`115200 baud`)
| Key | Action | Pin(s) |
|---|---|---|
| `1` / `2` | X-axis Forward / Backward (`500 ms`) | `D7` / `D8` |
| `3` / `4` | Y-axis Forward / Backward (`500 ms`) | `D9` / `D10` |
| `5` / `6` | Z-axis Down / Up (`500 ms`) | `D11` / `D12` |
| `s` | Solenoid relay ON (`1000 ms`) | `D13` |
| `b` | Passive buzzer test beep | `A2` |
| `0` / `SPACE` | Immediate ALL-STOP | All outputs OFF |
| `?` | Print command menu | — |
