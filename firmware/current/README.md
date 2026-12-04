# Current Firmware (Single Arduino Uno R3) / 현재 펌웨어 / 現行ファームウェア

> **Status:** `claw_machine.ino` is a **reconstructed implementation** built from the verified Phase 5+ specification (pin map, state machine, continuous solenoid `GRABBED` logic, timed Z-axis sequence, and `scoreSensorsArmed` startup protection). Replace or update with the team's original single-board `.ino` if an earlier copy exists locally.

## Dependencies / 필요 라이브러리 / 必要ライブラリ
- `Wire` (built-in)
- `LiquidCrystal_I2C`

## Pre-Upload Checklist / 업로드 전 확인 항목
1. Confirm LCD I2C address (`0x27` vs `0x3F`).
2. Confirm `SENSOR_ACTIVE_STATE` (`LOW` vs `HIGH`) on actual TCRT5000 modules.
3. Confirm `RELAY_ON_STATE` (`HIGH` vs `LOW`) on actual relay module.
4. Calibrate `Z_DOWN_TIME` and `Z_UP_TIME` (`700 ms` is an uncalibrated placeholder).
5. Verify X/Y/Z motor directions and mechanical end-stops before full-power operation.
