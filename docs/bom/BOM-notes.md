# Physical Hardware BOM & Notes / 실물 하드웨어 BOM / 実機ハードウェアBOM

> **Excel BOM Files & Generator:**
> - Bilingual Detailed BOM (KR/JP): [Crane_Game_Arduino_BOM_KR_JP.xlsx](Crane_Game_Arduino_BOM_KR_JP.xlsx)
> - Instructor Submission BOM (JP only, print-ready): [Crane_Game_Arduino_BOM_JP_Submission.xlsx](Crane_Game_Arduino_BOM_JP_Submission.xlsx)
> - CSV Export: [BOM_KR_JP.csv](BOM_KR_JP.csv)
> - Reproducible Excel Generator Script: [generate_bom.py](generate_bom.py)
>
> **Summary:** 총 16개 품목 — 필수(必須) 10 / 사양 확인 후 결정(仕様確認後に決定) 4 / 제작 필요(製作が必要) 2

## 1. Construction Components / 실제 제작 부품 목록 / 製作部品一覧

| Category | Component (EN) | 부품명 (KR) | 部品名 (JP) | Qty | Specification / Verification Note |
|---|---|---|---|---:|---|
| Control | Arduino Uno R3 | 아두이노 우노 R3 | Arduino Uno R3 | 1 | Single-board controller (`D0/D1` USB reserved) |
| Display | 1602 LCD | 1602 캐릭터 LCD | 1602 LCD | 1 | 16×2 display |
| Display | I2C backpack for LCD (KKHMF / PCF8574T) | LCD용 I2C 백팩 모듈 (KKHMF / PCF8574T) | LCD用 I2Cシリアルインタフェースモジュール（KKHMF / PCF8574T） | 1 | **Received 2026-12-09** (`HW-61` / `PCF8574T`, 2-pack, [photo](../../hardware/photos/lcd_i2c_backpack_HW61_PCF8574T.jpg)): 5V, `A0–A2` open → hardware default I2C address `0x27` (`0x20–0x27`), contrast pot & backlight jumper (1 used + 1 spare); `TST-LCD-01` I2C scan `[PENDING]` |
| Input | Analog joystick module | 아날로그 조이스틱 모듈 | アナログジョイスティック | 1 | `A0` (HORZ), `A1` (VERT) |
| Input | Pushbutton | 푸시버튼 | 押しボタンスイッチ | 2 | `D2` (START), `D3` (GRAB/RELEASE) |
| Sensor | TCRT5000 reflective IR module | TCRT5000 반사형 적외선 센서 | TCRT5000反射型赤外線センサ | 3 | 5V, 1–25 mm; [product ref](https://alpha3dlab.com/products/tcrt5000-ir-sensor-5v-1-way-line-tracking-module); verify polarity |
| Output | Passive buzzer | 패시브 부저 | パッシブブザー | 1 | Driven via `tone()` on `A2` |
| Output | Relay module | 릴레이 모듈 | リレーモジュール | 1 | Driven by `D13`; verify DC inductive contact rating |
| Motor driver | L298N | L298N 모터 드라이버 | L298Nモータドライバ | 2 | #1: X/Y axes, #2: Z axis (Ch B unused); **suitability `[PENDING]` actual motor specs from mechanical drawings** |
| Motor | DC geared motor | DC 기어드 모터 | DCギヤードモータ | 3 | Assembly drawing (`112`): **`ギアードモーター 540` ×3**; rated voltage, rated current & startup/stall current **`[PENDING]` (verify against L298N 2 A/ch limit)** |
| Actuator | Takaha Kiko Push Solenoid `CBS12400320` | 타카하 기공 푸시 솔레노이드 (`CBS12400320`) | タカハ機工 プッシュソレノイド（`CBS12400320`） | 1 | **Received 2026-12-09** (MonotaRO `40638439`, [photo](../../hardware/photos/solenoid_CBS12400320.jpg)): `32 Ω` bare 2-wire coil, **DC 12 V (`0.375 A`, `4.5 W`, 100% continuous duty)** recommended (24 V = `0.75 A` / 25% duty max — do not hold continuously at 24 V); `24×29×40 mm`, `φ12 mm` plunger, ~`148 g`, `10 mm` nominal (`16 mm` max) stroke, ~`1.80 N` @ 10 mm (12 V), `4×M3` mount & `M3` push bar + return spring; `TST-SOL-03` thermal & 12 V grip-force verification **`[PENDING]`** |
| Power | External motor DC power supply | 외부 모터용 DC 전원 | モータ用外部DC電源 | 1 | Capacity **TBD**; never use Arduino 5V |
| Power | External solenoid DC power supply | 외부 솔레노이드용 DC 전원 | ソレノイド用外部DC電源 | 1 | **DC 12 V (`≥ 0.375 A`; recommend `12 V / ≥ 1 A` regulated DC supply)** for `CBS12400320`; evaluate isolation vs shared supply after motor PSU confirmation |
| Protection | Solenoid flyback diode | 솔레노이드 플라이백 다이오드 | フライバックダイオード | 1 | **Required** (`CBS12400320` confirmed bare 2-wire coil without internal diode); install external reverse-parallel diode (e.g., `1N4007`) and verify polarity |
| Mechanical | Sensor mounting brackets (bare hole, no opaque cover) | 센서 고정 브래킷 (차광 커버 미사용) | センサ取付ブラケット（遮光カバーなし） | 3 sets | Bare-hole mounting without opaque cover; do not block IR emitter/receiver path and tune TCRT5000 potentiometer under actual ambient light |
| Mechanical | Motor/driver mounting hardware | 모터/드라이버 고정용 볼트·너트 | モータ・ドライバ固定金具 | As required | University aluminum & bolt specs ([material-specifications.md](../references/material-specifications.md)); check warehouse stock on-site, order if unavailable. For full mechanical assembly BOM (`101–142`) and machined/3D-printed parts (`01–15`), see [mechanical-overview.md](../mechanical/mechanical-overview.md) and [fabrication-notes.md](../mechanical/fabrication-notes.md). |

## 2. Explicit BOM Exclusions / BOM 제외 항목 (Wokwi 테스트 전용 및 일반 소모품)
The following items are **excluded** from the physical BOM:
- 6 motor-direction indicator LEDs + 6 × 220Ω resistors (Wokwi simulation only)
- 1 relay-status indicator LED + 1 × 220Ω resistor (Wokwi simulation only)
- Breadboard (do **not** use breadboards for high-current motor/solenoid paths)
- General-purpose jumper wires, generic wiring materials, terminal blocks, generic connectors
