# All-in-One Bench Test Sketch (`bench_test.ino`)

Safety-first, Serial-Monitor-controlled **all-in-one bench verification sketch** (`9600 baud`) for the single Arduino Uno R3 pinout ([docs/electronics/arduino-pin-map.md](../../docs/electronics/arduino-pin-map.md)), created on `2026-12-15`.

It complements the three standalone `115200 baud` module-specific sketches (`lcd-test/`, `sensor-test/`, `actuator-test/`) by letting you verify I2C/LCD, live Joystick/Button/`TCRT5000` inputs, buzzer, relay polarity (`h`/`l`/`t` + 5x pulse), and X/Y/Z motor bursts from a single menu.

## Serial Commands (`9600 baud`, Newline or No line ending)

| Key | Action | Pin(s) / Target |
|---|---|---|
| `0` / `s` | **ALL STOP** (motors OFF, relay OFF, buzzer OFF, monitor OFF) | All outputs |
| `1` | I2C bus scanner (`0x27` / `0x3F`) + 1602 LCD test (`TST-LCD-01`) | `A4` (`SDA`), `A5` (`SCL`) |
| `2` | Toggle Live Input/Sensor Monitor (Joystick min-max, `START`/`GRAB`, `TCRT5000`) | `A0`/`A1`, `D2`/`D3`, `D4–D6` |
| `3` | Passive buzzer 4-tone test (`TST-BUZ-01`) | `A2` |
| `h` / `l` | Raw `D13` pin `HIGH` / `LOW` test (identify relay trigger logic) | `D13` |
| `t` | Toggle `RELAY_ACTIVE_LOW` flag (`false` = Active HIGH, `true` = Active LOW) | `D13` |
| `p` | Solenoid 5x pulse test (`500 ms ON / 1000 ms OFF`, abortable with `0`) | `D13` (`CBS12400320`) |
| `x` / `X` | X-axis Forward / Backward safe burst (`1000 ms` auto-stop, `80 ms` dead-time) | `D7` / `D8` (`IBT-4 #1`, `DR-013`) |
| `y` / `Y` | Y-axis Forward / Backward safe burst (`1000 ms` auto-stop, `80 ms` dead-time) | `D9` / `D10` (`IBT-4 #2`, `DR-013`) |
| `z` / `Z` | Z-axis Down / Up safe burst (`700 ms` auto-stop, `80 ms` dead-time) | `D11` / `D12` (`IBT-4 #3`, `DR-013`) |
| `m` / `?` | Print command menu | — |

## Safety Rules
- **NEVER** power DC motors or the `CBS12400320` solenoid from the Arduino `5V` pin (and verify `~8 V` battery connects only to DC jack/`VIN`, never `5V`).
- Always connect **Common GND** between Arduino, `IBT-4` #1–#3 logic `GND`, and relay `DC-`.
- Insulate exposed SMPS `AC 100V` terminals, confirm `ソレノイド` SMPS is `DC 12 V` (not `24 V`), align relay `H/L` jumper (`h`/`l`/`t`), and verify `IBT-4` `digitalWrite(HIGH)` continuous drive during `x/X/y/Y/z/Z` bursts.
- Install an external reverse-parallel flyback diode (e.g., `1N4007`) across `CBS12400320` before applying `DC 12 V`.
- Motor bursts auto-stop after `1000 ms` (X/Y) or `700 ms` (Z), and sending `0` aborts any test immediately.
