# Motor & L298N Validation Test / 모터·드라이버 검증 테스트 / モータ検証

> **Safety:** External DC motor supply only. Verify common GND and keep power switch within reach.
> **Status:** All tests below are **`[PENDING]`** until actual DC geared motors, mechanical drawings, and parts are received.

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-MOT-01** | X-axis direction & speed (`D7/D8`, L298N #1 Ch A) | Uno R3, L298N #1, X motor, ext. supply | Move joystick left/right in `READY`; release to neutral. | Actual direction matches joystick; speed acceptable; stops immediately at neutral and mechanical stoppers. | — | `Not tested` | — | — |
| **TST-MOT-02** | Y-axis direction & speed (`D9/D10`, L298N #1 Ch B) | Uno R3, L298N #1, Y motor, ext. supply | Move joystick up/down in `READY`; release to neutral. | Actual direction matches joystick; speed acceptable; stops immediately at neutral and mechanical stoppers. | — | `Not tested` | — | — |
| **TST-MOT-03** | Z-axis down/up direction & experimental timing (`D11/D12`, L298N #2 Ch A) | Uno R3, L298N #2, Z motor, mechanical stops | Run Z cycle starting from conservative duration (`700 ms` is **`[TEMPORARY]`**); observe transition shock and measure stroke. | Safe travel without overtravel; experimentally determine final `Z_DOWN_TIME` & `Z_UP_TIME`. | — | `Not tested` | — | — |
| **TST-MOT-04** | L298N suitability & power stability (rated/startup/stall current, heat, PSU) | Multimeter/clamp meter, thermometer, motor datasheet | Measure motor rated voltage, rated current, startup & stall current; run X+Y under load; check L298N heatsink temp & PSU voltage stability. | Within L298N continuous/peak current & thermal limits; no brownout reset. | — | `Not tested` | — | — |
