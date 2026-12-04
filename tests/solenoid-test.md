# Solenoid & Relay Validation Test / 솔레노이드·릴레이 검증 테스트 / ソレノイド検証

> **Safety:** Verify flyback diode polarity and external solenoid power supply before energizing.

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-SOL-01** | Verify relay trigger polarity (`D13`) | Uno R3, Relay module | Toggle `D13` HIGH/LOW without solenoid load first. | Relay clicks cleanly on `RELAY_ON_STATE` and releases on `RELAY_OFF_STATE`. | — | `Not tested` | — | — |
| **TST-SOL-02** | Verify solenoid actuation & flyback suppression | Uno R3, Relay, Solenoid, ext. supply, diode | Actuate solenoid 5 cycles; monitor Arduino for resets/glitches. | Clean actuation/release; zero Arduino brownout or I2C LCD corruption. | — | `Not tested` | — | — |
| **TST-SOL-03** | **Continuous-duty thermal test (`GRABBED`)** | Solenoid, ext. supply, thermometer, stopwatch | Energize solenoid continuously for 30–60 s (max single game duration); monitor coil temperature. | Temperature remains within safe rated limits (if overheating occurs, revise duty/hardware). | — | `Not tested` | — | — |
