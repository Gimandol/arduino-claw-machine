# Z-Axis Lifting Mechanism / Z축 승강 기구 / Z軸昇降機構

## Purpose / 목적 / 目的
**KR:** 클로를 미리 정해진 높이까지 하강시켰다가 다시 상단으로 복귀시킨다.
**JP:** 爪を所定の下降高さまで下げ、その後上部位置へ復帰させる。

## Mechanical Concept / 기구 구성 / 機構構成
- **Transmission:** `112` `ギアードモーター 540` ×1 (`113 モーターブラケット 540用`, `04 板2` 장착, `L298N #2` Ch A 구동) + `120 糸巻`(권취 드럼) + `119 ワイヤー`(와이어)로 클로·솔레노이드 어셈블리를 현수·권취.
- **Control Method (Current):** 리미트 스위치를 제거하고 미리 설정한 시간(`Z_DOWN_TIME`, `Z_UP_TIME`, 초기 테스트값 `700 ms` **TEMPORARY**)으로 구동하는 오픈루프 시간 제어 방식.

## Known Engineering Limitations / 공학적 한계 및 주의사항 / 工学的制約・注意事項
- **No Position Feedback:** 엔코더나 리미트 스위치가 없으므로 컨트롤러는 실제 Z축 높이를 알지 못한다.
- **Drift Factors:** 모터 부하, 전원 전압 변동, 기구 마찰에 따라 동일 시간 구동 시 이동 거리가 달라질 수 있다.
- **Solenoid Cable Routing:** `127 ソレノイド`가 `119 ワイヤー` 끝단에 매달려 승강하므로, 솔레노이드 전원선이 `120 糸巻` 드럼에 감기지 않도록 유연한 실리콘/코일 케이블 라우팅 대책이 필요하다.
- **Mandatory Mitigations:**
  1. 실기 조립 후 반드시 저위험 조건에서 `Z_DOWN_TIME`과 `Z_UP_TIME`을 실측 보정할 것(`TST-MOT-03`).
  2. 와이어 엉킴·과권취(Overtravel) 방지 가이드를 드럼 주변에 고려할 것.
  3. `ギアードモーター 540`의 실제 정격·스톨 전류를 확인하고 L298N 적합성을 검증할 것([motor-driver.md](../electronics/motor-driver.md)).
