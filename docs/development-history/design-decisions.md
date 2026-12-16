# Design Decision Records / 설계 의사결정 기록 / 設計意思決定記録

---

## DR-001: Arduino Controller Architecture (Two Boards → One Board)

- **Topic:** Arduino controller architecture / 아두이노 보드 구성 / Arduinoボード構成
- **Initial situation:** Initially designed as two interconnected Arduino Uno R3 boards ("Crane game Demo-1", Wokwi `480097044793910273`) with full X/Y/Z limit switches. After judging that inter-board linking/synchronization would be difficult to operate reliably in practice, the team next considered splitting input and output onto two independently coded and operated boards (Input: `480317286008085505`, Output: `480317243630920705`).
- **Alternatives:**
  1. Two Uno R3 boards linked via UART (Stage 1: Wokwi `480097044793910273`).
  2. Two Uno R3 boards split into independent input and output roles (Stage 2: Input `480317286008085505` + Output `480317243630920705`).
  3. One Uno R3 board with a streamlined pin allocation and no axis limit switches (Stage 3: Wokwi `480946866927629313`).
- **Decision:** Move to a single Arduino Uno R3 (`D0/D1` reserved for USB Serial), finalized in Wokwi project `480946866927629313`.
- **Reason:** Realistic fabrication and assembly constraints favored a single-board architecture; eliminates inter-board UART synchronization bugs, simplifies wiring, and reduces hardware cost/complexity.
- **Consequences:** All I/O must fit within Uno R3 pins (`A3` remains spare); **all axis end-stop limit switches (X, Y, and Z) were intentionally removed** to fit the single-board pin budget.
- **Status:** Finalized control/simulation architecture (pending physical integration verification).
- **Related files:** `docs/electronics/arduino-pin-map.md`, `simulation/wokwi-demo1/`, `simulation/wokwi-input-test/`, `simulation/wokwi-output-test/`, `simulation/wokwi-current/`

---

## DR-002: Axis Limit Switches & Z-Axis Positioning (Limit Switches → Removed / Preset Time-Based Control)

- **Topic:** Axis end-stop switches & Z-axis travel control / 각 축 리미트 스위치 제거 및 Z축 승강 제어 / 各軸リミットスイッチ廃止・Z軸昇降制御
- **Initial situation:** Early control flowchart and Wokwi Project A/B included X/Y/Z limit switches (with `Z_UPPER=A2`, `Z_LOWER=A3` on the output board).
- **Alternatives:**
  1. Keep X/Y/Z limit switches (requires 2 Arduino boards or I/O expander).
  2. Remove axis end-stop switches and use manual joystick control (X/Y) + preset time-based open-loop motor run (`Z_DOWN_TIME`, `Z_UP_TIME`) on a single Arduino Uno R3.
- **Decision:** Remove all axis limit switches and adopt preset fixed-time Z-axis movement (`[CONFIRMED]` control method; `700 ms` values are `[TEMPORARY]` placeholders, final timing `[PENDING]` hardware experiment) in the final single-board design (`480946866927629313`).
- **Reason:** Realistic fabrication environment constraints required consolidating to a single Arduino Uno R3; removing axis limit switches freed the necessary I/O pins and simplified mechanical switch mounting.
- **Consequences:** Controller has **no position feedback** on X, Y, or Z axes. Travel distance varies with voltage, load, and friction; physical mechanical end-stops and experimental timing determination after parts arrival are mandatory (`700 ms` is not a verified final spec).
- **Status:** `[CONFIRMED]` fixed-time Z-axis approach / `[TEMPORARY]` `700 ms` / `[PENDING]` final experimental timing.
- **Related files:** `docs/control-system/z-axis-sequence.md`, `docs/mechanical/z-axis-mechanism.md`, `simulation/wokwi-current/`

---

## DR-003: Scoring Sensor Selection (Wokwi LDR → TCRT5000 Reflective IR)

