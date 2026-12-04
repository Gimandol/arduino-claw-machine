# Joystick Control / 조이스틱 제어 / ジョイスティック制御

## Input Specification / 입력 사양 / 入力仕様
- **Pins:** `A0` (`HORZ`, X-axis), `A1` (`VERT`, Y-axis) — 10-bit ADC (`0`–`1023`, nominal center `~512`).
- **Active States:** Enabled in `READY` and `GRABBED`; motors forced stopped in `WAIT_START`, `RELEASE_DOWN`, `RELEASE_UP`, and `GAME_OVER`.

## Dead-Zone Logic / 데드존 처리 / デッドゾーン処理
- 조이스틱 중립 오차로 인한 미세 오동작을 막기 위해 중심(`512`) 기준 데드존(예: `±120`, 즉 `< 392` 또는 `> 632`)을 적용한다.
- 중립 범위 내에서는 해당 축의 L298N `IN1`/`IN2`를 모두 `LOW`로 두어 모터를 정지한다.
- **Calibration Required:** 실제 조이스틱 모듈의 중립 오프셋과 모터 회전 방향(`IN1/IN2` 극성)은 실기 테스트(`tests/joystick-test.md`, `tests/motor-test.md`)에서 확인 후 조정한다.
