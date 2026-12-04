# LCD & Buzzer Validation Test / LCD·부저 검증 테스트 / LCD・ブザー検証

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-LCD-01** | Confirm I2C address & initialization | Uno R3, 1602 LCD + I2C (`A4/A5`) | Run I2C scanner; verify `0x27` or `0x3F`; adjust contrast pot. | Device detected; backlight ON; crisp characters (resolves historical TS-04). | — | `Not tested` | — | — |
| **TST-LCD-02** | Verify time & score display without flicker | Uno R3, 1602 LCD | Run 60 s countdown and trigger score events. | `TIME: 55 sec` and `SCORE: 000030` update cleanly with no flicker. | — | `Not tested` | — | — |
| **TST-BUZ-01** | Verify passive buzzer (`A2`) | Uno R3, Passive Buzzer | Trigger start, grab, score, and game-over events. | Distinct audible `tone()` cues without blocking game loop. | — | `Not tested` | — | — |
