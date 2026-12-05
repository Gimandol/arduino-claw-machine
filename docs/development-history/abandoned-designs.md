# Abandoned & Superseded Designs / 폐기·대체된 설계 기록 / 廃止・代替された設計履歴

> **KR:** 아래 설계들은 개발 과정에서 실제로 검토·실험되었으나 현재 설계 방향에서는 대체되었거나 보류된 항목들입니다. 향후 참고 및 회귀 방지를 위해 삭제하지 않고 보존합니다.
>
> **JP:** 以下の設計は開発過程で実際に検討・実験されましたが、現行設計方針では代替または保留となった項目です。今後の参考および手戻り防止のため削除せず保存します。

---

## 1. Two-Arduino Uno R3 UART Architecture
- **Description:** Splitting the system into an Input Uno (joystick + buttons) and an Output Uno (motors/LEDs + LCD + relay + buzzer + limit switches) linked via `SoftwareSerial(3, 2)` at 9600 baud.
- **Evidence preserved:** [simulation/wokwi-input-test/](../../simulation/wokwi-input-test/) and [simulation/wokwi-output-test/](../../simulation/wokwi-output-test/).
- **Why superseded:** Pin optimization allowed all functions to fit on a single Arduino Uno R3 (`A3` spare, `D0/D1` free for USB Serial), removing UART framing/sync complexity.

## 2. Upper/Lower Limit Switches for Z-Axis Control
- **Description:** Earlier Korean flowchart (`크레인게임_제어플로우_한국어_편집본.docx`) and Wokwi Project B (`Z_UPPER=A2`, `Z_LOWER=A3`) used physical limit switches with timeout and simultaneous-activation fault checks.
- **Why superseded:** Removed from the current single-board pin allocation in favor of preset time-based Z-axis movement (`Z_DOWN_TIME`, `Z_UP_TIME`).
- **Trade-off:** Simplifies wiring/mounting but removes closed-loop end-stop sensing (documented in `OPEN_ISSUES.md`).

## 3. Wokwi Photoresistor (LDR) Scoring Sensors & Elastic Light-Shield Membranes
- **Description:** Early simulation used 3 LDR modules. To mitigate ambient light interference, a mechanical concept using two overlapping elastic membranes below each scoring hole was considered (a falling ball would push them apart to expose the LDR).
- **Why superseded:** Replaced by 3x TCRT5000 reflective IR sensor modules for physical hardware. Elastic membranes are **not implemented** and may be unnecessary with reflective IR sensing.

## 4. Motor-Direction Indicator LEDs (6 LEDs + 220Ω Resistors)
- **Description:** Wokwi Project B used 6 LEDs on `D2/D4`, `D7/D8`, `D10/D12` (plus a relay LED) to visualize motor directions without physical motors.
- **Why superseded:** Simulation-only substitute; replaced by 2x L298N drivers and 3x DC geared motors in physical hardware and excluded from the physical BOM.

## 5. Short 500 ms Solenoid Pulse
- **Description:** Early firmware concept triggered the solenoid relay for 500 ms.
- **Why superseded:** Incorrect for intended gameplay. Current logic keeps the solenoid continuously ON during `GRABBED` until the second GRAB/RELEASE press or `GAME_OVER`.

## 6. Early Servo-Actuated Aluminum Gripper Concept
- **Description:** Phase 1 mechanical discussions explored a servo-driven aluminum claw.
- **Status:** Superseded in the electrical design by a relay-controlled solenoid (`D13`), though the final physical solenoid-to-claw mechanical coupling still requires verification.

## 7. Virtual Coordinate Position Tracking & Auto-Centering / Auto-Homing (Rejected 2026-12-05)
- **Description:** Software-based virtual X/Y coordinate tracking, travel distance estimation, automatic center return, and automatic home-position return.
- **Why superseded (`[CONFIRMED]` 2026-12-05):** Confirmed not to be implemented. X/Y axes use direct joystick forward/reverse drive, stop immediately when the joystick is released, and rely on physical mechanical stoppers for travel limits (`DR-010`).
