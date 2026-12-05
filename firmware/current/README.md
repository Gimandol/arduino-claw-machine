# Current Firmware (Single Arduino Uno R3) / 현재 펌웨어 / 現行ファームウェア

> **Status:** `claw_machine.ino` is based directly on the team's official final single-Arduino Wokwi project ([480946866927629313](https://wokwi.com/projects/480946866927629313)). The untouched Wokwi snapshot is archived at [simulation/wokwi-current/sketch.ino](../../simulation/wokwi-current/sketch.ino).
> **Verification Scope:** Logic has been verified in Wokwi simulation only; **physical hardware validation has NOT yet been performed.**

## 2026-12-05 Design Alignment
- **[CONFIRMED] X/Y Direct Joystick Drive:** `updateJoystick()` drives X/Y motors directly forward/reverse from analog joystick inputs (`A0`/`A1`) and stops on neutral (`350–670`). No virtual coordinates, software distance calculation, auto-centering, or auto-homing are implemented; travel limits rely on physical mechanical stoppers.
- **[CONFIRMED] Z-Axis Fixed-Time Control:** `Z_DOWN_TIME` and `Z_UP_TIME` are managed as top-level constants in `claw_machine.ino` for easy adjustment.
- **[TEMPORARY] `700 ms` Z-Axis Values:** The current `700 ms` setting for `Z_DOWN_TIME` and `Z_UP_TIME` is an uncalibrated placeholder, **NOT** a verified final specification.
- **[PENDING] Hardware Validations:** Actual DC motor specs & L298N suitability, experimental Z-axis down/up times, and solenoid repeated-operation reliability & heating must be verified after receiving parts and assembling the machine.

## Improvements Applied Over the Wokwi Snapshot
1. **Scoring during release sequence (`updateSensors()`):** Changed state guard from `READY || GRABBED` to `!(WAIT_START || GAME_OVER)` so a ball falling into a scoring hole during the `RELEASE_DOWN` / `RELEASE_UP` sequence is still counted.
2. **Startup sensor arming (`scoreSensorsArmed`):** Prevents false scoring on game start if a sensor is already active when `startGame()` runs.
3. **Reduced LCD flicker:** Pads fixed-width lines (`16` chars) directly instead of clearing with spaces before printing.
4. **Glitch-free joystick output (`updateJoystick()`):** Uses explicit `if / else if / else` per axis so L298N `IN1–IN4` do not receive microsecond `LOW` glitches on every `loop()` cycle while the joystick is held.

## Dependencies / 필요 라이브러리 / 必要ライブラリ
- `Wire` (built-in)
- `LiquidCrystal_I2C`

## Pre-Upload Checklist / 업로드 전 확인 항목
1. Confirm LCD I2C address (`0x27` vs `0x3F`).
2. Confirm `SENSOR_ACTIVE_STATE` (`LOW` vs `HIGH`) on actual TCRT5000 modules.
3. Confirm `RELAY_ACTIVE_LOW` (`false` vs `true`) on actual relay module.
4. **[TEMPORARY → PENDING]** Determine `Z_DOWN_TIME` and `Z_UP_TIME` experimentally on physical hardware (`700 ms` is a temporary placeholder, not a final spec).
5. Verify X/Y/Z motor directions and physical mechanical end-stops before full-power operation (all axis limit switches were intentionally removed to fit a single Arduino Uno R3).
