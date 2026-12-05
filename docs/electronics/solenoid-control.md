# Solenoid & Relay Control / 솔레노이드 및 릴레이 제어 / ソレノイド・リレー制御

## 1. Electrical Interface / 전기적 연결 / 電気接続
- **Control Pin:** Arduino `D13` → Relay Module `IN`
- **Load:** External Solenoid powered by dedicated External Solenoid DC Power Supply through relay contacts.
- **Verify Trigger Polarity `[PENDING]`:** 릴레이 모듈이 Active HIGH인지 Active LOW인지 실물 테스트(`TST-SOL-01`) 후 `claw_machine.ino` 상단의 `RELAY_ACTIVE_LOW` (`false` = Active HIGH, `true` = Active LOW) 값을 맞춘다.

## 2. Operational Requirement & Thermal Policy (2026-12-05) / 동작 요구사항 및 발열 평가
- **Gameplay Duty:** 1차 GRAB/RELEASE 버튼 입력 시 솔레노이드를 ON하고(`GRABBED`), 2차 버튼 입력(또는 60초 게임 종료) 시 OFF한다.
- **2026-12-05 Thermal Assessment Policy:** 실제 게임 플레이에서는 솔레노이드가 장시간 연속 작동하는 구조가 아니므로, 장시간 연속 통전을 전제로 한 과도한 발열 대책을 설계의 핵심 문제로 취급하지 않는다.
- **Verification Required `[PENDING]`:** 단, 실제 실험 결과가 없는 상태에서 발열 문제가 없다고 확정하지 않는다. 실제 부품을 수령한 뒤 반복 작동 실험(`TST-SOL-03`)을 통해 발열과 작동 신뢰성을 확인하고, 실제 작동 조건에 맞춰 최종 사용 가능성을 판단한다.

## 3. Hardware Safety Verifications `[PENDING]` / 필수 안전 검증 항목
1. **Repeated-Operation Reliability & Thermal Check (`TST-SOL-03`):** 실제 게임 사용 주기에 맞춘 반복 작동 시 코일 온도 상승 및 파지/해제 신뢰성을 실측 확인한다.
2. **Inductive Load Flyback Protection (역기전력 보호):** 솔레노이드는 유도성 부하이므로 OFF 시 큰 역기전력이 발생한다. 릴레이 모듈/솔레노이드 어셈블리에 보호 회로가 내장되어 있는지 확인하고, 없다면 코일 정격에 맞는 플라이백 다이오드(Flyback Diode)를 극성에 맞게 병렬 장착한다.
3. **Relay Contact Rating:** 릴레이 접점이 실제 솔레노이드의 DC 유도 부하 전압·전류를 안전하게 개폐할 수 있는지 확인한다.
