# Safety Checklist & Engineering Limitations / 안전 체크리스트 및 공학적 한계 / 安全チェックリストと制約

> **IMPORTANT:** Although a **`15 A / 30 mA` Earth-Leakage Circuit Breaker (ELCB)** is mounted on the AC 100V input (`2026-12-16`), this machine still does **NOT** have a certified industrial emergency-stop (E-stop) pushbutton circuit. Always keep the breaker and AC wall plug immediately accessible during testing.

## Pre-Power-On Electrical Safety Checklist / 통전 전 전기 안전 체크리스트 / 通電前電気安全チェック
- [ ] **AC 100V Insulation:** Insulate exposed SMPS `AC L/N` screw terminals and physically separate/secure the loose AC WAGO 221 from low-voltage jumper wires (Japanese 2-prong AC plug has no `FG` ground).
- [ ] **Arduino Battery (`~8 V` est.):** Confirm exact voltage/type and verify it connects **strictly** to the Arduino DC barrel jack / `VIN` (`7–12 V`) and **NEVER** to the `5V` pin (and do not connect `5V` pin + USB simultaneously).
- [ ] Arduino `5V` is **NOT** connected to motor power or solenoid coil power.
- [ ] **Motor SMPS (`AC-DC 5 V / 5 A`, `4.2–5.9 V`) & `IBT-4 ×3` (`DR-013`):** Verify terminal/4-pin header polarity, set voltage near `5.8–5.9 V`, bench-test 1 axis with `digitalWrite(HIGH)` (5–10 s) for 100% duty compatibility, mount each `IBT-4` with ≥ 2 diagonal screws, and upgrade `SMPS ↔ IBT-4 ↔ motor` conductors (`AWG 18–20+`).
- [ ] **Solenoid SMPS (`ソレノイド`):** Measure output with multimeter before connecting `CBS12400320` to confirm **`DC 12 V`** (**NOT `24 V`** — `24 V` risks overheating in continuous `GRABBED` hold).
- [ ] Common ground verified between Arduino `GND`, `IBT-4` #1–#3 logic `GND`, and relay `DC-`.
- [ ] **Relay `H/L` Jumper vs Firmware:** Align red relay `H/L` jumper (2026-12-16 photo shows `H` pin exposed → likely Active LOW) with `RELAY_ACTIVE_LOW` in `claw_machine.ino` before energizing solenoid; keep solenoid SMPS OFF during USB sketch upload (`D13` bootloader blink).
- [ ] `[PENDING]` Solenoid repeated-operation reliability & thermal behavior verified under actual gameplay conditions (`TST-SOL-03`).
- [ ] Relay contact rating verified for DC inductive load (`DC 12 V / 0.375 A`).
- [ ] Solenoid flyback diode installed and polarity verified (`CBS12400320` confirmed bare 2-wire coil with no internal diode; e.g., `1N4007` reverse-parallel).
- [ ] High-current motor and solenoid wiring uses appropriately rated conductors (no breadboard in high-current paths; secure `Screw Shield 1.0` connections).
- [ ] Continuity & short-circuit check performed with power disconnected (`ELCB OFF`) before first energization; harness lengths verified across full X/Y/Z travel to prevent pinching or pull-out.
- [ ] Firmware turns solenoid OFF and stops all motors on boot (`setup()`) and on `GAME_OVER`.

## Mechanical Safety Checklist / 기계 안전 체크리스트 / 機械安全チェック
- [ ] Machined parts (`01–09`) deburred and dry-fit checked (tolerances, bolt clearance, and manual gantry/drum friction) **before** attaching electrical wiring.
- [ ] Physical mechanical end-stops installed for X, Y, and Z axes (mandatory because time-based Z control has no position feedback).
- [ ] Moving gantry, belts, pulleys, and Z-axis drum inspected for pinch and entanglement hazards.
- [ ] `[TEMPORARY → PENDING]` Initial Z-axis timing (`700 ms` temporary placeholder) tested under low-risk conditions (claw unloaded / power hand-ready) to determine final `Z_DOWN_TIME` and `Z_UP_TIME`.
- [ ] All fasteners (bolts/nuts) checked for tightness before powered tests.
