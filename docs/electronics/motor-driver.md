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

## 3. Practical Limitations of L298N / L298N의 실무적 한계 / L298Nの実用上の注意点
- **Voltage Drop (전압 강하):** 바이폴라 트랜지스터(BJT) 구조 특성상 약 1.8–3.2 V 이상의 내부 전압 강하가 발생하므로, 실제 모터 단자 전압이 공급 전압보다 낮아집니다.
- **Heat Generation (발열):** 전압 강하 × 전류만큼 열이 발생하므로 방열판 확보 및 통풍 배치가 필요합니다.
- **Startup & Stall Current (기동·스톨 전류):** 모터 정격 전압이 같다고 해서 L298N과 호환된다고 단정하면 안 됩니다. 실제 DC 기어드 모터의 정격 전류·기동 전류·스톨 전류를 측정하여 L298N 연속/피크 전류 한계 이내인지 반드시 비교해야 합니다.
- **External Power:** 모터 전원은 반드시 외부 DC 전원을 사용하며 Arduino 5V 핀에 연결하지 마세요.
