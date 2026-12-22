# Changelog / 변경 이력 / 変更履歴

All notable design revisions and repository updates are recorded chronologically below.
Exact dates are stated only where verified; historical stages use approximate periods.

---

## [Unreleased] – 2026-12-23 (Arduino Uno R3 Firmware Compile CI)
- Added GitHub Actions workflow `.github/workflows/firmware-ci.yml` using `arduino-cli` (`arduino:avr:uno`, `LiquidCrystal I2C`) to automatically compile-verify all 5 active single-Arduino Uno R3 sketches on `push` / `pull_request` (when `firmware/**` or the workflow changes) and via manual `workflow_dispatch`:
  - `firmware/current/claw_machine.ino`
  - `firmware/prototypes/bench_test/bench_test.ino`
  - `firmware/prototypes/lcd-test/lcd_i2c_test.ino`
  - `firmware/prototypes/sensor-test/tcrt5000_test.ino`
  - `firmware/prototypes/actuator-test/actuator_bench_test.ino`
- Added the `Firmware CI` status badge to `README.md`.

## [Unreleased] – 2026-12-21 (Main Frame & Gantry Structural Assembly Progress)
- Archived main aluminum frame & X/Y gantry structural assembly photo as `hardware/photos/frame_gantry_assembly_2026-12-21.jpg` and updated `hardware/README.md`, `docs/references/source-inventory.md`, `docs/development-history/timeline.md` (Phase 12), `OPEN_ISSUES.md`, and `README.md`:
  - **Assembled:** `NFSL6-3030` main frame & corner brackets (`HBLFSN6`), `KSRM45-400` linear rails ×3, `01–09` machined aluminum parts (`01 PBT台`, `02 板1` bridge, `04 板2` carriage, `05`/`07` motor mounts, `06` + `116` bearing holder, `08 床板` with `φ80/70/60` holes & 5/4/3 PCD bolts, and `09 操作盤` panel).
  - **Pending:** X/Y drivetrain (`PBT10` ×4, shafts, pulleys, `XL` timing belts, spur gears), 3× `540K300` motors, Z-axis drum/wire/solenoid/3D-printed claw (`10–13`), and electrical/UI/sensor integration.
- Added on-site mechanical-electrical integration check items in `docs/mechanical/fabrication-notes.md` and `OPEN_ISSUES.md`: manual rail parallelism/Y-end clearance, physical separation between balls dropping through `08 床板` and the MDF control board, PCD bolt vs claw/`TCRT5000` (`1–25 mm`) clearance, and `09 操作盤` rear `NFSL6-3030` clearance (~30–35 mm mini-breadboard overhang on `1602 LCD + HW-61`), aluminum-plate insulation (LCD front 16-pin / joystick 5-pin), and vibration retention.
- Synchronized Obsidian vault project notes (`G:\내 드라이브\Obsidian_Vault\20_学業\04_설계_재료_관리\기계설계제작_인형뽑기\*.md`) and archived the assembly photo in `assets/`.

## [Unreleased] – 2026-12-17 (Non-Blocking Super Mario-Style Buzzer Melodies `DR-014`)
- Replaced single tones on `GAME START`, `SENSOR_1/2/3`, and `GAME OVER` in `firmware/current/claw_machine.ino` with a `millis()`-based non-blocking melody sequencer (`updateBuzzer()`, `startMelody()`, `stopMelody()`) on `BUZZER_PIN = A2` with `duration * 1.1` (`duration * 11 / 10`) inter-note spacing:
  - `GAME START`: Mario Overworld Intro (`E5-E5-休-E5-休-C5-E5-G5`, NES tempo `~1.65 s`)
  - `SENSOR_1` (`D4`, +10 pts, Low): Coin (`988 Hz / 100 ms` → `1319 Hz / 400 ms`)
  - `SENSOR_2` (`D5`, +20 pts, Mid): Fanfare (`523 → 659 → 784` @ `90 ms` → `1047 Hz / 350 ms`)
  - `SENSOR_3` (`D6`, +30 pts, High): 1UP (`1319 → 1568 → 2637 → 2093 → 2349 → 3136 Hz` @ `125 ms`)
  - `GAME OVER`: Mario Game Over Jingle (`C5→G4→E4 · A4-B4-A4 · G#4-A#4-G#4 · G4-F#4-G4`, NES tempo `~3.73 s`)
