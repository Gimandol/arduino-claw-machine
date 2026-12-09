# Claw / Gripper Mechanism / 클로(집게) 기구 / 爪（グリッパ）機構

## Design Evolution / 설계 변천 / 設計変遷
1. **Phase 1 (Early Mechanical Concept):** 알루미늄 소재 기반 집게 구조 및 서보(Servo) 구동 방식 검토.
2. **Current Assembly & Control Direction (2026-12-08 / STEP Verified 2026-12-09):** 조립도(`Crane Game`, `2026/11/15`) 및 STEP 어셈블리(`アーム-1`) 기준 **`127 ソレノイド` (STEP 상 더미 `模擬ソレノイド` `31.2×34.6×62.9 mm`) + 3발 링크식 클로(`10 クレーン1` ×1, `11 クレーン2` ×1, `12 クレーン3` ×3, `13 クレーン4` ×6, 상부 덮개 `フタ` ×1 `49×49×23 mm`, 내부 축 `syahuto` ×1 `φ12×30 mm`)** 구조로 확정. 릴레이(`D13`)로 솔레노이드를 `GRABBED` 상태 동안 연속 ON 유지하고 2차 버튼 입력 시 OFF하여 해제한다.
3. **Fabrication Shift:** 클로 부품(`10–13`)은 알루미늄 가공 복잡도 때문에 **3D 프린팅**으로 제작한다([fabrication-notes.md](fabrication-notes.md)).

## Received Physical Solenoid (`2026-12-09`) / 수령 솔레노이드 실물 사양 / 受領ソレノイド実物仕様
- **Model:** Takaha Kiko Push Solenoid **`CBS12400320`** (MonotaRO `40638439`, [photo](../../hardware/photos/solenoid_CBS12400320.jpg)).
- **Dimensions vs. STEP Dummy:** Frame `24 × 29 × 40 mm`, plunger `φ12 mm`, mass ~`148 g`, `4×M3` tapped mounting holes on both faces, `M3` threaded push bar + return spring, `10 mm` nominal (`16 mm` max) stroke. Smaller in width/height than the STEP dummy `模擬ソレノイド` (`31.2 × 34.6 × 62.9 mm`) and fits inside `フタ` (`49 × 49 × 23 mm`).
- **Physical Fit & Direction Check Required:** `10 クレーン1` / `11 クレーン2`의 `M3` 취부 홀 피치 정합성, 통전 시 플런저(인장)/푸시바(압출) 방향과 클로 개폐 방향 일치 여부, 및 DC 12 V 구동 시(`~1.80 N @ 10 mm`) 실제 공 파지력을 조립 후 검증해야 한다.

## Mechanical & Thermal Verification Required / 기구·열적 검증 필요 / 機構・熱的検証要
- **3D Print Heat Resistance:** `GRABBED` 상태에서 `127 ソレノイド`가 연속 통전되므로 발열에 의한 PLA 연화·변형을 피하기 위해 **`PETG` 또는 `ABS/ASA` 출력**을 권장한다.
- **Joint Clearances:** `13 クレーン4`(×6) 링크 회전 관절부는 FDM 출력 공차를 고려해 유격을 확보하고 와셔·록너트로 체결한다.
- **Repeated-Operation Reliability (`[PENDING]` `TST-SOL-03`):** 실물 수령 후 반복 작동 시 솔레노이드 발열 및 파지·해제 신뢰성을 검증한다([solenoid-control.md](../electronics/solenoid-control.md)).
