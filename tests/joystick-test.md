# Joystick Validation Test / 조이스틱 검증 테스트 / ジョイスティック検証

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-JOY-01** | Verify Joystick X (`A0`) neutral & extremes | Uno R3, Joystick, USB Serial (`115200`) | Read `A0` at center, full left, full right. | Center `~512`, extremes near `0` and `1023`; stable within dead-zone `±120`. | — | `Not tested` | — | — |
| **TST-JOY-02** | Verify Joystick Y (`A1`) neutral & extremes | Uno R3, Joystick, USB Serial (`115200`) | Read `A1` at center, full up, full down. | Center `~512`, extremes near `0` and `1023`; no unintended motor command at rest. | — | `Not tested` | — | — |

## Notes
Record actual measured center offsets and update `JOY_CENTER` / `JOY_DEADZONE` in `firmware/current/claw_machine.ino` if needed.