- Preserved non-blocking safety for open-loop Z-axis timing (`700 ms`), instant joystick stop, sensor arming, and instant `START` restart during `GAME_OVER`; guarded GRAB/RELEASE button beeps (`!melodyPlaying`) so active melodies are not truncated.
- Updated `firmware/prototypes/bench_test/bench_test.ino` (`runBuzzerTest()`, command `'3'`) to audition all 5 melodies on physical hardware with `'0'` instant abort, and synced `firmware/current/README.md` and Obsidian vault notes.

## [Unreleased] – 2026-12-16 (Control Board Internal Wiring `DR-013`, All-in-One Bench Test Sketch & Obsidian Sync)
- Completed internal wiring on the physical MDF control board (`DR-013`): upgraded motor drivers from `L298N ×2` to **`IBT-4 ×3`** (1 dedicated MOSFET H-bridge per axis: `X=D7/D8`, `Y=D9/D10`, `Z=D11/D12`), mounted `15 A / 30 mA` ELCB (2-prong AC 100V plug), dual SMPS (`5 V / 5 A` motor SMPS + separate `ソレノイド` SMPS), `Arduino Uno R3` (`Screw Shield 1.0`) + `~8 V` est. battery/DC plug, red 1-ch relay, passive buzzer, and WAGO-style lever terminal sockets (`X`, `Y`, `Z`, `SW1`); prepared `1602 LCD + HW-61` breadboard jig and 5-pin joystick with nylon spacers.
- Archived 4 control-board/module photos in `hardware/photos/` (`control_board_wiring_2026-12-16.jpg`, `driver_IBT4_relay_closeup_2026-12-16.jpg`, `lcd_1602_HW61_breadboard_2026-12-16.jpg`, `joystick_module_spacers_2026-12-16.jpg`) and recorded 5 pre-power-on verification items (AC terminal insulation, `~8 V` battery → DC jack/`VIN` only, `ソレノイド` SMPS `12 V` multimeter check, relay `H/L` jumper vs `RELAY_ACTIVE_LOW`, and `IBT-4` `HIGH` 100% duty & wire-gauge check) across `docs/electronics/`, `docs/bom/BOM-notes.md`, `docs/development-history/`, `OPEN_ISSUES.md`, and `README.md`.
- Added all-in-one single-Arduino Uno R3 bench verification sketch (`firmware/prototypes/bench_test/bench_test.ino`, created `2026-12-15`, `9600 baud`) and `firmware/prototypes/bench_test/README.md` (I2C scanner + 1602 LCD, live Joystick/Button/`TCRT5000` monitor, buzzer, relay polarity toggle + 5x pulse, and X/Y/Z auto-stop bursts with `80 ms` dead-time).
- Synchronized Obsidian vault project notes (`G:\내 드라이브\Obsidian_Vault\20_学業\04_설계_재료_관리\기계설계제작_인형뽑기\*.md`) with the latest GitHub repository state.

## [Unreleased] – 2026-12-12 (Machining Completion Sync, Pre-Assembly Checklist & Standalone Bench Test Sketches)
- Synced 2026-12-11 machining completion (milling of machined aluminum parts `01–09`) and transition from simulation to physical assembly into `docs/mechanical/fabrication-notes.md`, `docs/electronics/safety-checklist.md`, and `docs/development-history/timeline.md` (Phase 11).
- Documented the 3-stage pre-assembly & bring-up workflow (dry mechanical fit check → harness clearance & power-off continuity check → staged single-module bench verification before full `claw_machine.ino` integration).
- Added standalone single-Arduino Uno R3 bench-test sketches matching the verified pin map (`docs/electronics/arduino-pin-map.md`):
  - `firmware/prototypes/lcd-test/lcd_i2c_test.ino` (+ fixed UTF-8 `README.md`): I2C bus scanner (`0x27` / `0x3F`), 1602 LCD verification, and passive buzzer (`A2`) check (`TST-LCD-01`, `TST-LCD-02`, `TST-BUZ-01`).
  - `firmware/prototypes/sensor-test/tcrt5000_test.ino` (+ updated `README.md`): `TCRT5000` ×3 (`D4–D6`) polarity & threshold calibration monitor (`TST-SEN-01`–`04`).
  - `firmware/prototypes/actuator-test/actuator_bench_test.ino` (+ `README.md`): Serial-controlled short-pulse bench test for X/Y/Z motors (`D7–D12`, `80 ms` reversal dead-time), `CBS12400320` solenoid relay (`D13`), and buzzer (`A2`) with instant all-stop (`TST-MOT-01`–`03`, `TST-SOL-01`–`02`).

