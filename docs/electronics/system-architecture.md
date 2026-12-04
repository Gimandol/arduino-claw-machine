# Electronics System Architecture / 전자·회로 시스템 아키텍처 / 電気・電子システム構成

## 1. Current Single-Board Architecture / 현재 단일 보드 구성 / 現行シングルボード構成

**KR:** 현재 설계는 **Arduino Uno R3 1대**로 전체 입력(조이스틱, 버튼 2개, TCRT5000 3개)과 출력(L298N 2개, 솔레노이드 릴레이 1개, I2C LCD 1개, 패시브 부저 1개)을 직접 제어합니다. `D0/D1`은 USB 시리얼 통신 및 업로드용으로 비워둡니다.

**JP:** 現行設計では **Arduino Uno R3 1台** ですべての入力（ジョイスティック・ボタン2個・TCRT5000×3）と出力（L298N×2・ソレノイドリレー・I2C LCD・パッシブブザー）を統合制御します。`D0/D1` はUSBシリアル通信用に予約します。

## 2. Comparison with Abandoned Two-Board Architecture / 기존 2보드 구성과의 비교
- **Archived (Phase 3–4):** Input Uno (`SoftwareSerial(3, 2)`) + Output Uno (LED motor indicators, `Z_UPPER/Z_LOWER` limit switches).
- **Current (Phase 5+):** Single Uno R3, no UART bridge, real L298N drivers, TCRT5000 sensors, no limit switches on pin map.
- **Important:** Do **not** mix pin numbers from `simulation/wokwi-output-test/sketch.ino` with the current single-board pin map.
