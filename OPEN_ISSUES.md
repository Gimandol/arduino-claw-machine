# Open Issues & Unverified Items / 미해결 과제 및 미확인 항목 / 未解決課題・未確認事項

This file tracks all technical parameters, physical verifications, and missing source artifacts that **must not be assumed or fabricated**. Update each item only when verified with measurements, datasheets, or original source files.

---

## 1. Mechanical / 기계 설계 / 機械設計
- [x] Exact overall frame dimensions (`565.00 × 627.00 × 822.50 mm`, `NFSL6-3030` frame; `2026/11/15` assembly drawing; STEP overall bbox `565.00 × 628.10 × 831.51 mm`)
- [x] Exact effective X-axis and Y-axis travel distances (`X: 335.0 mm`, `Y: ~291.0 mm` effective vs `335.0 mm` rail due to STEP end-of-travel interference — confirm Y bumper/end-stop policy)
- [x] Belt type/pitch and pulley specifications (`KSRM45-400` rails ×3, `430XL025` ×2 / `408XL025` ×1, `ATP31XL025-B-P10` ×4 / `ATP19XL025-B-P6` ×2, `DS1-30` + `MISUMI GEABP1.0-30-10-B-10` spur gears)
- [x] Z-axis winding drum (`120 糸巻`) diameter and width (`φ30.00 mm` flange OD, `φ20.00 mm` core OD, `φ6.00 mm` bore, `30.00 mm` total width, `24.00 mm` groove width, `3.00 mm` flanges; verified in STEP)
- [ ] Wire/cord (`119 ワイヤー`) material, diameter, and load rating (`φ2.00 mm` diameter confirmed in STEP; material and load rating pending physical check)
- [ ] Confirmation of `110 シャフト` cut length (`555 mm` doc vs `552.00 mm` in STEP) and fabrication method for STEP claw subparts (`フタ` ×1, `syahuto` ×1) & `05–07` tap vs through-hole nuts
- [x] Final claw/gripper mechanical design (`10–13` 3-finger linkage claw, 3D-printed in `PETG`/`ABS` recommended)
- [x] Physical mechanical coupling between solenoid and claw mechanism (`127 ソレノイド` + `10–13` linkage in assembly drawing; solenoid cable routing to avoid spool tangle still needs physical check)
- [ ] Target ball diameter, mass, surface finish, and color (must clear `φ60.00 mm` minimum hole)
- [x] Scoring-hole diameters (`φ80.00 / φ70.00 / φ60.00 mm` on `08 床板`; exact ball-passage clearance & point mapping pending ball selection)
- [x] Physical mechanical end-stop policy (`DR-010`: no separate mechanical end-stoppers on X/Y; fixed-time Z-axis `700 ms` `TEMPORARY`)
- [ ] Actual mounting positions/brackets for Arduino Uno R3, L298N ×2, relay, external power supplies, and buzzer (panel cutouts on `09 操作盤` confirmed: joystick `20×26`, buttons `2×φ13`, LCD `72×25`)

## 2. Electrical / 전기·회로 / 電気・回路
- [ ] `[PENDING]` Actual DC geared motor (`112 ギアードモーター 540` ×3; CAD internal model `540k300_2.step` = Tamiya `540K300`, `7.2 V`, `54–55 rpm`, `1.2 A` no-load) rated voltage, exact physical model number, and datasheet
- [ ] `[PENDING]` Actual `540` DC geared motor rated current (no-load & loaded)
- [ ] `[PENDING]` Actual `540` DC geared motor startup and stall current (control board upgraded to `IBT-4 ×3` per `DR-013`; verify physical stall/heat and `5 V / 5 A` SMPS OCP on bench)
- [ ] `[PENDING]` `IBT-4 ×3` (`DR-013`) pre-power-on checks: confirm `digitalWrite(HIGH)` 100% duty compatibility (5–10 s single-axis test), verify 4-pin header/terminal polarity & common `GND`, add ≥ 2 diagonal mounting screws per board, and upgrade `SMPS ↔ IBT-4 ↔ motor` wire gauge (`AWG 18–20+`)
- [x] Actual solenoid rated voltage and steady-state current (Received 2026-12-09: Takaha Kiko `CBS12400320`, `32 Ω`, **DC 12 V `0.375 A` / `4.5 W` 100% continuous duty** recommended; DC 24 V `0.75 A` / 25% duty max)
- [ ] `[PENDING]` Verify solenoid repeated-operation reliability, 12 V gripping force (`~1.80 N @ 10 mm`), push-vs-pull linkage direction, and thermal behavior under actual gameplay duty (`TST-SOL-03`)
- [ ] `[PENDING]` External motor DC PSU (`AC-DC 5 V / 5 A`, `4.2–5.9 V` adjustable, mounted `2026-12-16`): set near `5.8–5.9 V` and verify startup current margin
- [ ] `[PENDING]` External solenoid DC PSU (`ソレノイド` silver SMPS mounted `2026-12-16`): **measure output with multimeter next session to confirm `DC 12 V` (not `24 V`)** before connecting `CBS12400320`
- [ ] `[PENDING]` Arduino blue battery (`~8 V` est. per user recollection) & black DC barrel plug: confirm exact voltage and verify it feeds **DC barrel jack / `VIN` only (never `5V` pin)**
- [ ] `[PENDING]` AC 100V safety (`15 A / 30 mA` ELCB + 2-prong plug): insulate exposed SMPS `AC L/N` screw terminals and secure loose AC WAGO 221 away from low-voltage wires
- [ ] `[PENDING]` Relay module `H/L` jumper vs `claw_machine.ino` (`RELAY_ACTIVE_LOW = false`): photo shows `H` pin exposed (likely Active LOW) — verify & align before energizing solenoid
- [ ] Relay module contact rating for DC inductive load (`DC 12 V / 0.375 A`)
- [ ] Install external reverse-parallel flyback diode (`CBS12400320` confirmed bare 2-wire coil without internal diode; e.g., `1N4007`) and verify polarity on bench
- [ ] Confirm actual 1602 LCD I2C address (`HW-61` / `PCF8574T` aligned 1:1 on mini breadboard jig `2026-12-16` with `A0–A2` open → `0x27` hardware default; verify via I2C scanner)

