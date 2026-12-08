# Claw / Gripper Mechanism / 클로(집게) 기구 / 爪（グリッパ）機構

## Design Evolution / 설계 변천 / 設計変遷
1. **Phase 1 (Early Mechanical Concept):** 알루미늄 소재 기반 집게 구조 및 서보(Servo) 구동 방식 검토.
2. **Current Assembly & Control Direction (2026-12-08):** 조립도(`Crane Game`, `2026/11/15`) 기준 **`127 ソレノイド` + 3발 링크식 클로(`10 クレーン1` ×1, `11 クレーン2` ×1, `12 クレーン3` ×3, `13 クレーン4` ×6)** 구조로 확정. 릴레이(`D13`)로 솔레노이드를 `GRABBED` 상태 동안 연속 ON 유지하고 2차 버튼 입력 시 OFF하여 해제한다.
3. **Fabrication Shift:** 클로 부품(`10–13`)은 알루미늄 가공 복잡도 때문에 **3D 프린팅**으로 제작한다([fabrication-notes.md](fabrication-notes.md)).

## Mechanical & Thermal Verification Required / 기구·열적 검증 필요 / 機構・熱的検証要
- **3D Print Heat Resistance:** `GRABBED` 상태에서 `127 ソレノイド`가 연속 통전되므로 발열에 의한 PLA 연화·변형을 피하기 위해 **`PETG` 또는 `ABS/ASA` 출력**을 권장한다.
- **Joint Clearances:** `13 クレーン4`(×6) 링크 회전 관절부는 FDM 출력 공차를 고려해 유격을 확보하고 와셔·록너트로 체결한다.
- **Repeated-Operation Reliability (`[PENDING]` `TST-SOL-03`):** 실물 수령 후 반복 작동 시 솔레노이드 발열 및 파지·해제 신뢰성을 검증한다([solenoid-control.md](../electronics/solenoid-control.md)).
