# TCRT5000 Sensor Validation Test / 센서 검증 테스트 / センサ検証

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-SEN-01** | Verify TCRT5000 #1 (`D4`), #2 (`D5`), #3 (`D6`) polarity | Uno R3, 3x TCRT5000, target ball | Pass ball 1–25 mm in front of each sensor; log digital `0/1`. | Consistent state change on detection; record `LOW` vs `HIGH` polarity. | — | `Not tested` | — | — |
| **TST-SEN-02** | Verify startup arming (`scoreSensorsArmed`) | Uno R3, 3x TCRT5000, ball | Block sensor #1 BEFORE pressing `START`, then remove ball, then drop ball. | No false score on `START`; arms only after all 3 sensors clear; adds +10 on subsequent drop. | — | `Not tested` | — | — |
| **TST-SEN-03** | Verify single-count & re-arm | Uno R3, 3x TCRT5000, ball | Hold ball in front of sensor for 3 s, remove, then pass again. | Adds points exactly once per entry; re-arms after ball exits. | — | `Not tested` | — | — |
| **TST-SEN-04** | Ball color/surface & ambient light margin | Uno R3, TCRT5000 + opaque cover, room lights | Test with actual game ball colors under bright and dim lighting; adjust pot. | Reliable detection within hole clearance without ambient false triggers. | — | `Not tested` | — | — |
