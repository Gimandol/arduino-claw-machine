# Power System Architecture / 전원 시스템 구성 / 電源システム構成

## 1. Power Domains (`2026-12-16` Control Board) / 전원 계통 분리 / 電源系統の分離
1. **AC 100V Main Input:** 일본 2구 콘센트 플러그(접지선 `FG` 없음) → **`15 A / 30 mA` 누전차단기(ELCB)** → 모터용 SMPS 및 솔레노이드용 SMPS 병렬 분기(하단 AC WAGO 221).
2. **Logic Domain (`5 V` via Arduino Regulator):** Arduino Uno R3 (`Screw Shield 1.0`) ← 보드 하단 중앙 **파란색 배터리 (`~8 V` 추정, 실측 `PENDING`) + DC 배럴 플러그** (`7–12 V` 권장 `VIN`/배럴잭 입력 전용; **`5V` 핀 직결 금지**). Arduino `5V` 레일은 조이스틱, 버튼 2개, `TCRT5000` ×3, `1602 I2C LCD` (`HW-61`), 패시브 부저, 릴레이 로직만 공급한다.
3. **Motor Power Domain (External `5 V / 5 A` SMPS):** 보드 우측 상단 전용 **`AC-DC 5 V / 5 A` SMPS (`4.2–5.9 V` 가변, `↑ モータ`)** → `IBT-4` #1 / #2 / #3 전원 입력(`X`, `Y`, `Z` DC 기어드 모터 구동). 무부하 **`5.8–5.9 V`** 부근 설정 권장.
4. **Solenoid Power Domain (Separate Silver SMPS `ソレノイド`):** 보드 우측 하단 별도 대형 SMPS → 릴레이 접점 → `CBS12400320` 솔레노이드 코일 (**DC 12 V / `0.375 A`** 100% 연속 통전 정격). **`[PENDING]` 다음 작업 시 멀티미터로 출력 전압이 `DC 12 V`인지(24 V가 아닌지) 반드시 실측 확인.**

## 2. Hard Rules / 필수 준수 사항 / 厳守事項
- **NEVER power DC motors or the solenoid from the Arduino `5V` pin.**
- **NEVER connect the `~8 V` battery directly to the Arduino `5V` pin** (must go only to the DC barrel jack or `VIN`).
- **AC 100V Terminal Insulation:** 우측 SMPS 2대의 노출된 `AC 100V` 나사 단자(`L`/`N`)에 절연 커버/테이프를 씌우고, 하단 AC 분기 WAGO 221을 보드에 고정해 저전압 배선과 물리적으로 분리한다.
- **Common Ground (공통 GND):** Arduino `GND`와 `IBT-4` #1–#3 로직 `GND` 및 릴레이 `DC-`는 반드시 공통 접지로 연결해야 제어 신호가 정상 동작한다.
- **Wire Gauge & Supply Capacity:** `SMPS ↔ IBT-4 ↔ 모터 소켓` 대전류 구간은 전압 강하·발열 방지를 위해 굵은 전선(`AWG 18–20` 이상) 사용을 권장하며, `5 V / 5 A` SMPS가 `540` 모터 기동 전류를 감당하는지 벤치에서 확인한다.
- **No Breadboards for High Current:** 모터 및 솔레노이드 대전류 경로는 브레드보드를 사용하지 말고 레버식 단자대(WAGO) 및 정격 전선으로 배선한다 (`1602 LCD + HW-61` 신호선만 미니 브레드보드 지그 사용).
