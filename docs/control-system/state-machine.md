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

## Non-Blocking Loop Order / 논블로킹 메인 루프 순서 (`claw_machine.ino`)
1. Read and debounce `START` (`D2`) and `GRAB/RELEASE` (`D3`) buttons (`buttonPressed()`), calling `startGame()` or `handleGrabRelease()` on valid press.
2. Update `millis()` game timer (`updateGameTimer()`); if expired, immediately transition to `GAME_OVER` (highest priority).
3. When `gameState != GAME_OVER`:
   - Advance timed Z-axis state (`updateZAxis()`).
   - Update direct joystick X/Y motor control (`updateJoystick()`, active in `READY` and `GRABBED` only; no virtual coordinates or auto-homing).
   - Read and process scoring sensors (`updateSensors()`, armed via `scoreSensorsArmed`).
4. Refresh LCD at 200 ms intervals (`updateLCD()`).
5. Emit periodic Serial debug status at 500 ms intervals (`updateSerial()`).
