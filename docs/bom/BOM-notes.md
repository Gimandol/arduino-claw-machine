# Physical Hardware BOM & Notes / 실물 하드웨어 BOM / 実機ハードウェアBOM

> **CSV export for Excel:** [BOM_KR_JP.csv](BOM_KR_JP.csv)

## 1. Construction Components / 실제 제작 부품 목록 / 製作部品一覧

| Category | Component (EN) | 부품명 (KR) | 部品名 (JP) | Qty | Specification / Verification Note |
|---|---|---|---|---:|---|
| Control | Arduino Uno R3 | 아두이노 우노 R3 | Arduino Uno R3 | 1 | Single-board controller (`D0/D1` USB reserved) |
| Display | 1602 LCD | 1602 캐릭터 LCD | 1602 LCD | 1 | 16×2 display |
| Display | I2C backpack for LCD | LCD용 I2C 백팩 | LCD用I2Cモジュール | 1 | Verify I2C address (`0x27` or `0x3F`) |
| Input | Analog joystick module | 아날로그 조이스틱 모듈 | アナログジョイスティック | 1 | `A0` (HORZ), `A1` (VERT) |
| Input | Pushbutton | 푸시버튼 | 押しボタンスイッチ | 2 | `D2` (START), `D3` (GRAB/RELEASE) |
| Sensor | TCRT5000 reflective IR module | TCRT5000 반사형 적외선 센서 | TCRT5000反射型赤外線センサ | 3 | 5V, 1–25 mm; [product ref](https://alpha3dlab.com/products/tcrt5000-ir-sensor-5v-1-way-line-tracking-module); verify polarity |
| Output | Passive buzzer | 패시브 부저 | パッシブブザー | 1 | Driven via `tone()` on `A2` |
| Output | Relay module | 릴레이 모듈 | リレーモジュール | 1 | Driven by `D13`; verify DC inductive contact rating |
| Motor driver | L298N | L298N 모터 드라이버 | L298Nモータドライバ | 2 | #1: X/Y axes, #2: Z axis (Ch B unused) |
| Motor | DC geared motor | DC 기어드 모터 | DCギヤードモータ | 3 | Voltage, rated & stall current **TBD (measure)** |
| Actuator | Solenoid | 솔레노이드 | ソレノイド | 1 | Voltage, current & **continuous-duty rating TBD** |
| Power | External motor DC power supply | 외부 모터용 DC 전원 | モータ用外部DC電源 | 1 | Capacity **TBD**; never use Arduino 5V |
| Power | External solenoid DC power supply | 외부 솔레노이드용 DC 전원 | ソレノイド用外部DC電源 | 1 | Capacity **TBD**; evaluate isolation vs shared supply |
| Protection | Solenoid flyback diode | 솔레노이드 플라이백 다이오드 | フライバックダイオード | 1 | Include if relay/solenoid lacks built-in protection; verify polarity |
| Mechanical | Sensor mounting brackets & opaque covers | 센서 장착 브래킷 및 차광 커버 | センサ取付ブラケット・遮光カバー | 3 sets | Must not obstruct IR emitter/receiver path |
| Mechanical | Motor/driver mounting hardware | 모터/드라이버 고정용 볼트·너트 | モータ・ドライバ固定金具 | As required | University-provided aluminum & fasteners |

## 2. Explicit BOM Exclusions / BOM 제외 항목 (Wokwi 테스트 전용 및 일반 소모품)
The following items are **excluded** from the physical BOM:
- 6 motor-direction indicator LEDs + 6 × 220Ω resistors (Wokwi simulation only)
- 1 relay-status indicator LED + 1 × 220Ω resistor (Wokwi simulation only)
- Breadboard (do **not** use breadboards for high-current motor/solenoid paths)
- General-purpose jumper wires, generic wiring materials, terminal blocks, generic connectors
