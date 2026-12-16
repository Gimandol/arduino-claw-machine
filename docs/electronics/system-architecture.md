# Electronics System Architecture / 전자·회로 시스템 아키텍처 / 電気・電子システム構成

## 1. Current Single-Board Architecture / 현재 단일 보드 구성 / 現行シングルボード構成

**KR:** 현재 설계는 **Arduino Uno R3 1대 (`Screw Shield 1.0`)**로 전체 입력(조이스틱, 버튼 2개, TCRT5000 3개)과 출력(**`IBT-4` MOSFET 드라이버 3개** `DR-013`, 솔레노이드 릴레이 1개, I2C LCD 1개, 패시브 부저 1개)을 직접 제어합니다. `D0/D1`은 USB 시리얼 통신 및 업로드용으로 비워둡니다. `2026-12-16` 기준 MDF 제어 보드 내부에 `15 A / 30 mA` 누전차단기, 모터용 `5 V / 5 A` SMPS, 솔레노이드용 SMPS, 외곽 레버식 단자대 소켓(`X`, `Y`, `Z`, `SW1` 등) 배선이 완료되었습니다.

**JP:** 現行設計では **Arduino Uno R3 1台（`Screw Shield 1.0`）** ですべての入力（ジョイスティック・ボタン2個・TCRT5000×3）と出力（**`IBT-4` MOSFETドライバ×3** `DR-013`・ソレノイドリレー・I2C LCD・パッシブブザー）を統合制御します。`D0/D1` はUSBシリアル通信用に予約します。`2026-12-16` 時点でMDF制御ボード内部の `15 A / 30 mA` 漏電遮断器・モータ用 `5 V / 5 A` SMPS・ソレノイド用SMPS・外周レバー式端子台ソケットの配線が完了しています。

## 2. Comparison with Archived Architectures / 기존 구성과의 비교
- **Archived (Phase 3–4):** Input Uno (`SoftwareSerial(3, 2)`) + Output Uno (LED motor indicators, `Z_UPPER/Z_LOWER` limit switches).
- **Previous Single-Board Plan (Phase 5–11 early):** Single Uno R3 + `L298N ×2` (`DR-012` Z-axis parallel).
- **Current (2026-12-16+, `DR-013`):** Single Uno R3 (`Screw Shield 1.0`) + **`IBT-4 ×3`**, `15 A / 30 mA` ELCB, dual SMPS, `TCRT5000` sensors, no limit switches on pin map.
- **Important:** Do **not** mix pin numbers from `simulation/wokwi-output-test/sketch.ino` with the current single-board pin map.