- **Topic:** Scoring hole ball detection sensor / 득점 센서 선정 / 得点センサ選定
- **Initial situation:** Early Wokwi tests used photoresistor (LDR) modules, which suffered from ambient light sensitivity and immediate startup false triggers.
- **Alternatives:**
  1. LDR photoresistor with mechanical elastic light-shield membranes.
  2. Break-beam IR pair.
  3. TCRT5000 5V reflective IR sensor module (x3).
- **Decision:** Select TCRT5000 reflective IR sensor module (x3) for physical construction.
- **Reason:** Compact 5V digital output module with 1–25 mm reflective detection range and adjustable sensitivity potentiometer.
- **Consequences:** Reflective behavior depends on ball color, reflectivity, distance, and ambient light; output polarity (`LOW` vs `HIGH`) and housing cover must be tested physically.
- **Status:** Selected for physical build (polarity and sensitivity unverified on hardware).
- **Related files:** `docs/electronics/sensor-system.md`, `docs/development-history/abandoned-designs.md`

---

## DR-004: GRAB & RELEASE User Input (Separate/Sequential → Single Combined Button)

- **Topic:** Player claw control button / GRAB·RELEASE 버튼 구성 / ボタン構成
- **Initial situation:** Early flowchart treated GRAB (Z down → grip → Z up) and RELEASE as separate phases/actions.
- **Alternatives:**
  1. Separate GRAB and RELEASE pushbuttons.
  2. Single combined GRAB/RELEASE pushbutton (`D3`, `INPUT_PULLUP`) toggling state.
- **Decision:** Use a single combined GRAB/RELEASE button on `D3`.
- **Reason:** Simpler user interface and fewer panel inputs.
- **Consequences:** Firmware must cleanly debounce `D3` and ignore inputs during `RELEASE_DOWN` and `RELEASE_UP`.
- **Status:** Current design direction.
- **Related files:** `docs/control-system/state-machine.md`

---

## DR-005: Solenoid Actuation (500 ms Pulse → Continuous ON in GRABBED State)

- **Topic:** Solenoid energization duration / 솔레노이드 통전 방식 / ソレノイド通電方式
- **Initial situation:** An early test firmware energized the relay for a short 500 ms pulse.
- **Alternatives:**
  1. Short 500 ms pulse.
  2. Continuous ON from 1st GRAB/RELEASE press (`GRABBED`) until 2nd press (`RELEASE_DOWN`) or `GAME_OVER`.
- **Decision:** Keep the solenoid ON during the `GRABBED` state while allowing X/Y joystick movement; turn OFF on 2nd press or game expiration.
- **Reason:** Matches the player-intended claw holding operation during X/Y transport.
- **Consequences (2026-12-05 Update):** Real gameplay does not operate the solenoid continuously for prolonged periods, so excessive continuous-duty thermal countermeasures are not treated as the primary design blocker. However, repeated-operation reliability and coil heating remain **`[PENDING]`** physical testing after parts arrival (do not assume zero heating before testing).
- **Status:** Current firmware logic (`[PENDING]` repeated-operation reliability & thermal test).
- **Related files:** `docs/electronics/solenoid-control.md`, `OPEN_ISSUES.md`

---

## DR-006: Motor Representation (Simulation LEDs → L298N + DC Geared Motors)

- **Topic:** Motor actuation hardware / 모터 구동 방식 / モータ駆動方式
- **Initial situation:** Wokwi simulations represented X/Y/Z motor directions using 6 LEDs + 220Ω resistors (plus experimental custom `l298n.chip.*` stubs).
- **Alternatives:**
  1. Keep LEDs as indicators.
  2. Drive 3 physical DC geared motors via 2x L298N modules (`#1` Ch A/B for X/Y, `#2` Ch A for Z).
