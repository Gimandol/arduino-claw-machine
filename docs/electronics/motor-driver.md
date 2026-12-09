# Motor Driver System (L298N) / 모터 드라이버 시스템 / モータドライバ構成

## 1. Channel Allocation / 채널 배정 / チャネル割当
- **L298N Module #1:**
  - Channel A (`IN1=D7`, `IN2=D8`) → **X-axis DC geared motor**
  - Channel B (`IN3=D9`, `IN4=D10`) → **Y-axis DC geared motor**
- **L298N Module #2 (2026-12-09 Ch A + Ch B 병렬 연결 확정):**
  - Channel A + Channel B **병렬 연결** (`IN1+IN3 = D11`, `IN2+IN4 = D12`, `OUT1+OUT3` / `OUT2+OUT4` 결선) → **Z-axis DC geared motor** (허용 전류 연속 **`4 A`**, 피크 **`6 A`**)

## 2. Enable Pins (`ENA` / `ENB`) & Speed Policy
- 현재 펌웨어 설계는 PWM 가변 속도 제어가 아닌 **고정 속도(Fixed-speed) 구동**을 전제로 합니다.
- 실물 L298N 모듈의 `ENA`/`ENB` 점퍼가 장착되어 있는지, 별도 제어 핀이 필요한지 조립 전 반드시 확인해야 합니다.

## 3. L298N Suitability Review & Adopted Mitigations (2026-12-09) / L298N 적합성 검토 및 최소 변경 보호 대책
- **조립도·STEP 확인 사항:** 전체 조립도(`Crane Game`, `2026/11/15`) 및 STEP 어셈블리(`540k300_2.step`) 기준 구동 모터가 **Tamiya `540K300` (`AO-8037`, 감속비 `300:1`)** 계열로 확인되었다(`7.2 V` 공칭 `54–55 rpm`, 무부하 전류 **`1.2 A`**, 최대효율 토크 `48 kgf·cm`).
- **경고 (`540`급 모터 전류 용량):** 무부하 전류만 `1.2 A`이므로 부하 주행 및 끝단 구속(스톨) 시 `L298N` 단일 채널(`2 A` 연속 / `3 A` 피크) 허용치를 넘어 **열차단(Thermal Shutdown) 또는 IC 소손 위험**이 있다(특히 리미트 스위치 없는 X/Y 끝단 구속 시).
- **2026-12-09 채택된 최소 변경 보호 대책 (기존 `L298N` 유지):**
  1. **Z축 `L298N #2` 2채널 병렬 결선 (배선 추가):** 유휴 채널이던 Ch B를 Ch A와 병렬로 묶어(`IN1+IN3=D11`, `IN2+IN4=D12`, `OUT1+OUT3`·`OUT2+OUT4`) 부하가 가장 큰 Z축 허용 전류를 `2 A → 4 A`(피크 `6 A`)로 2배 확장한다.
  2. **펌웨어 1축 우선 구동 + `80 ms` 방향전환 데드타임 (`claw_machine.ino` 반영):** 대각선 입력 시 변위가 큰 1축만 구동해 `L298N #1` 동시 발열을 억제하고, 정↔역 급반전 시 `MOTOR_REVERSE_DEADTIME = 80 ms` 정지 구간을 두어 돌입 전류 충격을 완화한다.
  3. **시운전·운용 주의:** 실험실 안정화 전원으로 초기 테스트 시 전류 제한(`2.0–2.5 A`)을 걸어 확인하고, 실기 조작 시 프레임 끝단에 닿으면 즉시 조이스틱을 놓아 스톨 상태를 피한다. 만약 실기 테스트에서 `L298N #1` 발열이 과도하면 `L298N` 1개 추가(축당 병렬) 또는 대용량 드라이버(`BTS7960` 등)로 교체한다.
- 부품 수령 후 아래 6개 항목을 반드시 대조·검증한다:

| Verification Item / 확인 항목 | Status | Notes / 확인 내용 |
|---|---|---|
| **모터 정격 전압 (Rated Voltage)** | `PENDING` | 실제 X/Y/Z DC 기어드 모터 정격 전압 확인 |
| **정격 전류 (Rated Current)** | `PENDING` | 무부하 및 부하 구동 시 연속 전류 측정/확인 |
| **기동 및 스톨 전류 (Startup & Stall Current)** | `PENDING` | 기동 돌입 전류 및 프레임 끝단 구속 시 스톨 전류 확인 |
| **L298N 전류 허용 범위 (Current Rating)** | `PENDING` | L298N 채널당 연속/피크 전류 허용치와 비교 |
| **모터 구동 시 발열 (Thermal Dissipation)** | `PENDING` | BJT 구조 전압 강하(약 1.8–3.2 V 이상)에 따른 발열 및 방열판 온도 확인 |
| **전원 공급 조건 (Power Supply Conditions)** | `PENDING` | 외부 DC 전원 전압·전류 용량 및 X/Y 동시 구동 시 전압 강하 확인 |

- **External Power:** 모터 전원은 반드시 외부 DC 전원을 사용하며 Arduino 5V 핀에 연결하지 않는다.
- **Enable Pins (`ENA`/`ENB`):** 현재 펌웨어는 PWM 가변 속도가 아닌 고정 속도 구동을 전제로 하므로, 실물 모듈의 점퍼 장착 여부를 확인한다.
