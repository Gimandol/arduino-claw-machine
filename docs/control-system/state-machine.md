# Firmware State Machine / 펌웨어 상태 머신 / ファームウェア状態遷移

## State Definitions / 상태 정의 / 状態定義

```cpp
enum GameState {
  WAIT_START,
  READY,
  GRABBED,
  RELEASE_DOWN,
  RELEASE_UP,
  GAME_OVER
};
```

| State | Motors X/Y | Motor Z | Solenoid (`D13`) | `GRAB/RELEASE` (`D3`) | Scoring Sensors |
|---|---|---|---|---|---|
| `WAIT_START` | Stopped | Stopped | OFF | Ignored | Disabled |
| `READY` | Joystick enabled | Stopped | OFF | Transitions to `GRABBED` | Active (once armed) |
| `GRABBED` | Joystick enabled | Stopped | **Continuous ON** | Transitions to `RELEASE_DOWN` | Active (once armed) |
| `RELEASE_DOWN` | Stopped | Down (`Z_DOWN_TIME`) | OFF | Ignored | Active (once armed) |
| `RELEASE_UP` | Stopped | Up (`Z_UP_TIME`) | OFF | Ignored | Active (once armed) |
| `GAME_OVER` | Stopped | Stopped | **OFF** | Ignored (`START` restarts) | Disabled |

## Non-Blocking Loop Order / 논블로킹 메인 루프 순서
1. Read and debounce `START` and `GRAB/RELEASE` buttons once per loop.
2. Update `millis()` game timer; if expired, immediately transition to `GAME_OVER` (highest priority).
3. Update joystick X/Y motor control (`READY` and `GRABBED` only).
4. Handle `GRAB/RELEASE` button edge (`handleGrabRelease()`).
5. Advance timed Z-axis state (`updateZAxis()`).
6. Read and process scoring sensors (`updateSensors()`).
7. Refresh LCD only on changed values (`updateLCD()`).
8. Emit periodic Serial debug status (`updateSerial()`).
