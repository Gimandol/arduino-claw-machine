# Motor Driver System (L298N) / 모터 드라이버 시스템 / モータドライバ構成

## 1. Channel Allocation / 채널 배정 / チャネル割当
- **L298N Module #1:**
  - Channel A (`IN1=D7`, `IN2=D8`) → **X-axis DC geared motor**
  - Channel B (`IN3=D9`, `IN4=D10`) → **Y-axis DC geared motor**
- **L298N Module #2:**
  - Channel A (`IN1=D11`, `IN2=D12`) → **Z-axis DC geared motor**
  - Channel B → **Unused**

## 2. Enable Pins (`ENA` / `ENB`) & Speed Policy
- 현재 펌웨어 설계는 PWM 가변 속도 제어가 아닌 **고정 속도(Fixed-speed) 구동**을 전제로 합니다.
- 실물 L298N 모듈의 `ENA`/`ENB` 점퍼가 장착되어 있는지, 별도 제어 핀이 필요한지 조립 전 반드시 확인해야 합니다.

## 3. L298N Suitability Review (`[PENDING]` Actual Motor Specs) / L298N 적합성 검토
- **조립도 확인 사항 (2026-12-08):** 전체 조립도(`Crane Game`, `2026/11/15`) 부품 목록(`112`)에서 구동 모터가 **`ギアードモーター 540` ×3**으로 확인되었다.
- **경고 (`540`급 모터 전류 용량):** 일반적인 540급 DC 기어드 모터는 부하·기동·스톨 전류가 **수 A ~ 10 A 이상**에 달할 수 있어 `L298N`(채널당 연속 `2 A` / 피크 `3 A`)으로 직접 구동 시 **열차단(Thermal Shutdown) 또는 IC 소손 위험**이 크다(특히 리미트 스위치 없는 X/Y 끝단 구속 시).
- **중요:** 실제 `540` 기어드 모터의 정확한 형번·정격 전압·무부하/부하/스톨 전류를 확인하기 전까지는 **L298N이 충분하다고 단정하지 않는다.** 만약 실측 또는 데이터시트 기준 연속/기동 전류가 `2 A`를 초과하면 대용량 드라이버(예: `BTS7960` 또는 릴레이 H브리지 등)로 교체를 검토한다.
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
