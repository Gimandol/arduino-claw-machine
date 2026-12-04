# Solenoid & Relay Control / 솔레노이드 및 릴레이 제어 / ソレノイド・リレー制御

## 1. Electrical Interface / 전기적 연결 / 電気接続
- **Control Pin:** Arduino `D13` → Relay Module `IN`
- **Load:** External Solenoid powered by dedicated External Solenoid DC Power Supply through relay contacts.
- **Verify Trigger Polarity:** 릴레이 모듈이 Active HIGH인지 Active LOW인지 실물 테스트 후 펌웨어의 `RELAY_ON_STATE` / `RELAY_OFF_STATE`를 맞춘다.

## 2. Operational Requirement / 동작 요구사항 / 動作要件
- **Continuous Energization in `GRABBED`:** 1차 GRAB/RELEASE 버튼 입력 시 솔레노이드를 ON하고, 2차 버튼 입력(또는 60초 게임 종료)까지 **연속 ON 상태를 유지**한다. (초기 테스트의 500 ms 단발 펄스 방식은 폐기됨.)

## 3. Mandatory Hardware Safety Verifications / 필수 안전 검증 항목 / 必須安全確認事項
1. **Continuous-Duty Thermal Rating (연속 통전 정격):** 간헐 구동(Intermittent-duty) 전용 솔레노이드를 수십 초간 연속 통전하면 코일이 과열·소손될 수 있다. 실제 솔레노이드의 정격 전압·전류·통전율(Duty Cycle) 및 표면 온도 상승을 반드시 실측 검증해야 한다.
2. **Inductive Load Flyback Protection (역기전력 보호):** 솔레노이드는 유도성 부하이므로 OFF 시 큰 역기전력이 발생한다. 릴레이 모듈/솔레노이드 어셈블리에 보호 회로가 내장되어 있는지 확인하고, 없다면 코일 정격에 맞는 플라이백 다이오드(Flyback Diode)를 극성에 맞게 병렬 장착한다.
3. **Relay Contact Rating:** 릴레이 접점이 실제 솔레노이드의 DC 유도 부하 전압·전류를 안전하게 개폐할 수 있는지 확인한다.
