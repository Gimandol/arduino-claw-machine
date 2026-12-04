# Scoring Logic & Arming / 득점 판정 및 오검출 방지 로직 / 得点判定・誤検知防止ロジック

## Point Allocation (Configurable) / 배점 설정
- Sensor 1 (`D4`): **10 points**
- Sensor 2 (`D5`): **20 points**
- Sensor 3 (`D6`): **30 points**

## Startup Arming Mechanism / 시작 시 오검출 방지(Arming)
1. When `startGame()` runs, set `scoreSensorsArmed = false`.
2. Each loop in active gameplay, read all 3 TCRT5000 sensors.
3. While `scoreSensorsArmed == false`, **no points may be added**; once all 3 sensors read **inactive** simultaneously, set `scoreSensorsArmed = true` and sync `prevSensorActive[] = false`.
4. After arming, only an **inactive → active** rising edge adds points once. While the sensor remains active, additional triggers are ignored until the ball leaves (returns to inactive) and re-arms the sensor.

## Open Edge Cases (see `OPEN_ISSUES.md`)
- Simultaneous activation of multiple sensors (earlier flowchart recommended blocking automatic multi-add; confirm final policy on hardware).
- Ball remaining stuck in a hole (current edge-detection prevents repeated counting, but blocks that hole until cleared).
