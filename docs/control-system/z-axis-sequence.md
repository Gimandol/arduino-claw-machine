# Z-Axis Sequence / Z축 승강 시퀀스 / Z軸昇降シーケンス

## Sequence Behavior / 시퀀스 동작 / シーケンス動作
1. Triggered when `GRAB/RELEASE` (`D3`) is pressed a second time in `GRABBED`.
2. Solenoid turns **OFF** immediately, X/Y motors stop, and state becomes `RELEASE_DOWN`.
3. Z-axis motor drives downward (`Z_IN1=HIGH, Z_IN2=LOW` — verify direction on hardware) for `Z_DOWN_TIME` (`700 ms` initial placeholder).
4. Z-axis motor stops briefly/transitions to `RELEASE_UP` and drives upward (`Z_IN1=LOW, Z_IN2=HIGH`) for `Z_UP_TIME` (`700 ms` initial placeholder).
5. Upon completion, Z-axis motor stops and state returns to `READY`.

## Priority & Limitations / 우선순위 및 한계
- **Timer Priority:** If the 60 s game timer expires mid-sequence, Z-axis stops immediately and enters `GAME_OVER`.
- **Open-Loop Warning:** `700 ms` is an initial simulation/test constant, **not** a mechanically calibrated value. Physical calibration and mechanical end-stops are mandatory.
