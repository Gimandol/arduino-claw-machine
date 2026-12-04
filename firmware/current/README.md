# Current Firmware (Single Arduino Uno R3) / 현재 펌웨어 / 現行ファームウェア

> **Status:** `claw_machine.ino` is based directly on the team's official final single-Arduino Wokwi project ([480946866927629313](https://wokwi.com/projects/480946866927629313)). The untouched Wokwi snapshot is archived at [simulation/wokwi-current/sketch.ino](../../simulation/wokwi-current/sketch.ino).

## Improvements Applied Over the Wokwi Snapshot
1. **Scoring during release sequence (`updateSensors()`):** Changed state guard from `READY || GRABBED` to `!(WAIT_START || GAME_OVER)` so a ball falling into a scoring hole during the 1.4 s `RELEASE_DOWN` / `RELEASE_UP` sequence is still counted.
2. **Startup sensor arming (`scoreSensorsArmed`):** Prevents false scoring on game start if a sensor is already active when `startGame()` runs.
3. **Reduced LCD flicker:** Pads fixed-width lines (`16` chars) directly instead of clearing with spaces before printing.

## Dependencies / 필요 라이브러리 / 必要ライブラリ
- `Wire` (built-in)
- `LiquidCrystal_I2C`

## Pre-Upload Checklist / 업로드 전 확인 항목
1. Confirm LCD I2C address (`0x27` vs `0x3F`).
2. Confirm `SENSOR_ACTIVE_STATE` (`LOW` vs `HIGH`) on actual TCRT5000 modules.
3. Confirm `RELAY_ACTIVE_LOW` (`false` vs `true`) on actual relay module.
4. Calibrate `Z_DOWN_TIME` and `Z_UP_TIME` (`700 ms` is an uncalibrated placeholder).
5. Verify X/Y/Z motor directions and physical mechanical end-stops before full-power operation (all axis limit switches were intentionally removed to fit a single Arduino Uno R3).
