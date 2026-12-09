# Mechanical Architecture Overview / 기계 설계 개요 / 機械設計概要

## 1. System Subassemblies / 주요 기구 구성 / 主要機構構成

**KR:** 본 크레인 게임은 학교 지급 알루미늄 자재와 볼트·너트 체결을 기반으로 모듈형 구조를 지향합니다.
**JP:** 本クレーンゲームは大学支給のアルミ材およびボルト・ナット締結を基本としたモジュラー構造を目指しています。

1. **Main Frame:** 알루미늄 프로파일/바 기반 외곽 프레임 및 전기부 배치 영역.
2. **X/Y Gantry ([xy-gantry.md](xy-gantry.md)):** 조이스틱 수동 제어로 클로를 수평 이동시키는 2축 갠트리 기구.
3. **Z-Axis Lifting Mechanism ([z-axis-mechanism.md](z-axis-mechanism.md)):** 모터 구동 권취 드럼과 와이어/코드로 클로를 승강하는 수직 기구.
4. **Claw / Gripper ([claw-mechanism.md](claw-mechanism.md)):** 초기 서보/알루미늄 집게 구상에서 현재 솔레노이드 기반 구동으로 전환 논의 중(기구 결합부 미확정).
5. **Scoring-Hole Board & Ball Collection ([scoring-board.md](scoring-board.md)):** 배점이 다른 3개 득점 홀(10/20/30점) 및 각 홀 하부 TCRT5000 센서 브래킷·차광 커버.
6. **Electrical Enclosure & Wiring Layout:** Arduino Uno R3, L298N 2개, 릴레이, 외부 전원부, 조작 패널(조이스틱·버튼 2개·1602 LCD·부저)의 안전한 배치.

## 2. Confirmed Overall Dimensions & Frame Hardware (2026-12-08) / 확정 외곽 치수 및 프레임 사양 / 確定外形寸法・フレーム仕様

- **Overall Assembly Dimensions (W × D × H):** **`565.00 × 627.00 × 822.50 mm`** (SOLIDWORKS Assembly `Crane Game`, `2026/11/15`; 전체 STEP 바운딩 박스 기준 **`565.00 × 628.10 × 831.51 mm`**, 후면 기어/볼트 및 상단 `120 糸巻` 돌출 포함). 전체 STEP 어셈블리는 [Crane_Game.STEP.zip](../../hardware/mechanical-drawings/Crane_Game.STEP.zip)에 보관되어 있습니다.
- **Main Frame (`NFSL6-3030`, 6-series 30×30 aluminum extrusion):**
  - `101` `NFSL6-3030-500` ×10
  - `102` `NFSL6-3030-700` ×4
  - `103` `NFSL6-3030-440` ×2 *(requires cutting under the 50 mm ordering unit rule in `資料7`)*
  - `121` `NFSL6-3030-60` ×2
- **Frame Fasteners & Brackets:** `106` `HNTASN6-6` ×92, `107` `HNTA6-4` ×4, `108` `HBLFSN6` ×42, `142` `HBLSS6` ×3, bolts/nuts (`128–141`).
- **Control Panel & Sensors (`操作盤` / `床板`):** `122` Joystick ×1, `123` Pushbutton ×2, `124` 1602 LCD Display ×1, `125` IR Sensor (`TCRT5000`) ×3.
- **Machined & 3D-Printed Parts (`01–15`):** See [fabrication-notes.md](fabrication-notes.md) for the complete `01–09` aluminum machining table and `10–15` 3D-printing list.

## 3. Remaining Unconfirmed Items / 잔여 미확정 항목 / 残余未確定事項
- Target ball diameter, mass, surface finish, and color
- `119 ワイヤー` material and load rating (`φ2.00 mm` diameter confirmed in STEP; X/Y effective travel `335.0 mm / ~291.0 mm` and `120 糸巻` `φ30/φ20 × 30 mm` confirmed in STEP)
- Physical mounting positions for Arduino Uno R3, L298N ×2, relay, external power supplies, and passive buzzer (see `OPEN_ISSUES.md`)