- **Decision:** Use 2x L298N motor drivers for physical hardware; exclude simulation LEDs/resistors from BOM.
- **Reason:** Physical motors require H-bridge external power drivers.
- **Consequences:** Must verify motor rated voltage, rated current, startup/stall current, L298N current limits, motor-drive heat dissipation, and power supply conditions once actual motor specs are obtained from mechanical drawings.
- **Status:** Current hardware architecture (`[PENDING]` actual motor specs & L298N suitability review).
- **Related files:** `docs/electronics/motor-driver.md`, `docs/bom/BOM-notes.md`

---

## DR-007: Claw Actuation Concept (Early Servo Gripper → Solenoid-Based Concept)

- **Topic:** Claw/gripper actuation / 클로(집게) 구동 방식 / グリッパ駆動方式
- **Initial situation:** Phase 1 mechanical discussions considered an aluminum gripper with servo actuation. Later control stages introduced a relay-driven solenoid.
- **Alternatives:**
  1. Servo-driven mechanical gripper.
  2. Solenoid-driven gripping/releasing mechanism.
- **Decision:** Current electrical/firmware architecture drives a solenoid via relay on `D13`.
- **Reason:** Aligns with current control logic (`GRABBED` ON / `RELEASE` OFF).
- **Consequences:** Exact mechanical coupling between the solenoid and physical claw is now reflected in the 2026-11-15 assembly drawing (`127 ソレノイド` + 3-finger linkage claw `10–13`); physical repeated-operation reliability and thermal testing (`TST-SOL-03`) remain pending.
- **Status:** Reflected in assembly drawing (3D-printed `10–13`; pending `TST-SOL-03` thermal/reliability verification).
- **Related files:** `docs/mechanical/claw-mechanism.md`, `docs/mechanical/fabrication-notes.md`, `OPEN_ISSUES.md`

---

## DR-008: Startup Sensor False-Positive Prevention (Sensor Arming)

- **Topic:** Preventing immediate scoring at game start / 시작 시 오득점 방지 / 開始時誤得点防止
- **Initial situation:** Early simulations added points immediately upon starting the game when sensors started active.
- **Alternatives:**
  1. Initialize previous state to `HIGH` and hope sensors are clear.
  2. Explicit startup arming (`scoreSensorsArmed = false` until all 3 sensors are confirmed inactive).
- **Decision:** Implement `scoreSensorsArmed` gating at `startGame()`.
- **Reason:** Guarantees no false score if a ball is resting in a hole or a sensor boots active.
- **Consequences:** Scoring remains disarmed until all 3 sensors read inactive simultaneously.
- **Status:** Implemented in reconstructed firmware (pending hardware test).
- **Related files:** `docs/control-system/scoring-logic.md`

---

## DR-009: Physical BOM Scope (Exclusion of Wokwi Test & Generic Consumables)

- **Topic:** BOM contents / BOM 구성 범위 / BOM記載範囲
- **Initial situation:** Early parts lists mixed simulation-only LEDs/resistors and generic jumper wires/breadboards with build hardware.
- **Alternatives:**
  1. List every test component and consumable.
  2. Focus BOM strictly on physical construction components plus justified protection parts (e.g. flyback diode).
- **Decision:** Exclude Wokwi LEDs (6 motor + 1 relay), 220Ω resistors, breadboard, jumper wires, and generic connectors from the physical BOM.
- **Reason:** Keeps procurement clear and prevents high-current motor/solenoid circuits from being built on breadboards.
- **Status:** Adopted in current BOM.
- **Related files:** `docs/bom/BOM-notes.md`, `docs/bom/BOM_KR_JP.csv`

---

## DR-010: X/Y Direct Joystick Control & Exclusion of Virtual Position Tracking / Auto-Homing (2026-12-05)

- **Topic:** X/Y axis movement & boundary handling / X·Y축 이동 제어 및 원점 복귀 방침 / X・Y軸移動制御と原点復帰方針
- **Initial situation:** Virtual coordinate-based position tracking, distance calculation, auto-centering, and auto-homing were previously considered as options for X/Y motion.
- **Alternatives:**
  1. Software virtual coordinate tracking + auto-centering / auto-homing.
  2. Direct joystick drive (forward/reverse on tilt, stop on neutral) without virtual coordinates or separate mechanical stoppers.
