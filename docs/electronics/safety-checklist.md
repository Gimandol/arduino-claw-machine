# Safety Checklist & Engineering Limitations / 안전 체크리스트 및 공학적 한계 / 安全チェックリストと制約

> **IMPORTANT:** This machine does **NOT** have a certified hardware emergency-stop (E-stop) circuit in the current design. Always keep the main external power switch/plug immediately accessible during testing.

## Pre-Power-On Electrical Safety Checklist / 통전 전 전기 안전 체크리스트 / 通電前電気安全チェック
- [ ] Arduino 5V is **NOT** connected to motor power or solenoid coil power.
- [ ] External motor power supply voltage & current capacity verified against actual DC motor specs.
- [ ] External solenoid power supply voltage & current capacity verified against actual `CBS12400320` specs (**DC 12 V / `0.375 A` continuous duty**; recommend `12 V / ≥ 1 A` supply — avoid 24 V continuous hold).
- [ ] Common ground verified between Arduino and L298N logic ground.
- [ ] `[PENDING]` L298N suitability verified against actual motor specs (rated voltage, rated current, startup/stall current, driver current rating, heat, and power supply conditions).
- [ ] `[PENDING]` Solenoid repeated-operation reliability & thermal behavior verified under actual gameplay conditions after parts arrival (do not assume zero heating before testing).
- [ ] Relay contact rating verified for DC inductive load.
- [ ] Solenoid flyback diode installed and polarity verified (`CBS12400320` confirmed bare 2-wire coil with no internal diode; e.g., `1N4007` reverse-parallel).
- [ ] High-current motor and solenoid wiring uses appropriately rated conductors (no breadboard in high-current paths).
- [ ] Continuity & short-circuit check performed with power disconnected before first energization; harness lengths verified across full X/Y/Z travel to prevent pinching or pull-out.
- [ ] Firmware turns solenoid OFF and stops all motors on boot (`setup()`) and on `GAME_OVER`.

## Mechanical Safety Checklist / 기계 안전 체크리스트 / 機械安全チェック
- [ ] Machined parts (`01–09`) deburred and dry-fit checked (tolerances, bolt clearance, and manual gantry/drum friction) **before** attaching electrical wiring.
- [ ] Physical mechanical end-stops installed for X, Y, and Z axes (mandatory because time-based Z control has no position feedback).
- [ ] Moving gantry, belts, pulleys, and Z-axis drum inspected for pinch and entanglement hazards.
- [ ] `[TEMPORARY → PENDING]` Initial Z-axis timing (`700 ms` temporary placeholder) tested under low-risk conditions (claw unloaded / power hand-ready) to determine final `Z_DOWN_TIME` and `Z_UP_TIME`.
- [ ] All fasteners (bolts/nuts) checked for tightness before powered tests.
