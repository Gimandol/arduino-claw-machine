# Full System Integration Test / 통합 시스템 검증 테스트 / 統合システム検証

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-INT-01** | Full game start & `READY` control | Assembled machine | Press `START`; move X/Y with joystick. | Timer starts at 60 s, score resets to 0, X/Y responsive, sensors arm when clear. | — | `Not tested` | — | — |
| **TST-INT-02** | `GRABBED` continuous solenoid + X/Y transport | Assembled machine | Press `GRAB/RELEASE` once; move X/Y for 10 s. | Solenoid remains continuously ON during X/Y movement. | — | `Not tested` | — | — |
| **TST-INT-03** | `RELEASE_DOWN` → `RELEASE_UP` → `READY` | Assembled machine | Press `GRAB/RELEASE` second time; attempt extra presses during Z motion. | Solenoid OFF, Z descends & ascends by calibrated time, extra inputs ignored, returns to `READY`. | — | `Not tested` | — | — |
| **TST-INT-04** | Scoring during gameplay | Assembled machine, target balls | Drop balls through holes 1, 2, 3. | Adds +10, +20, +30 once each; buzzer sounds; LCD updates cleanly. | — | `Not tested` | — | — |
| **TST-INT-05** | Timer expiration mid-`GRABBED` / mid-`RELEASE` | Assembled machine | Allow 60 s timer to expire while solenoid is ON or Z is moving. | Immediate `GAME_OVER`: all motors stop, solenoid turns OFF, final score displayed. | — | `Not tested` | — | — |
