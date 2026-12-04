# X/Y Gantry Mechanism / X·Y축 갠트리 기구 / X・Y軸ガントリー機構

## Purpose / 목적 / 目的
**KR:** 조이스틱 입력에 따라 클로 캐리지를 수평 평면(X, Y)에서 수동 위치 결정한다.
**JP:** ジョイスティック入力に応じて爪キャリッジを水平面（X・Y方向）で手動位置決めする。

## Design Elements / 설계 요소 / 設計要素
- **Drive Mechanism:** 벨트 구동 또는 동등한 직선 운동 전달 기구 검토 (정확한 벨트 피치·풀리 규격은 도면 확정 후 기입).
- **Actuators:** DC 기어드 모터 2개 (`L298N #1` Ch A = X축, Ch B = Y축).
- **Guides & Frame Stiffness:** 학교 지급 알루미늄 바/앵글/채널을 볼트·너트로 체결하여 조립 후 직각도와 장력을 조정 가능하게 설계.
- **Mechanical Travel Limits:** 현재 단일 보드 핀 배치에는 X/Y 리미트 스위치가 없으므로, 프레임 양단에 물리적 스토퍼(Mechanical End-Stop)를 반드시 배치하고 조작 시 과부하(스톨)를 주의해야 한다.

## Open Items / 미확정 항목 / 未確定事項
- Exact X/Y travel stroke (mm)
- Belt & pulley / leadscrew specification
- Motor shaft-to-pulley coupling dimensions
