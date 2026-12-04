# Sensor System (TCRT5000) / 센서 시스템 / センサシステム

## 1. Selected Hardware / 선정 부품 / 選定部品
- **Model:** TCRT5000 Reflective Infrared Sensor Module (5V, 1-Way Line Tracking Module) × 3
- **Reference:** https://alpha3dlab.com/products/tcrt5000-ir-sensor-5v-1-way-line-tracking-module
- **Arduino Pins:** `D4` (Sensor 1, 10 pts), `D5` (Sensor 2, 20 pts), `D6` (Sensor 3, 30 pts)
- **Stated Specifications:** 5V operation, 1–25 mm reflective detection range, digital output (`0`/`1`).

## 2. Operating Principle / 동작 원리 / 動作原理
**KR:** TCRT5000은 적외선 발광부(IR LED)와 포토트랜지스터 수광부가 나란히 배치된 **반사형 적외선 센서(Reflective IR Sensor)**입니다. 공이 센서 앞 유효 거리(1–25 mm)를 통과할 때 공 표면에서 반사되는 적외선 양의 변화로 디지털 출력을 전환합니다. (※ 빔 차단형(Break-beam) 센서가 아닙니다.)

**JP:** TCRT5000は赤外線発光部とフォトトランジスタ受光部が並んだ**反射型赤外線センサ**です。ボールが有効距離（1–25mm）を通過する際の反射光変化をデジタル出力として検出します（※透過型・ビーム遮断型ではありません）。

## 3. Calibration & Verification Items / 교정 및 검증 항목 / 校正・確認項目
- **Output Polarity:** 모듈에 따라 검출 시 `LOW` 또는 `HIGH` 출력이 다를 수 있으므로, `LOW == detected`라고 가정하지 말고 실물 테스트(`tests/sensor-test.md`) 후 펌웨어의 `SENSOR_ACTIVE_STATE` 상수를 확정한다.
- **Environmental Factors:** 공의 색상·표면 반사율, 센서 거리·각도, 실내 외란광에 크게 영향을 받으므로 온보드 가변저항(감도 조절)과 불투명 차광 커버를 함께 조정한다.
- **Historical Note:** 초기 Wokwi 시뮬레이션에 사용된 LDR(포토레지스터) 모듈은 시뮬레이션 대용품이며 실물 부품이 아니다.
