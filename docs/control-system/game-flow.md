# Game Flow Specification (Current) / 게임 흐름 사양(최신) / ゲーム進行仕様（現行）

> **Historical Note:** This specification **supersedes** the earlier Phase 2 Korean flowchart (`크레인게임_제어플로우_한국어_편집본.docx`), which used limit switches and a different GRAB/RELEASE sequence.

## Current Player Interaction Flow / 현재 플레이어 조작 흐름 / 現行プレイ手順

1. **Wait for Start (`WAIT_START`):**
   - All motors OFF, solenoid OFF. LCD displays ready/start prompt.
2. **Game Start (`START` button on `D2`):**
   - Reset `score = 0`, start 60 s countdown (`GAME_TIME = 60000 ms`), set `scoreSensorsArmed = false`, enter `READY`.
3. **Positioning (`READY`):**
   - **[CONFIRMED]** Player moves X/Y gantry directly using the analog joystick (`A0`/`A1`); releasing the joystick stops X/Y motors immediately. No virtual coordinates, software position tracking, auto-centering, or auto-homing are used (travel limits rely on mechanical stoppers).
4. **First `GRAB/RELEASE` Press (`D3`) → `GRABBED`:**
   - Turn solenoid **ON** and keep it **continuously ON**.
   - Player may continue moving X/Y directly with the joystick while holding the target.
5. **Second `GRAB/RELEASE` Press (`D3`) → `RELEASE_DOWN` → `RELEASE_UP` → `READY`:**
   - Turn solenoid **OFF**.
   - **[CONFIRMED / TEMPORARY]** Run Z-axis downward for `Z_DOWN_TIME` (`700 ms` **[TEMPORARY]** placeholder, final value **[PENDING]** hardware experiment), then run Z-axis upward for `Z_UP_TIME` (`700 ms` **[TEMPORARY]** placeholder, final value **[PENDING]** hardware experiment), stop, and return to `READY`.
   - Ignore additional `GRAB/RELEASE` presses and disable X/Y joystick movement during the Z sequence.
6. **Repeat & Score:**
   - Repeat steps 3–5 until the 60 s timer expires.
   - Any ball detected by TCRT5000 #1/#2/#3 adds `10 / 20 / 30` points once, plays a buzzer tone, and updates the LCD.
7. **Game Over (`GAME_OVER`):**
   - Immediately stop all motors, turn solenoid **OFF**, abort any active Z sequence, display final score, and play end-of-game buzzer tone.
