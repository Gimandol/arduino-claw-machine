# Joystick Control / 조이스틱 제어 / ジョイスティック制御

## Input Specification / 입력 사양 / 入力仕様
- **Pins:** `A0` (`HORZ`, X-axis), `A1` (`VERT`, Y-axis) — 10-bit ADC (`0`–`1023`, nominal center `~512`).
- **Active States:** Enabled in `READY` and `GRABBED`; motors forced stopped in `WAIT_START`, `RELEASE_DOWN`, `RELEASE_UP`, and `GAME_OVER`.

## 2026-12-05 Confirmed Control Policy / 확정 제어 방침 [CONFIRMED]
- **Direct Joystick Drive (직접 구동):** X축과 Y축은 조이스틱 입력 방향에 따라 해당 모터를 정방향 또는 역방향으로 단순 구동하며, 조이스틱을 놓아 중립 범위로 돌아오면 즉시 정지한다.
- **No Virtual Coordinates, Auto-Homing, or Separate Stoppers (가상 좌표·자동 복귀·별도 스토퍼 없음):** 소프트웨어적인 위치 좌표 계산/저장, 이동 거리 기반 가상 위치 시스템, 자동 중앙 복귀 및 자동 원점 복귀(Auto-Homing) 기능은 구현하지 않으며, 별도의 기계적 스토퍼나 리미트 스위치도 두지 않는다. (조이스틱 조작 및 프레임 구조 한계에 의해 이동이 제한되므로 끝단 구속/스톨 주의 필요)

## 2026-12-09 L298N Protection Policy / L298N 보호를 위한 조이스틱 구동 보완 [CONFIRMED]
- **1축 우선 구동 (1-Axis Priority):** 대각선 입력(`X`와 `Y` 동시 임계값 초과) 시 중심값(`JOY_CENTER = 512`) 대비 변위가 더 큰 **1축만 구동**하여 `L298N #1`의 동시 발열 및 전류 부담을 줄인다.
- **방향전환 데드타임 (`MOTOR_REVERSE_DEADTIME = 80 ms`):** 정방향↔역방향 급반전 시 `80 ms` 동안 해당 축 출력을 모두 `LOW`로 유지한 뒤 반전 구동하여 역기전력·돌입 전류 충격을 완화한다.

## Dead-Zone Logic / 데드존 처리 / デッドゾーン処理
- 조이스틱 중립 오차로 인한 미세 오동작을 막기 위해 `claw_machine.ino` 상단 상수 `JOY_LOW = 350`, `JOY_HIGH = 670`을 사용한다.
  - `< 350`: 해당 축 역방향(또는 `Y_FORWARD`) 구동
  - `350 ~ 670` (중립): 해당 축 L298N `IN1`/`IN2`를 모두 `LOW`로 유지하여 모터 정지
  - `> 670`: 해당 축 정방향(또는 `Y_BACKWARD`) 구동
- **Calibration Required `[PENDING]`:** 실제 조이스틱 모듈의 중립 오프셋과 모터 회전 방향(`IN1/IN2` 극성)은 실기 테스트(`tests/joystick-test.md`, `tests/motor-test.md`)에서 확인 후 조정한다.
