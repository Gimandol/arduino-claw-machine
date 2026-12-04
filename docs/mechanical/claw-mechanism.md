# Claw / Gripper Mechanism / 클로(집게) 기구 / 爪（グリッパ）機構

## Design Evolution / 설계 변천 / 設計変遷
1. **Phase 1 (Early Mechanical Concept):** 알루미늄 소재 기반 집게 구조 및 서보(Servo) 구동 방식 검토.
2. **Current Electrical/Control Direction:** 릴레이(`D13`)로 제어되는 솔레노이드(Solenoid)를 사용하여 `GRABBED` 상태 동안 연속 ON 유지, 2차 버튼 입력 시 OFF하여 해제하는 개념.

## Mechanical Coupling Verification Required / 기구 결합 검증 필요 / 機構結合の検証要
- **KR:** 솔레노이드의 직선 운동(Pull/Push)이 실제 클로의 개폐 동작으로 어떻게 전달되는지(링크 기구, 복귀 스프링, 전자석/래치 여부 등)는 아직 물리적 도면으로 확정되지 않았습니다.
- **JP:** ソレノイドの直線動作が実際の爪の開閉機構にどのように伝達されるか（リンク機構・復帰ばね等）は、実機図面での最終確認が必要です。
- **Continuous Duty Check:** 현재 게임 로직은 `GRABBED` 상태에서 솔레노이드를 연속 통전하므로, 기구적 유지력과 솔레노이드 발열 정격을 함께 검증해야 합니다.
