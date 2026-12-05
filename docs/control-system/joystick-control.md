# Joystick Control / 조이스틱 제어 / ジョイスティック制御

## Input Specification / 입력 사양 / 入力仕様
- **Pins:** `A0` (`HORZ`, X-axis), `A1` (`VERT`, Y-axis) — 10-bit ADC (`0`–`1023`, nominal center `~512`).
- **Active States:** Enabled in `READY` and `GRABBED`; motors forced stopped in `WAIT_START`, `RELEASE_DOWN`, `RELEASE_UP`, and `GAME_OVER`.

## 2026-12-05 Confirmed Control Policy / 확정 제어 방침 [CONFIRMED]
- **Direct Joystick Drive (직접 구동):** X축과 Y축은 조이스틱 입력 방향에 따라 해당 모터를 정방향 또는 역방향으로 단순 구동하며, 조이스틱을 놓아 중립 범위로 돌아오면 즉시 정지한다.
- **No Virtual Coordinates or Auto-Homing (가상 좌표·자동 복귀 미구현):** 소프트웨어적인 위치 좌표 계산/저장, 이동 거리 기반 가상 위치 시스템, 자동 중앙 복귀 및 자동 원점 복귀(Auto-Homing) 기능은 구현하지 않는다.
- **Mechanical Travel Limits (기계적 스토퍼):** X/Y축 이동 범위 제한은 소프트웨어 좌표 계산이 아니라 기구 양단의 기계적 스토퍼(Mechanical Stopper)를 활용한다.

## Dead-Zone Logic / 데드존 처리 / デッドゾーン処理
- 조이스틱 중립 오차로 인한 미세 오동작을 막기 위해 `claw_machine.ino` 상단 상수 `JOY_LOW = 350`, `JOY_HIGH = 670`을 사용한다.
  - `< 350`: 해당 축 역방향(또는 `Y_FORWARD`) 구동
  - `350 ~ 670` (중립): 해당 축 L298N `IN1`/`IN2`를 모두 `LOW`로 유지하여 모터 정지
  - `> 670`: 해당 축 정방향(또는 `Y_BACKWARD`) 구동
- **Calibration Required `[PENDING]`:** 실제 조이스틱 모듈의 중립 오프셋과 모터 회전 방향(`IN1/IN2` 극성)은 실기 테스트(`tests/joystick-test.md`, `tests/motor-test.md`)에서 확인 후 조정한다.
