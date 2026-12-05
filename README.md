# Doshisha University – Arduino Claw Machine Project
# 도시샤대학 기계시스템공학과 아두이노 인형뽑기 프로젝트 / 同志社大学 機械システム工学科 Arduinoクレーンゲーム製作プロジェクト

![Status](https://img.shields.io/badge/Status-In%20Progress%20(Fabrication)-blue)
![Controller](https://img.shields.io/badge/Controller-Arduino%20Uno%20R3-00979D)
![Simulation](https://img.shields.io/badge/Simulation-Wokwi%20%7C%20MuJoCo%203D-orange)
![Role](https://img.shields.io/badge/My%20Role-Control%20%26%20Embedded%20Lead%20(4--Member%20Team)-green)

> **Mechatronics Engineering Portfolio & Permanent Archive**
> Mechanical Systems Engineering (機械システム工学科), Doshisha University
> Course Project: Mechanical Manufacturing & Mechatronics Integration

<p align="center">
  <img src="simulation/mujoco-crane-sim/demo.gif" alt="MuJoCo 3D Crane Game Simulation Demo" width="72%">
</p>

---

## My Role & Engineering Highlights / 담당 역할 및 핵심 엔지니어링 성과 / 担当領域と技術ハイライト

- **Team Structure & Role / 담당 역할 / 担当領域:** 4인 팀 중 **제어·회로·펌웨어·시뮬레이션 총괄 담당** (4名チームにて **制御・回路・ファームウェア・シミュレーション全般** を担当；기구 도면/CAD는 별도 팀원 담당)
- **Architecture Trade-off & Redesign (PDCA):** 초기 2보드 UART 연동 구상(`Demo-1`) → 연동 신뢰성 한계 판단 후 독립 입출력 보드 분리 검토 → 제작 여건과 핀 제약을 고려해 **단일 Arduino Uno R3로 통합 및 각 축 리미트 스위치 제거**로 아키텍처 단순화 ([DR-001 / DR-002](docs/development-history/design-decisions.md))
- **Firmware Reliability Improvements:** 비동기 `millis()` 상태 머신 구현, 릴리즈 시퀀스(`RELEASE_DOWN`/`RELEASE_UP`) 중 득점 누락 버그 발견·수정, 시작 시 오검출 방지용 센서 Arming(`scoreSensorsArmed`) 도입 ([claw_machine.ino](firmware/current/claw_machine.ino))
- **Hardware Safety & Procurement Readiness:** 역기전력 플라이백 다이오드, L298N 적합성 검토 기준(정격/기동/스톨 전류 및 발열)과 외부 전원 분리 기준을 정리하고 한·일 실물 BOM 및 일본어 제출본을 구축하였으며, 솔레노이드 발열 및 신뢰성은 실제 게임 주기에 맞춘 반복 작동 실험(`PENDING`)으로 검증 예정 ([BOM-notes.md](docs/bom/BOM-notes.md))
- **End-to-End Simulation Before Fabrication:** Wokwi 4단계 회로 시뮬레이션 + MuJoCo/Blender CAD 3D 물리 시뮬레이션으로 실물 조립 전 제어 로직을 사전 검증함 (단, 시뮬레이션 검증과 실물 하드웨어 검증은 구분되며 실물 검증은 부품 수령·조립 후 진행 예정) ([simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/))
- **2026-12-05 Latest Design Alignment:** X/Y축 조이스틱 직접 구동 확정(가상 좌표·자동 복귀 미구현, 기계적 스토퍼 사용), Z축 고정 시간 제어(`700ms`는 임시값 `TEMPORARY`), L298N 적합성·솔레노이드 반복 작동·실물 성능 검증은 `PENDING`으로 명확히 구분 ([Design Decisions DR-010](docs/development-history/design-decisions.md))

---

## 1. Project Overview / 프로젝트 개요 / プロジェクト概要

**KR:** 본 저장소는 도시샤대학 기계시스템공학과 기계설계제작 과제로 진행 중인 **아두이노 기반 물리적 인형뽑기(크레인 게임) 제작 프로젝트**의 공식 엔지니어링 아카이브입니다. 초기 기계 설계 구상, 2보드 UART 프로토타입, Wokwi 시뮬레이션, 단일 보드 전환, 센서·솔레노이드 제어 로직 개정, BOM 및 검증 계획까지 전 개발 이력을 보존합니다.

**JP:** 本リポジトリは、同志社大学 機械システム工学科の機械設計製作課題として進めている **Arduino制御の物理クレーンゲーム製作プロジェクト** の公式エンジニアリングアーカイブです。初期機械構想、2ボードUART試作、Wokwiシミュレーション、シングルボード化、センサ・ソレノイド制御ロジック改訂、BOMおよび検証計画まで、全開発履歴を体系的に記録・保存します。

- Detailed overview: [docs/project-overview/project-overview.md](docs/project-overview/project-overview.md)
- Objectives & Requirements: [docs/project-overview/project-objectives.md](docs/project-overview/project-objectives.md) | [docs/project-overview/project-requirements.md](docs/project-overview/project-requirements.md)

---

## 2. System Architecture / 시스템 아키텍처 / システム構成

> **Note:** Conceptual architecture diagram for the **current single-Arduino Uno R3 direction**. Verify exact power rails, common ground, and L298N ENA/ENB jumpers on physical hardware before energizing.

```mermaid
flowchart TD
    A[Arduino Uno R3]
    B[Analog Joystick<br/>A0 HORZ / A1 VERT]
    C[Buttons INPUT_PULLUP<br/>D2 START / D3 GRAB-RELEASE]
    D[TCRT5000 IR Sensors x3<br/>D4 / D5 / D6]
    E1[L298N Driver #1<br/>X: D7-D8 / Y: D9-D10]
    E2[L298N Driver #2<br/>Z: D11-D12]
    F1[DC Geared Motors<br/>X-Axis & Y-Axis]
    F2[DC Geared Motor<br/>Z-Axis Drum]
    G[Relay Module<br/>D13]
    H[Solenoid<br/>Continuous ON in GRABBED]
    I[1602 LCD I2C<br/>A4 SDA / A5 SCL]
    J[Passive Buzzer<br/>A2]
    P1[External Motor DC Power]
    P2[External Solenoid DC Power]

    B --> A
    C --> A
    D --> A
    A --> E1
    A --> E2
    P1 --> E1
    P1 --> E2
    E1 --> F1
    E2 --> F2
    A --> G
    P2 --> G
    G --> H
    A --> I
    A --> J
```

---

## 3. Current Single-Arduino Pin Map / 현재 단일 아두이노 핀 배치 / 現行Arduinoピン配置

| Function / 기능 / 機能 | Arduino Pin | Connection / 연결 / 接続先 | Notes |
|---|---|---|---|
| Joystick X | `A0` | Joystick `HORZ` | Analog input |
| Joystick Y | `A1` | Joystick `VERT` | Analog input |
| START button | `D2` | Push button | `INPUT_PULLUP` |
| GRAB/RELEASE button | `D3` | Push button | `INPUT_PULLUP` (combined button) |
| Scoring sensor 1 | `D4` | TCRT5000 `OUT` | 10 pts (configurable) |
| Scoring sensor 2 | `D5` | TCRT5000 `OUT` | 20 pts (configurable) |
| Scoring sensor 3 | `D6` | TCRT5000 `OUT` | 30 pts (configurable) |
| X-axis motor | `D7` / `D8` | L298N #1 `IN1` / `IN2` | Channel A |
| Y-axis motor | `D9` / `D10` | L298N #1 `IN3` / `IN4` | Channel B |
| Z-axis motor | `D11` / `D12` | L298N #2 `IN1` / `IN2` | Channel A (Channel B unused) |
| Solenoid relay | `D13` | Relay `IN` | Continuous ON in `GRABBED` |
| Buzzer | `A2` | Passive buzzer | `tone()` output |
| Spare | `A3` | Unused | Reserved |
| LCD SDA | `A4` | I2C `SDA` | 1602 LCD (`0x27` provisional) |
| LCD SCL | `A5` | I2C `SCL` | 1602 LCD (`0x27` provisional) |
| USB Serial | `D0` / `D1` | Reserved | USB debugging & upload |

Full electronics docs: [docs/electronics/arduino-pin-map.md](docs/electronics/arduino-pin-map.md)

---

## 4. Game Operation & State Machine / 게임 동작 및 상태 머신 / ゲーム動作と状態遷移

```mermaid
stateDiagram-v2
    [*] --> WAIT_START
    WAIT_START --> READY: START pressed (reset score & 60s timer)
    READY --> GRABBED: GRAB/RELEASE 1st press (Solenoid ON, X/Y enabled)
    GRABBED --> RELEASE_DOWN: GRAB/RELEASE 2nd press (Solenoid OFF, Z down)
    RELEASE_DOWN --> RELEASE_UP: Z_DOWN_TIME elapsed (700ms TEMPORARY)
    RELEASE_UP --> READY: Z_UP_TIME elapsed (700ms TEMPORARY)
    READY --> GAME_OVER: 60s timer expired
    GRABBED --> GAME_OVER: 60s timer expired (Solenoid OFF, motors STOP)
    RELEASE_DOWN --> GAME_OVER: 60s timer expired (all motors STOP)
    RELEASE_UP --> GAME_OVER: 60s timer expired (all motors STOP)
    GAME_OVER --> READY: START pressed (new game)
```

- **Scoring Rules:** 3 reflective IR sensors (`TCRT5000`, 1–25 mm range) detect a ball passing each scoring hole (`10 / 20 / 30` pts). Startup sensor-arming (`scoreSensorsArmed`) prevents false scoring if a ball is already present at game start.
- Control system docs: [docs/control-system/game-flow.md](docs/control-system/game-flow.md) | [docs/control-system/state-machine.md](docs/control-system/state-machine.md)

---

## 5. Development History & Board Evolution / 개발 이력 및 단계별 보드 변천 / 開発履歴とボード構成の変遷

| Stage / 단계 | Wokwi Project | Architecture & Rationale / 구성 및 배경 |
|---|---|---|
| **Stage 1 (Demo-1)** | [480097044793910273](https://wokwi.com/projects/480097044793910273) | 초기 2보드 연동 구상 (X/Y/Z 리미트 스위치 포함, 두 Arduino Uno 간 UART 연동) |
| **Stage 2 (Input Board)** | [480317286008085505](https://wokwi.com/projects/480317286008085505) | 두 보드 연동의 현실적 어려움을 판단해 입력/출력 보드를 독립 코딩·작동으로 분리 검토 — **입력 측 보드** (조이스틱, 버튼, 센서 3개, X/Y 리미트 스위치) |
| **Stage 2 (Output Board)** | [480317243630920705](https://wokwi.com/projects/480317243630920705) | 입력/출력 분리 검토 — **출력 측 보드** (모터 LED 6개, 릴레이/솔레노이드, 부저, LCD, Z 리미트 스위치) |
| **Stage 3 (Final)** | [480946866927629313](https://wokwi.com/projects/480946866927629313) | 현실적 제작 여건상 **단일 Arduino Uno R3**로 통합하고, 핀 제약 해결을 위해 **각 축 끝 리미트 스위치 제거** |

### Stage 1: Initial Two-Board Linked Demo (`480097044793910273`)
![Stage 1 Demo-1 Board](simulation/wokwi-demo1/board.png)

### Stage 2 (Input): Independent Input-Side Board (`480317286008085505`)
![Stage 2 Input Board](simulation/wokwi-input-test/board.png)

### Stage 2 (Output): Independent Output-Side Board (`480317243630920705`)
![Stage 2 Output Board](simulation/wokwi-output-test/board.png)

### Stage 3 (Final): Single Arduino Uno R3 Without Limit Switches (`480946866927629313`)
![Stage 3 Final Board](simulation/wokwi-current/board.png)

### 3D Physics & Robotics Simulation (MuJoCo Studio + Blender CAD)
![MuJoCo 3D Crane Game Simulation](simulation/mujoco-crane-sim/preview.png)

> 2020 알루미늄 프레임, X/Y 벨트-풀리 갠트리, 10/20/30점 3홀 득점판 및 하부 리턴 슈트, 윈치·솔레노이드·3발 클로 물리 파지를 MuJoCo + Blender 메시로 검증한 3D 시뮬레이션입니다. → [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)

| Topic | Earlier Stage (Archived) | Current Direction (Final) |
|---|---|---|
| Controller | Two Arduino Uno boards (linked UART → independent I/O split) | Single Arduino Uno R3 (`D0/D1` reserved) |
| Axis Limit Switches | X/Y/Z limit switches included | All axis end-stop limit switches removed |
| Scoring Sensors | Wokwi photoresistor (LDR) modules | TCRT5000 reflective IR modules (x3) |
| Motor Simulation | 6 LEDs + 220Ω resistors | 2x L298N drivers + 3x DC geared motors |
| Z-Axis Control | Upper/lower limit switches (`A2/A3`) | Fixed time-based movement (`700ms` **TEMPORARY**, final value **PENDING** experiment) |
| GRAB/RELEASE | Separate/sequential logic in early flowchart | Single combined button (`D3`) |
| Solenoid Actuation | 500 ms pulse in early test | Continuous ON throughout `GRABBED` state |
| Claw Concept | Early aluminum + servo gripper discussion | Solenoid-based actuation (coupling TBD) |

- Full timeline & Decision Records: [docs/development-history/timeline.md](docs/development-history/timeline.md) | [docs/development-history/design-decisions.md](docs/development-history/design-decisions.md) | [CHANGELOG.md](CHANGELOG.md)

---

## 6. Key Links & Repository Navigation / 주요 링크 / 主要リンク

- **Wokwi Simulations:**
  - Stage 1 – Initial two-board demo (`Demo-1`, archived): https://wokwi.com/projects/480097044793910273 → [simulation/wokwi-demo1/](simulation/wokwi-demo1/)
  - Stage 2 – Independent input-side board (`input`, archived): https://wokwi.com/projects/480317286008085505 → [simulation/wokwi-input-test/](simulation/wokwi-input-test/)
  - Stage 2 – Independent output-side board (archived): https://wokwi.com/projects/480317243630920705 → [simulation/wokwi-output-test/](simulation/wokwi-output-test/)
  - **Stage 3 – Final single-Arduino build (`Final one`, Current):** https://wokwi.com/projects/480946866927629313 → [simulation/wokwi-current/](simulation/wokwi-current/)
- **3D Robotics Physics Simulation (MuJoCo + Blender CAD):**
  - Interactive MuJoCo Studio simulation, CAD meshes, and preview: [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)
- **Firmware:**
  - Final single-board firmware (derived from Wokwi `480946866927629313` with release-phase scoring & sensor-arming fixes): [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino)
  - Untouched Wokwi final snapshot: [simulation/wokwi-current/sketch.ino](simulation/wokwi-current/sketch.ino)
  - Recovered historical prototypes: [firmware/prototypes/](firmware/prototypes/)
- **Mechanical Design:** [docs/mechanical/mechanical-overview.md](docs/mechanical/mechanical-overview.md)
- **Electronics & Safety:** [docs/electronics/system-architecture.md](docs/electronics/system-architecture.md) | [docs/electronics/safety-checklist.md](docs/electronics/safety-checklist.md)
- **Physical BOM (Excel & CSV):** [docs/bom/BOM-notes.md](docs/bom/BOM-notes.md) | [Crane_Game_Arduino_BOM_KR_JP.xlsx](docs/bom/Crane_Game_Arduino_BOM_KR_JP.xlsx) | [Crane_Game_Arduino_BOM_JP_Submission.xlsx](docs/bom/Crane_Game_Arduino_BOM_JP_Submission.xlsx) | [BOM_KR_JP.csv](docs/bom/BOM_KR_JP.csv)
- **Chronological Original Documents Archive (2026-10-11 ~ 2026-11-03):** [docs/archive/INDEX.md](docs/archive/INDEX.md) (design plans, posters, Tinkercad 7-seg prototype, KR/JP control flowcharts, Plan A JP docs)
- **Hardware Validation Tests:** [tests/integration-test.md](tests/integration-test.md)
- **Unresolved Items & Missing Source Files:** [OPEN_ISSUES.md](OPEN_ISSUES.md)

---

## 7. Design Status & Project Progress (2026-12-05) / 설계 확정 상태 및 진행 단계

### 7.1 Confirmed vs. Temporary vs. Pending Classification
| Status | Item / 항목 | Details / 세부 내용 |
|---|---|---|
| **CONFIRMED** | X/Y축 조이스틱 직접 구동 | 조이스틱 입력 방향에 따라 정/역방향 구동, 중립 시 즉시 정지, 이동 범위 제한은 기계적 스토퍼 사용 |
| **CONFIRMED** | 가상 위치 추적·자동 복귀 미구현 | 소프트웨어 가상 좌표 계산/저장, 이동 거리 기반 위치 시스템, 자동 중앙/원점 복귀(Auto-Homing) 미구현 (`DR-010`) |
| **CONFIRMED** | Z축 고정 시간 제어 방식 | `millis()` 기반 고정 시간 제어 (`Z_DOWN_TIME`, `Z_UP_TIME` 상단 상수로 관리) |
| **TEMPORARY** | 기존 Z축 `700 ms` 설정값 | 현재 코드의 `700 ms`는 임시값이며 검증된 최종 사양이 아님 (부품 수령 후 실험으로 결정) |
| **PENDING** | 실제 모터 사양 및 L298N 적합성 | 팀원 도면·모터 사양(정격 전압/전류, 기동/스톨 전류, L298N 전류 허용 범위, 발열, 전원 공급 조건) 확보 후 판단 |
| **PENDING** | 실제 Z축 하강 및 상승 시간 | 실물 부품 수령 후 작동 실험(`TST-MOT-03`)으로 최종 시간 결정 |
| **PENDING** | 솔레노이드 반복 작동 신뢰성 및 발열 | 장시간 연속 작동을 핵심 문제로 단정하지 않되, 실험 전 발열 없음 확정 금지 — 반복 작동 실험(`TST-SOL-03`)으로 검증 |
| **PENDING** | 실제 제작 후 최종 성능 검증 | 모터 이동 방향·속도, Z축 시간, 솔레노이드 신뢰성, 센서 정확도, 전원 안정성 실기 검증 |

### 7.2 Three-Stage Project Progress / 프로젝트 진행 단계
1. **설계 및 소프트웨어 구현 완료:** 단일 Arduino Uno R3 핀 맵, `millis()` 비동기 상태 머신 펌웨어(`firmware/current/claw_machine.ino`), Wokwi 4단계 시뮬레이션 및 MuJoCo 3D 시뮬레이션, 제어·설계 문서 정렬 완료.
2. **실제 부품 수령 후 검증 필요:** 실제 모터 정격/기동/스톨 전류 및 L298N 적합성 확인, Z축 하강/상승 시간(`Z_DOWN_TIME`/`Z_UP_TIME`) 실험, 솔레노이드 반복 작동 신뢰성 및 발열 실험, TCRT5000 극성/감도 및 릴레이 극성 확인.
3. **실제 기계 조립 후 검증 필요:** X/Y/Z 기계적 스토퍼 동작, 실제 이동 방향·구동 속도, 센서 득점 정확도, 전원 공급 안정성 및 전체 통합 테스트(`tests/integration-test.md`).

---

## 8. Current Limitations & Safety Notes / 현재 한계 및 안전 주의사항 / 現在の制約・安全上の注意

- **No Z-axis position feedback:** Fixed-time Z control (`700 ms` **TEMPORARY** placeholder) cannot sense physical end-stops; mechanical stops and experimental timing calibration are mandatory.
- **Solenoid repeated-operation & thermal verification pending:** Real gameplay does not run the solenoid continuously for long periods, so excessive continuous-duty countermeasures are not treated as the primary blocker; however, repeated-operation reliability and heating must still be verified experimentally (`TST-SOL-03`) after parts arrival.
- **L298N suitability pending actual motor specs:** Do not assume L298N is sufficient until rated voltage, rated current, startup/stall current, thermal dissipation, and power supply conditions are verified against the actual DC geared motors.
- **No certified emergency stop:** The current design does not include a hardware E-stop switch.
- **External power mandatory:** Never power DC motors or the solenoid from the Arduino 5V rail; verify inductive flyback protection and common ground.
- **Simulation vs. physical hardware:** Wokwi and MuJoCo simulations verify logic/kinematics only; all physical tests in `tests/` remain `Not tested` until parts arrival and assembly.

See [docs/electronics/safety-checklist.md](docs/electronics/safety-checklist.md) and [OPEN_ISSUES.md](OPEN_ISSUES.md) for the complete list.