## [Unreleased] – 2026-12-09 (Received Hardware Verification: CBS12400320 Solenoid & HW-61 PCF8574T I2C Backpack)
- Archived received physical part photos in `hardware/photos/`:
  - `hardware/photos/solenoid_CBS12400320.jpg` (Takaha Kiko Push Solenoid `CBS12400320`, MonotaRO order code `40638439`).
  - `hardware/photos/lcd_i2c_backpack_HW61_PCF8574T.jpg` (`HW-61` / `PCF8574T` 1602 LCD I2C backpack 2-pack, `A0–A2` open → `0x27` default).
- Updated BOM (`docs/bom/BOM-notes.md`, `docs/bom/BOM_KR_JP.csv`, `docs/bom/generate_bom.py`) and regenerated `Crane_Game_Arduino_BOM_KR_JP.xlsx` & `Crane_Game_Arduino_BOM_JP_Submission.xlsx`:
  - Confirmed `CBS12400320` specifications (`32 Ω`, **DC 12 V / `0.375 A` / `4.5 W` 100% continuous duty** recommended; DC 24 V `0.75 A` / 25% duty max; `24×29×40 mm`, `φ12 mm`, ~`148 g`, `10 mm` nominal / `16 mm` max stroke, ~`1.80 N` @ 10 mm, `4×M3` mount & `M3` push bar).
  - Updated solenoid external PSU target to **DC 12 V / ≥ 1 A** and marked external flyback diode (e.g., `1N4007`) as mandatory for the bare 2-wire coil.
- Synced `docs/electronics/solenoid-control.md`, `docs/electronics/power-system.md`, `docs/electronics/safety-checklist.md`, `docs/mechanical/claw-mechanism.md`, `hardware/README.md`, `OPEN_ISSUES.md`, and `README.md` (keeping bench tests `TST-SOL-03` and `TST-LCD-01` as `PENDING` / `Not tested`).

## [Unreleased] – 2026-12-09 (STEP Assembly Verification & Minimal-Change L298N Protections)
- Archived SolidWorks 2026 full assembly CAD (`Crane Game.STEP`, 471 solid bodies) as `hardware/mechanical-drawings/Crane_Game.STEP.zip` (`9.26 MB`).
- Verified and updated mechanical specifications across `docs/mechanical/` and `OPEN_ISSUES.md`:
  - Corrected `02 板1` thickness (`t2 → t3`), `04 板2` motor holes (`4×φ3.50`), and `08 床板` scoring-hole PCD bolt counts (`φ80: 5×`, `φ70: 4×`, `φ60: 3×`); confirmed `09 操作盤` cutout/mounting dimensions.
  - Confirmed `126 平歯車2` (`MISUMI GEABP1.0-30-10-B-10`), `112` CAD motor model (`540K300`, `7.2 V` / `54–55 rpm` / `1.2 A` no-load), `120 糸巻` drum (`φ30/φ20 × 30 mm`), `119 ワイヤー` (`φ2.00 mm`), claw subparts (`フタ`, `syahuto`), `110 シャフト` CAD length (`552 mm` vs `555 mm`), X/Y effective travel (`335 mm` / `~291 mm`), and Y-axis end-of-travel interference (`モーター-2` / `ATP19XL025-B-P6` vs `PBT10`).
- Implemented minimal-change `L298N` protection strategy (`DR-012`):
  - **Firmware (`firmware/current/claw_machine.ino`):** Added X/Y 1-axis priority (larger deflection wins) and non-blocking `80 ms` direction-reversal dead-time (`MOTOR_REVERSE_DEADTIME`), plus `540K300` Z-axis speed reference (`~56.5 mm/s`).
  - **Electronics (`docs/electronics/motor-driver.md`):** Documented `L298N #2` Ch A + Ch B parallel wiring (`4 A` continuous / `6 A` peak) for Z-axis.

## [Unreleased] – 2026-12-08 (Mechanical Assembly & Part Drawings Integration, 3D Printing Split, 540 Motor Alert)
- Integrated SOLIDWORKS mechanical assembly (`Crane Game`, `2026/11/15`) and 9 machined part drawings (`01–09`, `2026/5/19`) into `docs/mechanical/`:
  - Confirmed overall frame dimensions (`565.00 × 627.00 × 822.50 mm`, `NFSL6-3030` extrusions), `KSRM45-400` linear rails, `XL` timing belts/pulleys, `DS1-30` spur gear, `09 操作盤` cutouts, and `08 床板` scoring holes (`φ80.00 / φ70.00 / φ60.00 mm`).
  - Documented `01–09` aluminum machining specs in `docs/mechanical/fabrication-notes.md` (baseline `A5052`/`A6063` materials, separate ordering for non-stock `01 PBT台` `16×16 mm` and `02 板1` `565 mm`, `04 板2` `6x φ4.50` callout fix, `05 モーター台1` `Y=16.00` pulley-alignment confirmation, and `06 ベアリングホルダー台` name confirmation).
  - Documented 3D-printing shift for claw (`10–13`, `PETG`/`ABS` recommended due to solenoid heat) and joystick cover (`14–15`).
