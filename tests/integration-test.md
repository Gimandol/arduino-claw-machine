# Full System Integration Test / 통합 시스템 검증 테스트 / 統合システム検証

> **Post-Assembly Verification Scope (`[PENDING]`):** Must verify (1) actual motor direction, (2) motor drive speed, (3) Z-axis down/up time, (4) solenoid repeated-operation reliability & heating, (5) TCRT5000 sensor detection accuracy, and (6) power supply stability.

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-INT-01** | Full game start, direct X/Y control & mechanical stoppers | Assembled machine | Press `START`; move X/Y to mechanical stoppers and release joystick. | Timer starts at 60 s, score resets to 0, X/Y direction/speed correct, motors stop on release (no auto-homing), sensors arm when clear. | — | `Not tested` | — | — |
| **TST-INT-02** | `GRABBED` solenoid hold + X/Y transport | Assembled machine | Press `GRAB/RELEASE` once; move X/Y to drop zone. | Solenoid holds cleanly during X/Y movement without power brownout. | — | `Not tested` | — | — |
| **TST-INT-03** | `RELEASE_DOWN` → `RELEASE_UP` → `READY` | Assembled machine | Press `GRAB/RELEASE` second time; attempt extra presses during Z motion. | Solenoid OFF, Z descends & ascends by experimentally determined `Z_DOWN_TIME`/`Z_UP_TIME`, extra inputs ignored, returns to `READY`. | — | `Not tested` | — | — |
| **TST-INT-04** | Scoring during gameplay & release | Assembled machine, target balls | Drop balls through holes 1, 2, 3 (including during `RELEASE_DOWN`/`RELEASE_UP`). | Accurate TCRT5000 detection (+10, +20, +30 once each); buzzer sounds; LCD updates cleanly. | — | `Not tested` | — | — |
| **TST-INT-05** | Timer expiration mid-`GRABBED` / mid-`RELEASE` & repeated-cycle power stability | Assembled machine | Allow 60 s timer to expire while solenoid is ON or Z is moving; run multiple consecutive games. | Immediate `GAME_OVER`: all motors stop, solenoid OFF, stable power & acceptable solenoid temperature across cycles. | — | `Not tested` | — | — |
