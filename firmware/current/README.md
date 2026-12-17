# Current Firmware (Single Arduino Uno R3) / 현재 펌웨어 / 現行ファームウェア

> **Status:** `claw_machine.ino` is based directly on the team's official final single-Arduino Wokwi project ([480946866927629313](https://wokwi.com/projects/480946866927629313)). The untouched Wokwi snapshot is archived at [simulation/wokwi-current/sketch.ino](../../simulation/wokwi-current/sketch.ino).
> **Verification Scope:** Logic has been verified in Wokwi simulation only; **physical hardware validation has NOT yet been performed.**

## 2026-12-05 Design Alignment
- **[CONFIRMED] X/Y Direct Joystick Drive:** `updateJoystick()` drives X/Y motors directly forward/reverse from analog joystick inputs (`A0`/`A1`) and stops on neutral (`350–670`). No virtual coordinates, software distance calculation, auto-centering, auto-homing, or separate mechanical stoppers are used.
- **[CONFIRMED] Z-Axis Fixed-Time Control:** `Z_DOWN_TIME` and `Z_UP_TIME` are managed as top-level constants in `claw_machine.ino` for easy adjustment.
- **[TEMPORARY] `700 ms` Z-Axis Values:** The current `700 ms` setting for `Z_DOWN_TIME` and `Z_UP_TIME` is an uncalibrated placeholder, **NOT** a verified final specification.
- **[PENDING] Hardware Validations:** Actual DC motor specs & L298N suitability, experimental Z-axis down/up times, and solenoid repeated-operation reliability & heating must be verified after receiving parts and assembling the machine.

## Improvements Applied Over the Wokwi Snapshot
1. **Scoring during release sequence (`updateSensors()`):** Changed state guard from `READY || GRABBED` to `!(WAIT_START || GAME_OVER)` so a ball falling into a scoring hole during the `RELEASE_DOWN` / `RELEASE_UP` sequence is still counted.
2. **Startup sensor arming (`scoreSensorsArmed`):** Prevents false scoring on game start if a sensor is already active when `startGame()` runs.
3. **Reduced LCD flicker:** Pads fixed-width lines (`16` chars) directly instead of clearing with spaces before printing.
4. **Glitch-free joystick output (`updateJoystick()`):** Uses explicit `if / else if / else` per axis so L298N `IN1–IN4` do not receive microsecond `LOW` glitches on every `loop()` cycle while the joystick is held.

## 2026-12-09 L298N Protection & CAD Alignment (`DR-012`) → 2026-12-16 `IBT-4 ×3` Upgrade (`DR-013`)
- **[CONFIRMED] X/Y 1-Axis Priority & Reversal Dead-Time:** `updateJoystick()` drives only the larger-deflection X/Y axis on diagonal input (`xMag >= yMag`) and enforces a non-blocking `80 ms` dead-time (`MOTOR_REVERSE_DEADTIME`) on direction reversal to suppress inrush current and heating under `540K300` load.
- **[CONFIRMED] `IBT-4 ×3` Hardware Upgrade (`2026-12-16`, `DR-013`):** The physical control board upgraded from `L298N ×2` (Z-axis Ch A+B parallel) to **3× `IBT-4` MOSFET H-bridge drivers** (1 per axis: `D7/D8`, `D9/D10`, `D11/D12`), retaining the 1-axis priority and `80 ms` dead-time protections. Before full operation, verify `IBT-4` `digitalWrite(HIGH)` 100% duty compatibility and align `RELAY_ACTIVE_LOW` with the red relay module's `H/L` jumper.
- **Z-Axis CAD Speed Reference:** `540K300` (`54–55 rpm`, `φ20 mm` drum) yields `~56.5 mm/s` (`700 ms ≈ 40 mm`, still `[TEMPORARY]` until hardware calibration).

## 2026-12-17 Mario-Style Buzzer Melodies (Non-Blocking, `DR-014`)
- **5-Event Super Mario-Style Melodies (`BUZZER_PIN = A2`):**
  - `GAME START`: Overworld Intro (`E5-E5-休-E5-休-C5-E5-G5`, NES tempo `~1.65 s`)
  - `SENSOR_1` (`D4`, +10 pts, Low): Coin (`B5 988 Hz / 100 ms` → `E6 1319 Hz / 400 ms`, `550 ms`)
  - `SENSOR_2` (`D5`, +20 pts, Mid): Fanfare (`C5 523` → `E5 659` → `G5 784` / `90 ms` each → `C6 1047 Hz / 350 ms`, `682 ms`)
  - `SENSOR_3` (`D6`, +30 pts, High): 1UP (`E6 1319` → `G6 1568` → `E7 2637` → `C7 2093` → `D7 2349` → `G7 3136 Hz`, `125 ms` each, `822 ms`)
  - `GAME OVER`: Mario Game Over Jingle (`C5→G4→E4 · A4-B4-A4 · G#4-A#4-G#4 · G4-F#4-G4`, NES tempo `~3.73 s`)
- **Non-Blocking Implementation (`updateBuzzer()`):** Uses `millis()` with `duration * 1.1` inter-note spacing (`duration * 11 / 10`) instead of `delay()`, ensuring `updateZAxis()`, `updateJoystick()`, `updateGameTimer()`, and `updateSensors()` remain unblocked during playback.

## Dependencies / 필요 라이브러리 / 必要ライブラリ
- `Wire` (built-in)
- `LiquidCrystal_I2C`

## Pre-Upload Checklist / 업로드 전 확인 항목
1. Confirm LCD I2C address (`0x27` vs `0x3F`).
2. Confirm `SENSOR_ACTIVE_STATE` (`LOW` vs `HIGH`) on actual TCRT5000 modules.
3. Confirm `RELAY_ACTIVE_LOW` (`false` vs `true`) on actual relay module.
4. **[TEMPORARY → PENDING]** Determine `Z_DOWN_TIME` and `Z_UP_TIME` experimentally on physical hardware (`700 ms` is a temporary placeholder, not a final spec).
5. Verify X/Y/Z motor directions and frame boundary behavior before full-power operation (all axis limit switches and separate mechanical stoppers are absent in the current design).