- Added `ギアードモーター 540 ×3` current/stall warning against L298N (`2 A/ch`) in `docs/electronics/motor-driver.md`, `docs/bom/BOM-notes.md`, `docs/bom/BOM_KR_JP.csv`, `OPEN_ISSUES.md`, and `README.md`.
- Added `DR-011` and Phase 10 in `docs/development-history/`, plus a CAD parity note in `simulation/mujoco-crane-sim/README.md`.

## [Unreleased] – 2026-12-05 (Design Alignment: X/Y Direct Drive, Z-Axis Temporary Timing, Pending Hardware Specs)
- Archived university material & fastener specification sheets (`資料2`, `資料3`, `資料4`, `資料7`, `資料8`) into `docs/references/material-specs/` and documented their catalog numbers, dimensions, recommended specs, and on-site warehouse-check / order-if-unavailable procurement workflow in `docs/references/material-specifications.md`, `docs/mechanical/fabrication-notes.md`, `docs/bom/BOM-notes.md`, and `OPEN_ISSUES.md`.
- Aligned `firmware/current/claw_machine.ino` and repository documentation with the 2026-12-05 engineering decisions:
  - **[CONFIRMED]** Direct X/Y joystick drive (forward/reverse on tilt, stop on neutral, no separate mechanical stoppers); explicitly excluded virtual coordinate tracking, distance calculation, auto-centering, and auto-homing (`DR-010`).
  - **[CONFIRMED]** Fixed-time Z-axis control managed via top-level constants (`Z_DOWN_TIME`, `Z_UP_TIME`).
  - **[TEMPORARY]** Labeled `700 ms` Z-axis values explicitly as uncalibrated temporary placeholders across code and all docs.
  - **[PENDING]** Added 6-point L298N suitability review (`docs/electronics/motor-driver.md`), updated solenoid thermal verification to repeated-operation reliability/heating testing (`docs/electronics/solenoid-control.md`, `tests/solenoid-test.md`), and documented 3-stage project progress in `README.md`.
- Improved `updateJoystick()` in `firmware/current/claw_machine.ino` with `if / else if / else` per axis to eliminate microsecond `LOW` glitches on L298N `IN1–IN4` while holding the joystick.
- Synced `docs/control-system/joystick-control.md`, `docs/control-system/state-machine.md`, `tests/joystick-test.md`, `tests/motor-test.md`, `tests/integration-test.md`, `docs/bom/BOM-notes.md`, `docs/electronics/safety-checklist.md`, `OPEN_ISSUES.md`, and `docs/development-history/` with actual firmware constants and status classifications.

## [Unreleased] – 2026-12-04 (Portfolio Polish, MuJoCo Demo GIF & Chronological Docs)
- Rendered and embedded an animated MuJoCo 3D pick-and-score demo GIF (`simulation/mujoco-crane-sim/demo.gif`) at the top of `README.md`, along with status/role badges and an Engineering Highlights (PDCA & trade-offs) summary for portfolio presentation.
- Archived chronological original project documents (`2026-10-11` to `2026-11-03`: mechanical design plans, engineering posters, design/control reports, Tinkercad 7-segment prototype, KR/JP control flowcharts, and Plan A JP technical review) into `docs/archive/` (and archived `Tinkercad_7seg_timer_score.ino` in `firmware/archived/`).
- Updated `docs/development-history/timeline.md` with exact dates and checked off recovered source documents in `OPEN_ISSUES.md`.
- Added 3D robotics physics simulation (`simulation/mujoco-crane-sim/`): MuJoCo Studio `SimPlugin`/`ViewerPlugin`, Blender CAD mesh generator (`build_crane_meshes.py`), 20 `.obj` meshes, and 4-panel physics render (`preview.png`).
- Added styled Excel BOM workbooks (`docs/bom/Crane_Game_Arduino_BOM_KR_JP.xlsx` bilingual detailed BOM and `docs/bom/Crane_Game_Arduino_BOM_JP_Submission.xlsx` Japanese submission BOM) along with the reproducible generator script (`docs/bom/generate_bom.py`), including confirmed `KKHMF / PCF8574T` I2C backpack specs (`5V`, default `0x27`).
- Archived official Stage 2 input-side Wokwi project (`480317286008085505`) in `simulation/wokwi-input-test/` and moved Stage 1 (`480097044793910273`, Demo-1) into `simulation/wokwi-demo1/`.
- Archived official final single-Arduino Wokwi project (`480946866927629313`) files (`diagram.json`, `sketch.ino`, `libraries.txt`, `l298n.chip.*`) in `simulation/wokwi-current/`.
- Captured and embedded Wokwi circuit board screenshots (`board.png`) for all 4 boards (`wokwi-demo1`, `wokwi-input-test`, `wokwi-output-test`, `wokwi-current`) in `README.md` and each simulation README.
- Updated Korean university spelling across repository documentation to `도시샤대학` (Doshisha University).
- Updated `firmware/current/claw_machine.ino` directly from the official Wokwi `480946866927629313` sketch, adding scoring detection during `RELEASE_DOWN`/`RELEASE_UP` and startup sensor arming (`scoreSensorsArmed`).
- Documented the exact 3-stage board evolution (two-board linked demo → independent input/output board split → single Arduino Uno R3 without axis limit switches) in `README.md` and `docs/development-history/design-decisions.md`.