- **Decision (`[CONFIRMED]` 2026-12-05):** Do **not** implement virtual coordinate tracking, distance calculation, auto-centering, or auto-homing. Drive X/Y motors directly from joystick inputs and stop on neutral; no separate mechanical stoppers are installed.
- **Reason:** Matches the single-Arduino open-loop architecture without encoders/limit switches, keeps firmware simple and reliable, and avoids drift-induced software position errors.
- **Consequences:** Without limit switches or separate mechanical stoppers, travel is bounded by operator joystick release and the frame's physical limits (`claw_machine.ino` preserves direct `updateJoystick()` control without virtual coordinates; stall current at frame limits must be checked in `TST-MOT-04`).
- **Status:** **`[CONFIRMED]`** (2026-12-05).
- **Related files:** `firmware/current/claw_machine.ino`, `docs/control-system/joystick-control.md`, `docs/mechanical/xy-gantry.md`

---

## DR-011: Mechanical Drawings Adoption, Non-Stock Aluminum Ordering & 3D-Printing Split (2026-12-08)

- **Topic:** Fabrication split between machined aluminum (`01–09`) and 3D-printed parts (`10–15`) / 기계 도면 반영 및 가공·3D프린팅 분담
- **Initial situation:** Overall dimensions, gantry hardware, scoring hole sizes, and claw/joystick-cover fabrication methods were previously unconfirmed (`OPEN_ISSUES.md`).
- **Decision (`[CONFIRMED]` 2026-12-08):**
  1. Adopt the team's SOLIDWORKS assembly (`565×627×822.5 mm`, `NFSL6-3030`, `KSRM45-400`, `XL` belts/pulleys, `ギアードモーター 540 ×3`, `φ80/70/60` scoring holes) and 9 machined aluminum part drawings (`01–09`) using baseline stock materials (`A5052` / `A6063`), ordering non-stock dimensions (`01 PBT台` `16×16 mm`, `02 板1` `565 mm` length) separately.
  2. Shift the claw assembly (`10–13`) and joystick cover (`14–15`) from aluminum machining to **3D printing** due to machining complexity (recommending `PETG`/`ABS` for `10–13` near the solenoid).
- **Consequences:** Resolves major mechanical unknowns while flagging `ギアードモーター 540` stall/operating current vs. `L298N` (`2 A/ch` continuous) as an urgent electrical verification item.
- **Status:** **`[CONFIRMED]`** (2026-12-08).
- **Related files:** `docs/mechanical/mechanical-overview.md`, `docs/mechanical/fabrication-notes.md`, `docs/electronics/motor-driver.md`, `OPEN_ISSUES.md`

---

## DR-012: STEP CAD Verification & Minimal-Change L298N Protection Strategy (2026-12-09)

- **Topic:** STEP assembly verification (`Crane Game.STEP`) and protecting existing `L298N` drivers under `540K300` motor load / STEP CAD 검증 및 기존 `L298N` 최소 변경 보호 대책
- **Initial situation:** `Crane Game.STEP` (SolidWorks 2026, 471 solid bodies) revealed internal CAD model `540k300_2.step` (Tamiya `540K300`, `7.2 V`, `1.2 A` no-load), exact spool/gear/hole dimensions, and Y-axis end-of-travel interference (`~291 mm` effective vs `335 mm` rail).
- **Alternatives:**
  1. Immediately replace all `L298N` modules with higher-current drivers (`BTS7960`, etc.).
  2. Keep the existing two `L298N` modules with minimal wiring and firmware protections, then validate thermal behavior on bench test.
