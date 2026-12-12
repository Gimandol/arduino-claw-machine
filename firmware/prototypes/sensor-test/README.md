# TCRT5000 Sensor Bench Test Prototype (`tcrt5000_test.ino`)

Standalone polarity and sensitivity-threshold calibration sketch for the three `TCRT5000` reflective IR scoring sensors on the single Arduino Uno R3 pinout.

## Covered Tests
- `TST-SEN-01`: Verify `SENSOR_1` (`D4`), `SENSOR_2` (`D5`), `SENSOR_3` (`D6`) digital output polarity (`LOW` vs `HIGH`)
- `TST-SEN-02` ~ `TST-SEN-04`: Check idle stability, ambient light margin, and potentiometer threshold with the actual target ball

## Wiring
| Arduino Pin | Sensor | Score Hole |
|---|---|---|
| `D4` | `TCRT5000 #1` `OUT` | 10 pts (`φ80 mm`) |
| `D5` | `TCRT5000 #2` `OUT` | 20 pts (`φ70 mm`) |
| `D6` | `TCRT5000 #3` `OUT` | 30 pts (`φ60 mm`) |
