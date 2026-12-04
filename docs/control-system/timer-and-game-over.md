# Timer & Game-Over Handling / 타이머 및 게임 종료 처리 / タイマ・ゲーム終了処理

## Non-Blocking Countdown / 논블로킹 카운트다운
- `GAME_TIME = 60000 ms` (60 seconds), tracked via `millis() - gameStartMillis`.
- Game-time expiration has the **highest priority** in `loop()`.

## LCD Format / LCD 표시 형식
```text
TIME: 55 sec
SCORE: 000030
```
- `LiquidCrystal_I2C lcd(0x27, 16, 2);` (`0x27` provisional; verify against `0x3F`).
- Only rewrite LCD when displayed remaining seconds, score, or state changes to avoid flicker.

## Game-Over Safety Shutdown / 게임 종료 시 안전 정지
When `elapsed >= GAME_TIME`:
1. Transition immediately to `GAME_OVER`.
2. Stop X, Y, and Z motors (`stopAllMotors()`).
3. Turn solenoid **OFF** (`setSolenoid(false)`) — never leave solenoid energized after game end.
4. Ignore joystick and `GRAB/RELEASE` inputs.
5. Display final score on LCD and play end-of-game buzzer tone.
6. Allow `START` (`D2`) to begin a fresh game.
