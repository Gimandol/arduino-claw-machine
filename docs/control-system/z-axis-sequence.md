# Z-Axis Sequence / Z축 승강 시퀀스 / Z軸昇降シーケンス

## Design Status / 설계 상태
- **[CONFIRMED]** Z축은 X/Y축과 달리 고정된 시간 기반(`millis()`) 오픈루프 방식으로 제어하며, 하강·상승 시간은 코드 상단 상수(`Z_DOWN_TIME`, `Z_UP_TIME`)로 관리한다.
- **[TEMPORARY]** 현재 코드에 설정된 `700 ms`는 **임시값이며 검증된 최종 사양이 아니다.**
- **[PENDING]** 실제 부품을 수령한 뒤 작동 실험(`TST-MOT-03`)을 통해 하강 및 상승 시간을 최종 결정한다.

## Sequence Behavior / 시퀀스 동작 / シーケンス動作
1. Triggered when `GRAB/RELEASE` (`D3`) is pressed a second time in `GRABBED`.
2. Solenoid turns **OFF** immediately, X/Y motors stop, and state becomes `RELEASE_DOWN`.
3. Z-axis motor drives downward (`Z_DOWN=HIGH, Z_UP=LOW` — verify direction on hardware) for `Z_DOWN_TIME` (`700 ms` **[TEMPORARY]** placeholder).
4. Transitions to `RELEASE_UP` and drives upward (`Z_DOWN=LOW, Z_UP=HIGH`) for `Z_UP_TIME` (`700 ms` **[TEMPORARY]** placeholder).
   - *Hardware Check Note:* Currently `updateZAxis()` switches directly from `Z_DOWN` to `Z_UP` without an intermediate dead-time pause; observe mechanical/electrical shock on physical hardware during `TST-MOT-03`.
5. Upon completion, Z-axis motor stops and state returns to `READY`.

## Priority & Limitations / 우선순위 및 한계
- **Timer Priority:** If the 60 s game timer expires mid-sequence, Z-axis stops immediately and enters `GAME_OVER`.
- **Open-Loop Warning:** `700 ms` is an uncalibrated **[TEMPORARY]** placeholder, **not** a verified specification. Experimental determination on physical hardware and mechanical end-stops are mandatory.