## 3. Firmware / 펌웨어 / ファームウェア
- [ ] Verify actual TCRT5000 digital output polarity (`LOW` vs. `HIGH` on ball detection)
- [ ] Calibrate TCRT5000 potentiometer sensitivity threshold with the actual ball and ambient lighting
- [ ] Calibrate joystick center offset and dead-zone thresholds on physical hardware
- [ ] `[PENDING]` Verify X/Y/Z motor rotation direction mapping against `IN1/IN2` polarity and motor drive speed
- [ ] `[TEMPORARY → PENDING]` Experimentally determine `Z_DOWN_TIME` and `Z_UP_TIME` on physical parts/mechanism (current `700 ms` is a **TEMPORARY** placeholder, not a final spec)
- [ ] Finalize buzzer frequencies and durations for start, grab, score, and game-over events
- [ ] Verify startup sensor-arming (`scoreSensorsArmed`) behavior on real hardware
- [ ] Define and test policy when multiple scoring sensors trigger simultaneously
- [ ] Define and test behavior if a ball remains stationary inside a scoring hole
- [ ] Verify clean shutdown behavior if the 60 s timer expires while in `GRABBED`, `RELEASE_DOWN`, or `RELEASE_UP`

## 4. Missing Source Materials & Documentation / 누락된 원본 자료 / 未回収の原本資料
The following original files referenced in the project history were **not present** in the cloned repository and must be added by the team when available:
- [x] `Claw_Machine_Design_Plan_KO_JA.docx` (Archived in `docs/archive/2026-10-11/01_기계설계/`)
- [x] `Claw_Machine_Design_Plan_KO_JA_Revised.docx` (Archived in `docs/archive/2026-10-11/01_기계설계/`, along with `_MaterialSpecs` and `_PLC` revisions)
- [x] `크레인게임_제어플로우_한국어_편집본.docx` (Archived in `docs/archive/2026-10-26/05_제어플로차트_한일/`, along with JP edition and flowchart PNGs)
- [ ] `인형뽑기-제어설계-A안.pdf` (Korean original PDF still unarchived; Japanese translation & technical review `.docx` are archived in `docs/archive/2026-11-03/06_제어설계_A안_일본어/`)
- [x] School-provided aluminum material specification sheets (資料2·3·4·7 archived as photos in `docs/references/material-specs/` and summarized in `docs/references/material-specifications.md`; actual warehouse stock is checked on-site and ordered if unavailable)
- [x] School-provided bolt/nut recommended specification sheet (資料8 archived as photo in `docs/references/material-specs/shiryo8_bolts_nuts_recommended.jpg` and summarized in `docs/references/material-specifications.md`)
- [x] Original complete single-Arduino `.ino` source file (archived from Wokwi `480946866927629313` at `simulation/wokwi-current/sketch.ino`; hardware-adjusted version at `firmware/current/claw_machine.ino`)
- [x] Current single-Arduino Wokwi `diagram.json` (archived from Wokwi `480946866927629313` at `simulation/wokwi-current/diagram.json`, with board screenshots for all 3 stages)
- [x] Final CAD / 2D mechanical drawings (`hardware/mechanical-drawings/Crane_Game.STEP.zip` archived 2026-12-09 from SolidWorks 2026 STEP; 2026/11/15 assembly & 2026/5/19 part drawings documented in `docs/mechanical/`)
- [ ] Physical circuit schematic & final full-machine assembly photos (`hardware/circuit-diagrams/`; control board internal wiring photos `control_board_wiring_2026-12-16.jpg`, `driver_IBT4_relay_closeup_2026-12-16.jpg`, `lcd_1602_HW61_breadboard_2026-12-16.jpg`, `joystick_module_spacers_2026-12-16.jpg` archived `2026-12-16` in `hardware/photos/`)
- [ ] Physical bench test records (`tests/*.md` are currently `Not tested`)