- **Decision (`[CONFIRMED]` 2026-12-09):** Keep the existing `L298N` hardware with two minimal-change protections:
  1. **L298N #2 Parallel Wiring (Improvement #1):** Tie Ch A + Ch B in parallel (`IN1+IN3 = D11`, `IN2+IN4 = D12`, `OUT1+OUT3` / `OUT2+OUT4`) for the Z-axis (`4 A` continuous / `6 A` peak).
  2. **Firmware 1-Axis Priority & Reversal Dead-Time (Improvement #3):** In `firmware/current/claw_machine.ino`, drive only the larger-deflection X/Y axis on diagonal joystick input and insert a non-blocking `80 ms` dead-time (`MOTOR_REVERSE_DEADTIME`) on direction reversal.
- **Consequences:** Doubles Z-axis driver capacity and reduces `L298N #1` simultaneous heat and reversal inrush without buying new hardware; operators must still release the joystick at frame limits to avoid stall, and bench testing with a current-limited supply (`2.0–2.5 A`) remains recommended. (`simulation/wokwi-current/` remains an untouched Stage 3 reference snapshot.)
- **Status:** Superseded for motor-driver hardware by **`DR-013`** (`2026-12-16`); firmware 1-axis priority and `80 ms` dead-time remain active.
- **Related files:** `firmware/current/claw_machine.ino`, `docs/electronics/motor-driver.md`, `docs/control-system/joystick-control.md`, `hardware/mechanical-drawings/Crane_Game.STEP.zip`

---

## DR-013: Physical Control Board Assembly & Upgrade to `IBT-4 ×3`, `15 A / 30 mA` ELCB, Dual SMPS & Modular Lever Sockets (2026-12-16)

- **Topic:** Physical control board hardware upgrade & modular wiring / 실물 제어 보드 구성 및 `IBT-4 ×3` 업그레이드
- **Initial situation:** `DR-012` mitigated `L298N` current limits under `540K300` load via Z-axis parallel wiring, but `L298N #1` (X/Y) still had `2 A/ch` BJT limits and significant voltage drop.
- **Decision (`[CONFIRMED]` 2026-12-16):** During MDF control board internal wiring:
  1. **Upgrade motor drivers to `IBT-4 ×3`** (1 dedicated MOSFET H-bridge driver per axis: `X = D7/D8`, `Y = D9/D10`, `Z = D11/D12`), eliminating the `L298N` current/thermal bottleneck while retaining firmware 1-axis priority and `80 ms` reversal dead-time (`MOTOR_REVERSE_DEADTIME`).
  2. **Mount `15 A / 30 mA` ELCB** on the Japanese 2-prong AC 100V input, feeding a dedicated **`AC-DC 5 V / 5 A` (`4.2–5.9 V`) SMPS** for motors and a separate silver SMPS (`ソレノイド`, `DC 12 V` verification `PENDING`) for the solenoid.
  3. **Use `Screw Shield 1.0` + edge-mounted WAGO-style lever terminal sockets** (`X`, `Y`, `Z`, `SW1`, etc.) for modular external device connections, and prepare `HW-61` LCD on a mini breadboard jig + 5-pin joystick with nylon spacers.
- **Consequences:** Resolves `L298N` current margin concerns, but introduces specific pre-power-on checks for the next session (AC `L/N` terminal insulation, confirming `~8 V` battery → DC barrel/`VIN` only, measuring `ソレノイド` SMPS = `12 V`, aligning relay `H/L` jumper vs `RELAY_ACTIVE_LOW`, testing `IBT-4` `digitalWrite(HIGH)` 100% duty compatibility, and upgrading `SMPS ↔ IBT-4 ↔ motor` wire gauge).
- **Status:** **`[CONFIRMED]`** internal board wiring complete (`2026-12-16`); pre-power-on verification & bench tests **`[PENDING]`**.
- **Related files:** `hardware/photos/control_board_wiring_2026-12-16.jpg`, `docs/electronics/motor-driver.md`, `docs/electronics/power-system.md`, `docs/electronics/safety-checklist.md`, `OPEN_ISSUES.md`
