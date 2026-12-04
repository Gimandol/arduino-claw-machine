# Button Validation Test / 버튼 검증 테스트 / ボタン検証

| Test ID | Objective | Required Equipment | Procedure | Expected Result | Actual Result | Status | Date | Firmware Version |
|---|---|---|---|---|---|---|---|---|
| **TST-BTN-01** | Verify `START` button (`D2`, `INPUT_PULLUP`) | Uno R3, Pushbutton, USB Serial | Press and release `D2` 10 times; monitor Serial logs. | Single clean `GAME START` per press; no double-trigger (`DEBOUNCE_MS = 40`). | — | `Not tested` | — | — |
| **TST-BTN-02** | Verify `GRAB/RELEASE` button (`D3`, `INPUT_PULLUP`) | Uno R3, Pushbutton, USB Serial | Press once in `READY`, once in `GRABBED`, and repeatedly during `RELEASE_DOWN`/`RELEASE_UP`. | 1st press → `GRABBED`; 2nd press → `RELEASE_DOWN`; presses during Z motion ignored. | — | `Not tested` | — | — |
