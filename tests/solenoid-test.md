# Solenoid & Relay Validation Test / 솔레노이드·릴레이 검증 테스트 / ソレノイド検証

> **Safety:** Verify flyback diode polarity and external solenoid power supply before energizing.
> **Status:** **`[PENDING]`** physical parts arrival; do not assume zero heating before testing.

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-SOL-01** | Verify relay trigger polarity (`D13`) | Uno R3, Relay module | Toggle `D13` HIGH/LOW without solenoid load first. | Relay clicks cleanly matching `RELAY_ACTIVE_LOW` (`false` = Active HIGH, `true` = Active LOW). | — | `Not tested` | — | — |
| **TST-SOL-02** | Verify solenoid actuation & flyback suppression | Uno R3, Relay, Solenoid, ext. supply, diode | Actuate solenoid 5 cycles; monitor Arduino for resets/glitches. | Clean actuation/release; zero Arduino brownout or I2C LCD corruption. | — | `Not tested` | — | — |
| **TST-SOL-03** | **Repeated-operation reliability & thermal test (`[PENDING]`)** | Solenoid, ext. supply, thermometer, stopwatch | Repeat realistic game grab/release cycles (e.g., short ON holds with idle intervals); monitor actuation reliability and coil temperature. | Reliable grip/release across repeated games; temperature remains acceptable under actual operating conditions. | — | `Not tested` | — | — |