## 2026-12-04 (Initial Repository Construction)
- Initialized structured engineering repository on `main` branch.
- Recovered and archived original Wokwi simulation files (`diagram.json`, `sketch.ino`, custom `l298n.chip.*`, `libraries.txt`) from:
  - Project A (`480097044793910273` – input-side `SoftwareSerial` test)
  - Project B (`480317243630920705` – output-side LED/LCD/relay/limit-switch test)
- Created bilingual (Korean/Japanese) documentation covering project overview, development history, decision records (DR-001 to DR-009), mechanical design, electronics, control system, BOM, safety checklist, and hardware test plans.
- Added clearly labeled reconstructed single-Arduino firmware (`firmware/current/claw_machine.ino`) matching the current pin map, continuous solenoid `GRABBED` behavior, timed Z-axis sequence, and startup sensor-arming logic.
- Created `OPEN_ISSUES.md` tracking unverified mechanical, electrical, firmware, and missing-source items.

## Phase 6 – BOM & Hardware Refinement (Late 2026)
- Removed Wokwi-only indicator LEDs (6 motor-direction LEDs, 1 relay LED, 220Ω resistors) and generic wiring consumables from the physical BOM.
- Selected TCRT5000 reflective IR sensor module (x3) for physical scoring detection.
- Documented L298N thermal/current caveats, external power separation, and solenoid flyback/continuous-duty verification requirements.

## Phase 5 – Single-Board Architecture & Game Logic Revision (Late 2026)
- Consolidated from two Arduino Uno boards to a single Arduino Uno R3 with `D0/D1` reserved for USB Serial.
- Combined GRAB and RELEASE into a single button (`D3`).
- Replaced early 500 ms solenoid pulse concept with continuous solenoid energization during `GRABBED`.
- Replaced limit-switch-based Z-axis control with preset time-based Z-axis down/up sequence (`700 ms` initial test values).
- Defined startup sensor-arming mechanism (`scoreSensorsArmed`) to prevent false scoring at game start.

## Phase 4 – Wokwi Two-Board Simulation & Troubleshooting (Late 2026)
- Built Wokwi Project A (`480097044793910273`) testing joystick analog read and `SoftwareSerial` UART transmission (`RX=D3, TX=D2`).
- Built Wokwi Project B (`480317243630920705`) testing LED motor indicators, `LiquidCrystal_I2C(0x27, 16, 2)`, relay, buzzer, and `Z_UPPER`/`Z_LOWER` limit switches (`A2/A3`).
- Debugged initial UART baseline output (`512,512,1,1`), button/sensor wiring issues, LDR false startup scoring, and nested `buttonPressed()` logic.

## Phase 3 – Control Flowchart Development (Late 2026)
- Authored Korean control flowchart (`크레인게임_제어플로우_한국어_편집본.docx`) defining `millis()` timer, limit-switch Z control, abnormal-state handling, and scoring rules.

## Phase 1–2 – Initial Mechanical Concept & Design Plan (Approx. October 2026)
- Defined Doshisha University Mechanical Systems Engineering claw machine concept (X/Y gantry, Z-axis drum lift, claw, 3 scoring holes).
- Prioritized school-provided aluminum stock materials and bolt-and-nut modular fastening.
- Authored `Claw_Machine_Design_Plan_KO_JA.docx` and `Claw_Machine_Design_Plan_KO_JA_Revised.docx`.
