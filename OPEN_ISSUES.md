# Open Issues & Unverified Items / 미해결 과제 및 미확인 항목 / 未解決課題・未確認事項

This file tracks all technical parameters, physical verifications, and missing source artifacts that **must not be assumed or fabricated**. Update each item only when verified with measurements, datasheets, or original source files.

---

## 1. Mechanical / 기계 설계 / 機械設計
- [ ] Exact overall frame dimensions (W × D × H)
- [ ] Exact X-axis and Y-axis travel distances
- [ ] Belt type/pitch and pulley specifications (or alternative linear drive mechanism)
- [ ] Z-axis winding drum diameter and width
- [ ] Wire/cord material, diameter, and load rating
- [ ] Final claw/gripper mechanical design
- [ ] Physical mechanical coupling between solenoid and claw mechanism
- [ ] Target ball diameter, mass, surface finish, and color
- [ ] Scoring-hole diameters and ball-passage clearances (3 holes)
- [ ] Physical mechanical end-stop locations for X, Y, and Z axes
- [ ] Actual mounting dimensions for motors, L298N boards, relay, Arduino, LCD, and TCRT5000 brackets

## 2. Electrical / 전기·회로 / 電気・回路
- [ ] `[PENDING]` Actual DC geared motor rated voltage (X, Y, Z)
- [ ] `[PENDING]` Actual DC geared motor rated current (no-load & loaded)
- [ ] `[PENDING]` Actual DC geared motor startup and stall current (compare against L298N continuous/peak current limits)
- [ ] `[PENDING]` L298N ENA/ENB jumper configuration (fixed speed vs. PWM), thermal dissipation under motor load, and overall L298N suitability (do not assume L298N is sufficient before checking actual motor specs)
- [ ] `[PENDING]` Actual solenoid rated voltage and steady-state current
- [ ] `[PENDING]` Verify solenoid repeated-operation reliability and thermal behavior under actual gameplay duty after parts arrival (do not assume zero heating before physical testing)
- [ ] `[PENDING]` External motor DC power supply voltage and current capacity (power supply conditions)
- [ ] External solenoid DC power supply voltage and current capacity (and whether supplies can be shared or must remain isolated)
- [ ] Relay module contact rating for DC inductive load
- [ ] Verify whether relay module/solenoid includes a flyback diode; if not, size and install an external flyback diode with verified polarity
- [ ] Confirm actual 1602 LCD I2C address (`0x27` default confirmed for selected KKHMF / PCF8574T module; verify via I2C scanner once assembled on physical hardware)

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
- [ ] Final CAD / 2D mechanical drawings (`hardware/mechanical-drawings/`)
- [ ] Physical circuit schematic & wiring photos (`hardware/circuit-diagrams/`, `hardware/photos/`)
- [ ] Physical bench test records (`tests/*.md` are currently `Not tested`)
