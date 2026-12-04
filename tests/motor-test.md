# Motor & L298N Validation Test / 모터·드라이버 검증 테스트 / モータ検証

> **Safety:** External DC motor supply only. Verify common GND and keep power switch within reach.

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-MOT-01** | X-axis forward/reverse (`D7/D8`, L298N #1 Ch A) | Uno R3, L298N #1, X motor, ext. supply | Move joystick left/right in `READY`. | Smooth movement matching expected direction; stops cleanly at neutral. | — | `Not tested` | — | — |
| **TST-MOT-02** | Y-axis forward/reverse (`D9/D10`, L298N #1 Ch B) | Uno R3, L298N #1, Y motor, ext. supply | Move joystick up/down in `READY`. | Smooth movement matching expected direction; stops cleanly at neutral. | — | `Not tested` | — | — |
| **TST-MOT-03** | Z-axis down/up & timing calibration (`D11/D12`, L298N #2 Ch A) | Uno R3, L298N #2, Z motor, mechanical stops | Run low-risk Z cycle starting from conservative duration; measure travel. | Safe travel without overtravel; record calibrated `Z_DOWN_TIME` & `Z_UP_TIME`. | — | `Not tested` | — | — |
| **TST-MOT-04** | Simultaneous X+Y load, startup current & L298N temperature | Multimeter/clamp meter, thermometer | Run X and Y together for 60 s; measure current draw and L298N heatsink temp. | Current within driver & PSU ratings; no thermal shutdown or brownout reset. | — | `Not tested` | — | — |
