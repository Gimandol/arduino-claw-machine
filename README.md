# 🚀 Doshisha University – Arduino Claw Machine Project

![Status](https://img.shields.io/badge/Status-In%20Progress%20(Fabrication)-blue)
[![Firmware CI](https://github.com/Gimandol/arduino-claw-machine/actions/workflows/firmware-ci.yml/badge.svg)](https://github.com/Gimandol/arduino-claw-machine/actions/workflows/firmware-ci.yml)
![Controller](https://img.shields.io/badge/Controller-Arduino%20Uno%20R3-00979D)
![Simulation](https://img.shields.io/badge/Simulation-Wokwi%20%7C%20MuJoCo%203D-orange)
![Role](https://img.shields.io/badge/My%20Role-Control%20%26%20Embedded%20Lead%20(4--Member%20Team)-green)

> 同志社大学 機械システム工学科の製作課題として設計・制御したArduino Uno R3クレーンゲーム（Wokwi回路・MuJoCo 3D物理シミュレーション対応）  
> Single-Arduino Uno R3 claw machine designed for Doshisha University Mechanical Systems Engineering, verified with Wokwi & MuJoCo 3D simulations.

🔗 **Demo:** [Wokwi Stage 3 Final Simulation](https://wokwi.com/projects/480946866927629313) | [MuJoCo 3D Simulation](simulation/mujoco-crane-sim/)  
🛠️ **Tech Stack:** `Arduino (C/C++)` `Arduino Uno R3` `Wokwi` `Python` `MuJoCo` `Blender (bpy)` `IBT-4` `TCRT5000` `I2C 1602 LCD`

<p align="center">
  <img src="simulation/mujoco-crane-sim/demo.gif" alt="MuJoCo 3D Crane Game Simulation Demo" width="72%">
</p>

---

<details open>
<summary><strong>🇯🇵 日本語 (Default)</strong></summary>

## 📌 概要・開発背景
本リポジトリは、同志社大学 機械システム工学科の機械設計製作課題（4名チーム）として進めている **Arduino Uno R3制御の物理クレーンゲーム製作プロジェクト** の公式エンジニアリングアーカイブです。4名チームの中で **制御・回路・ファームウェア・シミュレーション全般** を担当し（機構図面・CADは別メンバーが担当）、初期構想からWokwi回路検証、MuJoCo 3D物理シミュレーション、BOM・検証計画まで一貫して整備しました。

* **課題:** 初期の2ボードUART連携構成（`Demo-1`）は通信信頼性やデバッグの複雑さに課題があり、また各軸リミットスイッチを含めると単一Arduino Uno R3のピン数制約を圧迫していました。さらに実機組立前に制御ロジックと機構干渉を事前検証する手段が必要でした。
* **解決策:** 製作条件とピン制約を踏まえて **単一Arduino Uno R3へ統合し各軸リミットスイッチを廃止** する構成へ再設計（`DR-001` / `DR-002`）。非同期 `millis()` 状態機械ファームウェアを実装し、実機製作前に **Wokwi 4段階回路シミュレーション + MuJoCo / Blender CAD 3D物理シミュレーション** でロジックを事前検証しました。

詳細ドキュメント: [docs/project-overview/project-overview.md](docs/project-overview/project-overview.md) | [project-objectives.md](docs/project-overview/project-objectives.md) | [project-requirements.md](docs/project-overview/project-requirements.md)

## ✨ 主な機能・システム構成
* **X/Y軸ジョイスティック直接駆動:** アナログジョイスティック（`A0` / `A1`）入力に応じて正逆回転し、ニュートラル域（`350–670`）で即時停止します。仮想座標計算・自動原点復帰・個別機械ストッパは非実装です（`DR-010`）。
* **統合 `D3` ボタンとZ軸・ソレノイド制御:** `D3`（`GRAB/RELEASE`）1回目押下でソレノイドを連続ON（`GRABBED`）、2回目押下でソレノイドOFF＋Z軸固定時間下降・上昇（`Z_DOWN_TIME` / `Z_UP_TIME` = `700 ms` は **TEMPORARY** 仮値）を実行します。
* **非接触IR得点判定と60秒タイマー:** 3つの `TCRT5000` 反射型IRセンサ（`D4` / `D5` / `D6`、10/20/30点）がボール通過を検出し、開始時誤検出防止の `scoreSensorsArmed` とリリース中の得点見逃し防止を備えています。`1602 I2C LCD`（`0x27` 暫定）とパッシブブザー（`A2`）で状態・スコア・残り時間（`60 s`）を通知します。

> **Note:** 下図は現行 **単一Arduino Uno R3** 構成の概念図です（`2026-12-16` 制御ボード内部配線で `IBT-4 ×3`・`15 A / 30 mA` 漏電遮断器・デュアルSMPSへ更新、`DR-013`）。実機通電前にAC端子絶縁、共通GND、リレー `H/L` ジャンパ、ソレノイドSMPS `12 V` 出力を必ず確認してください。

```mermaid
flowchart TD
    subgraph Inputs["Inputs"]
        B[Analog Joystick<br/>A0 HORZ / A1 VERT]
        C[Buttons INPUT_PULLUP<br/>D2 START / D3 GRAB-RELEASE]
        D[TCRT5000 IR Sensors x3<br/>D4 / D5 / D6]
    end

    A[Arduino Uno R3<br/>Screw Shield 1.0]

    subgraph Actuation["Actuation & External Power (15A/30mA ELCB)"]
        E1[IBT-4 Driver #1<br/>X: D7-D8]
        E2[IBT-4 Driver #2<br/>Y: D9-D10]
        E3[IBT-4 Driver #3<br/>Z: D11-D12]
        F1[DC Geared Motors<br/>X-Axis & Y-Axis]
        F2[DC Geared Motor<br/>Z-Axis Drum]
        G[Relay Module<br/>D13]
        H[Solenoid<br/>Continuous ON in GRABBED]
        P1[Motor SMPS<br/>AC-DC 5V / 5A]
        P2[Solenoid SMPS<br/>Verify 12V]
    end

    subgraph Feedback["UI Feedback (Uno Direct)"]
        I[1602 LCD I2C<br/>A4 SDA / A5 SCL]
        J[Passive Buzzer<br/>A2]
    end

    B --> A
    C --> A
    D --> A
    A --> E1
    A --> E2
    A --> E3
    P1 --> E1
    P1 --> E2
    P1 --> E3
    E1 --> F1
    E2 --> F1
    E3 --> F2
    A --> G
    P2 --> G
    G --> H
    A --> I
    A --> J
```

### 現行単一Arduinoピン配置
| 機能 | Arduino ピン | 接続先 | 備考 |
| :--- | :--- | :--- | :--- |
| ジョイスティック X | `A0` | Joystick `HORZ` | アナログ入力 |
| ジョイスティック Y | `A1` | Joystick `VERT` | アナログ入力 |
| START ボタン | `D2` | プッシュボタン | `INPUT_PULLUP` |
| GRAB/RELEASE ボタン | `D3` | プッシュボタン | `INPUT_PULLUP`（統合ボタン） |
| 得点センサ 1 | `D4` | TCRT5000 `OUT` | 10点（設定変更可） |
| 得点センサ 2 | `D5` | TCRT5000 `OUT` | 20点（設定変更可） |
| 得点センサ 3 | `D6` | TCRT5000 `OUT` | 30点（設定変更可） |
| X軸モータ | `D7` / `D8` | `IBT-4 #1` `IN1` / `IN2` | MOSFET Hブリッジ（`DR-013`） |
| Y軸モータ | `D9` / `D10` | `IBT-4 #2` `IN1` / `IN2` | MOSFET Hブリッジ（`DR-013`） |
| Z軸モータ | `D11` / `D12` | `IBT-4 #3` `IN1` / `IN2` | MOSFET Hブリッジ（`DR-013`） |
| ソレノイドリレー | `D13` | Relay `IN` | `GRABBED` 中は連続ON |
| ブザー | `A2` | パッシブブザー | `tone()` 出力 |
| 予備 | `A3` | 未使用 | リザーブ |
| LCD SDA | `A4` | I2C `SDA` | 1602 LCD（`0x27` 暫定） |
| LCD SCL | `A5` | I2C `SCL` | 1602 LCD（`0x27` 暫定） |
| USB シリアル | `D0` / `D1` | リザーブ | USB デバッグ・書き込み用 |

電気回路・ピン配置詳細: [docs/electronics/arduino-pin-map.md](docs/electronics/arduino-pin-map.md)

### ゲーム動作と状態遷移
```mermaid
stateDiagram-v2
    [*] --> WAIT_START
    WAIT_START --> READY: START pressed (reset score & 60s timer)
    READY --> GRABBED: GRAB/RELEASE 1st press (Solenoid ON, X/Y enabled)
    GRABBED --> RELEASE_DOWN: GRAB/RELEASE 2nd press (Solenoid OFF, Z down)
    RELEASE_DOWN --> RELEASE_UP: Z_DOWN_TIME elapsed (700ms TEMPORARY)
    RELEASE_UP --> READY: Z_UP_TIME elapsed (700ms TEMPORARY)
    READY --> GAME_OVER: 60s timer expired
    GRABBED --> GAME_OVER: 60s timer expired (Solenoid OFF, motors STOP)
    RELEASE_DOWN --> GAME_OVER: 60s timer expired (all motors STOP)
    RELEASE_UP --> GAME_OVER: 60s timer expired (all motors STOP)
    GAME_OVER --> READY: START pressed (new game)
```

制御システム詳細: [docs/control-system/game-flow.md](docs/control-system/game-flow.md) | [docs/control-system/state-machine.md](docs/control-system/state-machine.md)

## 🛠️ 使用技術
| カテゴリ | 技術スタック |
| :--- | :--- |
| **言語** | Arduino (C/C++) / Python |
| **ライブラリ・エンジン** | `Wire` / `LiquidCrystal_I2C` / `MuJoCo` / `Blender (bpy)` |
| **ハードウェア** | Arduino Uno R3 (`Screw Shield 1.0`) / `IBT-4` ×3 / `540K300` DCギヤードモータ ×3 / `15A/30mA`漏電遮断器・デュアルSMPS / TCRT5000 ×3 / リレー＋`CBS12400320`ソレノイド / 1602 I2C LCD / パッシブブザー |
| **シミュレーション・検証** | Wokwi (4段階回路検証) / MuJoCo Studio (3D物理シミュレーション) |

## 💡 工夫した点・技術的な挑戦
* **PDCAによるボード構成の再設計:** 初期の2ボードUART連携（`Demo-1`）から、入出力ボード独立分離の検討を経て、実機製作の現実性とピン予算を両立する **単一Arduino Uno R3＋リミットスイッチ廃止** 構成へ統合しました（[design-decisions.md](docs/development-history/design-decisions.md)）。
* **ファームウェア信頼性の改善:** [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino) にて、① `RELEASE_DOWN` / `RELEASE_UP` 中の得点抜けバグ修正（`updateSensors()`）、② ゲーム開始時の誤検出を防ぐ `scoreSensorsArmed` 導入、③ 16文字固定幅パディングによるLCDちらつき抑制、④ `updateJoystick()` の明示的 `if / else if / else` 分岐によるL298N `IN1–IN4` マイクロ秒単位の `LOW` グリッチ防止を実装しました。
* **ハードウェア安全設計とBOM整備:** 逆起電力フライバックダイオード確認、L298N適合性評価基準（定格・起動・ストール電流、発熱）、外部電源分離基準を整理し、日韓実物BOMおよび日本語提出版（[BOM-notes.md](docs/bom/BOM-notes.md)）を作成しました。
* **製作前のEnd-to-Endシミュレーション:** Wokwi 4段階回路検証に加え、2020アルミフレーム・X/Yベルトガントリー・3穴得点板・リターンシュート・ウインチ・ソレノイド・3本爪をBlender CADメッシュとMuJoCo物理エンジンで再現しました（[simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)）。

### 段階別ボード変遷（Wokwi）
| 段階 | Wokwi プロジェクト | 構成と背景 |
| :--- | :--- | :--- |
| **Stage 1 (Demo-1)** | [480097044793910273](https://wokwi.com/projects/480097044793910273) | 初期2ボードUART連携構成（X/Y/Zリミットスイッチ含む） |
| **Stage 2 (Input Board)** | [480317286008085505](https://wokwi.com/projects/480317286008085505) | 入出力分離検討 — 入力側（ジョイスティック、ボタン、センサ×3、X/Yリミット） |
| **Stage 2 (Output Board)** | [480317243630920705](https://wokwi.com/projects/480317243630920705) | 入出力分離検討 — 出力側（モータ用LED×6、リレー/ソレノイド、ブザー、LCD、Zリミット） |
| **Stage 3 (Final)** | [480946866927629313](https://wokwi.com/projects/480946866927629313) | **単一Arduino Uno R3** へ統合し、ピン制約のため **全軸エンドストップを廃止** |

![Stage 1 Demo-1 Board](simulation/wokwi-demo1/board.png)
![Stage 2 Input Board](simulation/wokwi-input-test/board.png)
![Stage 2 Output Board](simulation/wokwi-output-test/board.png)
![Stage 3 Final Board](simulation/wokwi-current/board.png)
![MuJoCo 3D Crane Game Simulation](simulation/mujoco-crane-sim/preview.png)

### 初期案と現行構成の比較
| 項目 | 初期案（アーカイブ） | 現行構成（Final） |
| :--- | :--- | :--- |
| コントローラ | Arduino Uno 2台（UART連携 → 入出力独立） | 単一 Arduino Uno R3（`D0/D1` リザーブ） |
| 各軸リミットスイッチ | X/Y/Z リミットスイッチあり | 全軸エンドストップ廃止 |
| 得点センサ | Wokwi フォトレジスタ（LDR）モジュール | TCRT5000 反射型IRモジュール ×3 |
| モータ模擬/駆動 | LED ×6 ＋ 220Ω 抵抗 | `IBT-4` ドライバ ×3 ＋ DCギヤードモータ ×3（`DR-013`） |
| Z軸制御 | 上下リミットスイッチ（`A2/A3`） | 固定時間制御（`700ms` **TEMPORARY**、実測 **PENDING**） |
| GRAB/RELEASE | 初期フローチャートでは分離・逐次ロジック | 単一統合ボタン（`D3`） |
| ソレノイド駆動 | 初期テストで 500 ms パルス | `GRABBED` 状態中 連続ON |

### 主要リンク・リポジトリ案内
* **Wokwi シミュレーション:** [Stage 1](simulation/wokwi-demo1/) | [Stage 2 Input](simulation/wokwi-input-test/) | [Stage 2 Output](simulation/wokwi-output-test/) | [Stage 3 Current](simulation/wokwi-current/)
* **3D物理シミュレーション:** [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)（`sim_plugin.py`, `viewer_plugin.py`, `messages.py`, `build_crane_meshes.py`）
* **ファームウェア:** [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino) | Wokwi原本: [simulation/wokwi-current/sketch.ino](simulation/wokwi-current/sketch.ino) | 試作群: [firmware/prototypes/](firmware/prototypes/)
* **機構・電気・BOM・アーカイブ:** [docs/mechanical/mechanical-overview.md](docs/mechanical/mechanical-overview.md) | [docs/electronics/system-architecture.md](docs/electronics/system-architecture.md) | [docs/bom/BOM-notes.md](docs/bom/BOM-notes.md) | [docs/archive/INDEX.md](docs/archive/INDEX.md) | [CHANGELOG.md](CHANGELOG.md)

## 💻 セットアップ・実行方法
```bash
# 1. リポジトリをクローン
git clone https://github.com/Gimandol/arduino-claw-machine.git
cd arduino-claw-machine

# 2. Wokwiブラウザシミュレーション（回路・ロジック確認）
# ブラウザで https://wokwi.com/projects/480946866927629313 を開く
# ローカル保存版は simulation/wokwi-current/ (sketch.ino, diagram.json, libraries.txt) に格納

# 3. Arduino IDE で実機ファームウェアをビルド・書き込み
# Arduino IDE で firmware/current/claw_machine.ino を開く
# 必要ライブラリ: Wire (標準同梱), LiquidCrystal_I2C
# ボード: Arduino Uno / シリアルポートを選択して書き込み
```

### 書き込み前ハードウェア確認項目（[firmware/current/README.md](firmware/current/README.md)）
1. `1602 I2C LCD` のアドレス確認（`0x27` 対 `0x3F`）
2. 実機 `TCRT5000` モジュールの `SENSOR_ACTIVE_STATE`（`LOW` 対 `HIGH`）確認
3. 実機リレーモジュールの `RELAY_ACTIVE_LOW`（`false` 対 `true`）確認
4. 実部品受領後に `Z_DOWN_TIME` / `Z_UP_TIME` を実験で決定（`700 ms` は **TEMPORARY** 仮値）
5. 全電力投入前に X/Y/Z モータ回転方向とフレーム端での挙動を確認（リミットスイッチ・個別機械ストッパなし）
6. **3D物理シミュレーション:** [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/) の `sim_plugin.py` / `viewer_plugin.py` を MuJoCo Studio で実行し、物理挙動と状態遷移を確認可能

## 🗺️ 設計状況・安全上の注意・今後の展望

### 設計確定状態（2026-12-21 時点）
| ステータス | 項目 | 詳細 |
| :--- | :--- | :--- |
| **CONFIRMED** | 機構寸法・フレーム・駆動系 | 外形 `565×627×822.5 mm`（`NFSL6-3030`）、`KSRM45-400`、`XL`ベルト/プーリー、`φ80/70/60`得点穴 |
| **CONFIRMED** | アルミ加工(01–09)完了 / 3Dプリント(10–15) | `01–09`アルミ機械加工完了（`2026-12-11`）、単体/統合ベンチテストスケッチ（`lcd-test` / `sensor-test` / `actuator-test` / `bench_test`）準備完了。爪(`10–13`)・カバー(`14–15`)は3Dプリント製作（[fabrication-notes.md](docs/mechanical/fabrication-notes.md)） |
| **CONFIRMED** | X/Y軸ジョイスティック直接駆動 | 入力方向に応じて正逆駆動、ニュートラルで即時停止（個別機械ストッパなし） |
| **CONFIRMED** | 仮想位置追跡・自動復帰 非実装 | ソフトウェア仮想座標・移動距離算出・自動原点復帰は未実装（`DR-010`） |
| **CONFIRMED** | Z軸固定時間制御方式 | `millis()` ベースの固定時間制御（`Z_DOWN_TIME`, `Z_UP_TIME` を先頭定数で管理） |
| **CONFIRMED** | 受領部品仕様（ソレノイド・LCD I2C） | タカハ機工 `CBS12400320`（`32 Ω` / `12 V`・`0.375 A`・100%連続通電対応、要外部ダイオード）および `HW-61` `PCF8574T`（`0x27` 初期値）を受領・確認 |
| **TEMPORARY** | Z軸 `700 ms` 仮設定値 | 現行コードの `700 ms` は未校正の仮値であり確定仕様ではない |
| **CONFIRMED** | 制御ボード内部配線完了（`2026-12-16`） | MDFボード上に `15 A / 30 mA` 漏電遮断器、デュアルSMPS、`Screw Shield 1.0`、`IBT-4 ×3`（`DR-013`）、リレー、ブザー、レバー式端子台ソケットを配線完了（[hardware/photos/](hardware/photos/)） |
| **CONFIRMED** | メインフレーム・ガントリー骨格組立（`2026-12-21`） | `NFSL6-3030` フレーム、`KSRM45-400` ×3、`01–09`（`08 床板`・`09 操作盤` 含む）、`116 ベアリングホルダー` を組立完了（[frame_gantry_assembly_2026-12-21.jpg](hardware/photos/frame_gantry_assembly_2026-12-21.jpg)；駆動系・モータ・爪・電装は未装着） |
| **PENDING** | `540K300` モータ・`IBT-4`・電源実機確認 | `IBT-4` `HIGH` 100%駆動確認、`5 V / 5 A` SMPS電圧調整、ソレノイドSMPS `12 V` 実測、`~8 V`電池接続確認、リレー `H/L` ジャンパ整合、AC端子絶縁を次回実施 |
| **PENDING** | 実機Z軸下降・上昇時間 | 部品受領後の動作実験（`TST-MOT-03`）で最終決定 |
| **PENDING** | ソレノイド反復動作・把持力・発熱 | `12 V` 実機把持力（`~1.80 N @ 10 mm`）およびゲーム周期での発熱を実験（`TST-SOL-03`）で検証 |
| **PENDING** | 組立後の最終統合性能検証 | モータ方向・速度、センサ精度、電源安定性の実機検証（`tests/integration-test.md`） |

### 安全上の注意・制約事項
* **Z軸位置フィードバックなし:** 固定時間制御（`700 ms` 仮値）は物理端を検知できないため、実機での時間校正が必須です。
* **外部電源必須:** DCモータおよびソレノイドを Arduino の 5V レールから給電しないでください。フライバックダイオード保護と共通GNDを必ず確認してください。
* **緊急停止スイッチ未搭載:** 現行設計にはハードウェア E-Stop スイッチが含まれていません。
* **シミュレーションと実機検証の区分:** Wokwi・MuJoCo はロジックと運動学の検証であり、`tests/` の全実機テストは部品受領・組立まで `Not tested` です（詳細: [docs/electronics/safety-checklist.md](docs/electronics/safety-checklist.md) / [OPEN_ISSUES.md](OPEN_ISSUES.md)）。

### 今後の計画
* [x] SolidWorks STEP CADアーカイブ（`hardware/mechanical-drawings/Crane_Game.STEP.zip`、`2026-12-09`）、アルミ部品 `01–09` 機械加工（`2026-12-11`）、制御ボード内部配線（`2026-12-16`）、およびメインフレーム・ガントリー骨格組立（`2026-12-21`、`hardware/photos/`）完了
* [ ] 通電前安全確認（AC端子絶縁、`~8 V` 電池→DCジャック確認、ソレノイドSMPS `12 V` 実測、リレー `H/L` 整合）および `IBT-4` / `Z_DOWN_TIME`・`Z_UP_TIME` 実験校正（`TST-MOT-03`）
* [ ] ソレノイド反復動作・発熱試験（`TST-SOL-03`）および `TCRT5000` 感度・極性校正
* [ ] 組立後の実機ベンチテスト・統合テスト実施（[tests/integration-test.md](tests/integration-test.md)）
* [ ] 最終完製品組立写真の追加（[OPEN_ISSUES.md](OPEN_ISSUES.md)）

</details>

---

<details>
<summary><strong>🇺🇸 English</strong></summary>

## 📌 Overview & Motivation
This repository is the official engineering archive for the **Arduino Uno R3 physical claw machine project** built as a 4-member team assignment in Mechanical Systems Engineering at Doshisha University. As the **Control, Circuit, Firmware, and Simulation Lead** (with mechanical CAD handled by another team member), this repo documents the full engineering lifecycle from early concepts and Wokwi circuit verification to MuJoCo 3D physics simulation, bilingual BOMs, and validation plans.

* **Problem:** The initial two-board UART architecture (`Demo-1`) introduced inter-board reliability and debugging complexity, while axis limit switches exceeded a single Arduino Uno R3's pin budget. The team also needed to verify control logic and mechanical clearances before physical fabrication.
* **Solution:** Consolidated the system onto a **single Arduino Uno R3 and removed all axis limit switches** (`DR-001` / `DR-002`), implemented a non-blocking `millis()` state-machine firmware, and validated logic and mechanics ahead of assembly using **4-stage Wokwi circuit simulations + a MuJoCo / Blender CAD 3D physics simulation**.

Detailed docs: [docs/project-overview/project-overview.md](docs/project-overview/project-overview.md) | [project-objectives.md](docs/project-overview/project-objectives.md) | [project-requirements.md](docs/project-overview/project-requirements.md)

## ✨ Key Features & System Architecture
* **Direct X/Y Joystick Drive:** Analog joystick inputs (`A0` / `A1`) drive X/Y DC motors forward/reverse and stop immediately in the neutral zone (`350–670`). Virtual coordinates, software distance tracking, auto-homing, and separate mechanical stoppers are not implemented (`DR-010`).
* **Combined `D3` Button & Z/Solenoid Sequencing:** First press of `GRAB/RELEASE` (`D3`) turns the solenoid continuously ON (`GRABBED`); second press turns the solenoid OFF and runs fixed-time Z-axis descent/ascent (`Z_DOWN_TIME` / `Z_UP_TIME` = `700 ms` **TEMPORARY** placeholder).
* **IR Scoring & 60 s Non-Blocking Timer:** Three `TCRT5000` reflective IR sensors (`D4` / `D5` / `D6`, `10 / 20 / 30` pts) detect scored balls with startup sensor-arming (`scoreSensorsArmed`) and release-phase scoring enabled. A `1602 I2C LCD` (`0x27` provisional) and passive buzzer (`A2`) display game state, score, and remaining `60 s` time.

> **Note:** Conceptual diagram for the **current single-Arduino Uno R3 direction** (upgraded on `2026-12-16` during MDF control-board internal wiring to `IBT-4 ×3`, `15 A / 30 mA` ELCB, and dual SMPS per `DR-013`). Before first power-on, insulate AC terminals and verify common GND, relay `H/L` jumper, and `12 V` solenoid SMPS output.

```mermaid
flowchart TD
    subgraph Inputs["Inputs"]
        B[Analog Joystick<br/>A0 HORZ / A1 VERT]
        C[Buttons INPUT_PULLUP<br/>D2 START / D3 GRAB-RELEASE]
        D[TCRT5000 IR Sensors x3<br/>D4 / D5 / D6]
    end

    A[Arduino Uno R3<br/>Screw Shield 1.0]

    subgraph Actuation["Actuation & External Power (15A/30mA ELCB)"]
        E1[IBT-4 Driver #1<br/>X: D7-D8]
        E2[IBT-4 Driver #2<br/>Y: D9-D10]
        E3[IBT-4 Driver #3<br/>Z: D11-D12]
        F1[DC Geared Motors<br/>X-Axis & Y-Axis]
        F2[DC Geared Motor<br/>Z-Axis Drum]
        G[Relay Module<br/>D13]
        H[Solenoid<br/>Continuous ON in GRABBED]
        P1[Motor SMPS<br/>AC-DC 5V / 5A]
        P2[Solenoid SMPS<br/>Verify 12V]
    end

    subgraph Feedback["UI Feedback (Uno Direct)"]
        I[1602 LCD I2C<br/>A4 SDA / A5 SCL]
        J[Passive Buzzer<br/>A2]
    end

    B --> A
    C --> A
    D --> A
    A --> E1
    A --> E2
    A --> E3
    P1 --> E1
    P1 --> E2
    P1 --> E3
    E1 --> F1
    E2 --> F1
    E3 --> F2
    A --> G
    P2 --> G
    G --> H
    A --> I
    A --> J
```

### Current Single-Arduino Pin Map
| Function | Arduino Pin | Connection | Notes |
| :--- | :--- | :--- | :--- |
| Joystick X | `A0` | Joystick `HORZ` | Analog input |
| Joystick Y | `A1` | Joystick `VERT` | Analog input |
| START button | `D2` | Push button | `INPUT_PULLUP` |
| GRAB/RELEASE button | `D3` | Push button | `INPUT_PULLUP` (combined button) |
| Scoring sensor 1 | `D4` | TCRT5000 `OUT` | 10 pts (configurable) |
| Scoring sensor 2 | `D5` | TCRT5000 `OUT` | 20 pts (configurable) |
| Scoring sensor 3 | `D6` | TCRT5000 `OUT` | 30 pts (configurable) |
| X-axis motor | `D7` / `D8` | `IBT-4 #1` `IN1` / `IN2` | MOSFET H-bridge (`DR-013`) |
| Y-axis motor | `D9` / `D10` | `IBT-4 #2` `IN1` / `IN2` | MOSFET H-bridge (`DR-013`) |
| Z-axis motor | `D11` / `D12` | `IBT-4 #3` `IN1` / `IN2` | MOSFET H-bridge (`DR-013`) |
| Solenoid relay | `D13` | Relay `IN` | Continuous ON in `GRABBED` |
| Buzzer | `A2` | Passive buzzer | `tone()` output |
| Spare | `A3` | Unused | Reserved |
| LCD SDA | `A4` | I2C `SDA` | 1602 LCD (`0x27` provisional) |
| LCD SCL | `A5` | I2C `SCL` | 1602 LCD (`0x27` provisional) |
| USB Serial | `D0` / `D1` | Reserved | USB debugging & upload |

Full electronics docs: [docs/electronics/arduino-pin-map.md](docs/electronics/arduino-pin-map.md)

### Game Operation & State Machine
```mermaid
stateDiagram-v2
    [*] --> WAIT_START
    WAIT_START --> READY: START pressed (reset score & 60s timer)
    READY --> GRABBED: GRAB/RELEASE 1st press (Solenoid ON, X/Y enabled)
    GRABBED --> RELEASE_DOWN: GRAB/RELEASE 2nd press (Solenoid OFF, Z down)
    RELEASE_DOWN --> RELEASE_UP: Z_DOWN_TIME elapsed (700ms TEMPORARY)
    RELEASE_UP --> READY: Z_UP_TIME elapsed (700ms TEMPORARY)
    READY --> GAME_OVER: 60s timer expired
    GRABBED --> GAME_OVER: 60s timer expired (Solenoid OFF, motors STOP)
    RELEASE_DOWN --> GAME_OVER: 60s timer expired (all motors STOP)
    RELEASE_UP --> GAME_OVER: 60s timer expired (all motors STOP)
    GAME_OVER --> READY: START pressed (new game)
```

Control system docs: [docs/control-system/game-flow.md](docs/control-system/game-flow.md) | [docs/control-system/state-machine.md](docs/control-system/state-machine.md)

## 🛠️ Tech Stack
| Category | Technologies |
| :--- | :--- |
| **Languages** | Arduino (C/C++) / Python |
| **Libraries & Engines** | `Wire` / `LiquidCrystal_I2C` / `MuJoCo` / `Blender (bpy)` |
| **Hardware** | Arduino Uno R3 (`Screw Shield 1.0`) / 3× `IBT-4` / 3× `540K300` DC Geared Motors / `15A/30mA` ELCB & Dual SMPS / 3× TCRT5000 / Relay + `CBS12400320` Solenoid / 1602 I2C LCD / Passive Buzzer |
| **Simulation & Tools** | Wokwi (4-stage circuit simulation) / MuJoCo Studio (3D physics simulation) |

## 💡 Technical Highlights & Development History
* **Architecture Trade-off & Redesign (PDCA):** Evolved from an initial 2-board UART prototype (`Demo-1`) through an independent I/O board split evaluation, ultimately consolidating onto a **single Arduino Uno R3 without axis limit switches** to fit build constraints and pin limits ([design-decisions.md](docs/development-history/design-decisions.md)).
* **Firmware Reliability Improvements:** In [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino), fixed missed scoring during `RELEASE_DOWN` / `RELEASE_UP` (`updateSensors()`), added `scoreSensorsArmed` to prevent false startup scoring, padded 16-char LCD lines to reduce flicker, and refactored `updateJoystick()` with explicit `if / else if / else` branches to prevent microsecond `LOW` glitches on L298N `IN1–IN4`.
* **Hardware Safety & Procurement Readiness:** Documented inductive flyback diode checks, L298N suitability criteria (rated/startup/stall current and thermal limits), external power isolation, and bilingual KR/JP BOMs ([docs/bom/BOM-notes.md](docs/bom/BOM-notes.md)).
* **End-to-End Pre-Fabrication Simulation:** Beyond 4-stage Wokwi circuit verification, built a 3D MuJoCo + Blender CAD simulation of the 2020 aluminum frame, X/Y belt gantry, 3-hole scoring deck, return chute, winch, solenoid, and 3-prong claw ([simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)).

### Board Evolution (Wokwi)
| Stage | Wokwi Project | Architecture & Rationale |
| :--- | :--- | :--- |
| **Stage 1 (Demo-1)** | [480097044793910273](https://wokwi.com/projects/480097044793910273) | Initial 2-board UART linked prototype (including X/Y/Z limit switches) |
| **Stage 2 (Input Board)** | [480317286008085505](https://wokwi.com/projects/480317286008085505) | Independent I/O split evaluation — input board (joystick, buttons, 3 sensors, X/Y limits) |
| **Stage 2 (Output Board)** | [480317243630920705](https://wokwi.com/projects/480317243630920705) | Independent I/O split evaluation — output board (6 motor LEDs, relay/solenoid, buzzer, LCD, Z limits) |
| **Stage 3 (Final)** | [480946866927629313](https://wokwi.com/projects/480946866927629313) | Consolidated onto a **single Arduino Uno R3** with **all axis end-stop limit switches removed** |

![Stage 1 Demo-1 Board](simulation/wokwi-demo1/board.png)
![Stage 2 Input Board](simulation/wokwi-input-test/board.png)
![Stage 2 Output Board](simulation/wokwi-output-test/board.png)
![Stage 3 Final Board](simulation/wokwi-current/board.png)
![MuJoCo 3D Crane Game Simulation](simulation/mujoco-crane-sim/preview.png)

### Earlier vs. Current Direction
| Topic | Earlier Stage (Archived) | Current Direction (Final) |
| :--- | :--- | :--- |
| Controller | Two Arduino Uno boards (linked UART → independent I/O split) | Single Arduino Uno R3 (`D0/D1` reserved) |
| Axis Limit Switches | X/Y/Z limit switches included | All axis end-stop limit switches removed |
| Scoring Sensors | Wokwi photoresistor (LDR) modules | TCRT5000 reflective IR modules (x3) |
| Motor Simulation / Drive | 6 LEDs + 220Ω resistors | 3× `IBT-4` drivers + 3× DC geared motors (`DR-013`) |
| Z-Axis Control | Upper/lower limit switches (`A2/A3`) | Fixed time-based movement (`700ms` **TEMPORARY**, final value **PENDING** experiment) |
| GRAB/RELEASE | Separate/sequential logic in early flowchart | Single combined button (`D3`) |
| Solenoid Actuation | 500 ms pulse in early test | Continuous ON throughout `GRABBED` state |

### Key Links & Repository Navigation
* **Wokwi Simulations:** [Stage 1](simulation/wokwi-demo1/) | [Stage 2 Input](simulation/wokwi-input-test/) | [Stage 2 Output](simulation/wokwi-output-test/) | [Stage 3 Current](simulation/wokwi-current/)
* **3D Physics Simulation:** [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/) (`sim_plugin.py`, `viewer_plugin.py`, `messages.py`, `build_crane_meshes.py`)
* **Firmware:** [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino) | Untouched Wokwi snapshot: [simulation/wokwi-current/sketch.ino](simulation/wokwi-current/sketch.ino) | Prototypes: [firmware/prototypes/](firmware/prototypes/)
* **Mechanical, Electronics, BOM & Archive:** [docs/mechanical/mechanical-overview.md](docs/mechanical/mechanical-overview.md) | [docs/electronics/system-architecture.md](docs/electronics/system-architecture.md) | [docs/bom/BOM-notes.md](docs/bom/BOM-notes.md) | [docs/archive/INDEX.md](docs/archive/INDEX.md) | [CHANGELOG.md](CHANGELOG.md)

## 💻 Getting Started
```bash
# 1. Clone the repository
git clone https://github.com/Gimandol/arduino-claw-machine.git
cd arduino-claw-machine

# 2. Run the browser circuit simulation (Wokwi)
# Open https://wokwi.com/projects/480946866927629313
# Local archive is stored in simulation/wokwi-current/ (sketch.ino, diagram.json, libraries.txt)

# 3. Build & upload physical firmware with Arduino IDE
# Open firmware/current/claw_machine.ino in Arduino IDE
# Required libraries: Wire (built-in), LiquidCrystal_I2C
# Select Board: Arduino Uno and your serial port, then upload
```

### Pre-Upload Hardware Checklist ([firmware/current/README.md](firmware/current/README.md))
1. Confirm LCD I2C address (`0x27` vs `0x3F`).
2. Confirm `SENSOR_ACTIVE_STATE` (`LOW` vs `HIGH`) on actual TCRT5000 modules.
3. Confirm `RELAY_ACTIVE_LOW` (`false` vs `true`) on actual relay module.
4. Determine `Z_DOWN_TIME` and `Z_UP_TIME` experimentally on physical hardware (`700 ms` is a **TEMPORARY** placeholder).
5. Verify X/Y/Z motor directions and frame-boundary behavior before full-power operation (no axis limit switches or separate mechanical stoppers).
6. **3D Physics Simulation:** Run `sim_plugin.py` and `viewer_plugin.py` inside [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/) via MuJoCo Studio to inspect kinematics and state transitions.

## 🗺️ Design Status, Safety Notes & Roadmap

### Design Status Classification (2026-12-21)
| Status | Item | Details |
| :--- | :--- | :--- |
| **CONFIRMED** | Mechanical frame & drive specs | Overall `565×627×822.5 mm` (`NFSL6-3030`), `KSRM45-400` rails, `XL` belts/pulleys, `φ80/70/60` scoring holes |
| **CONFIRMED** | Machining (01–09) done & 3D print (10–15) | `01–09` aluminum machining completed (`2026-12-11`); standalone & all-in-one bench test sketches (`lcd-test`, `sensor-test`, `actuator-test`, `bench_test`) ready; claw (`10–13`) & joystick cover (`14–15`) 3D-printed ([fabrication-notes.md](docs/mechanical/fabrication-notes.md)) |
| **CONFIRMED** | Direct X/Y joystick drive | Forward/reverse by joystick direction, immediate stop on neutral (no separate mechanical stoppers) |
| **CONFIRMED** | No virtual coordinates / auto-homing | Software position/distance tracking and auto-centering/auto-homing not implemented (`DR-010`) |
| **CONFIRMED** | Fixed-time Z-axis control | `millis()`-based timing via top-level `Z_DOWN_TIME` and `Z_UP_TIME` constants |
| **CONFIRMED** | Received part specs (Solenoid & LCD I2C) | Received Takaha Kiko `CBS12400320` (`32 Ω`, `12 V / 0.375 A` 100% continuous duty, external flyback diode required) and `HW-61` `PCF8574T` (`0x27` default) |
| **TEMPORARY** | `700 ms` Z-axis values | Uncalibrated placeholder, not a finalized specification |
| **CONFIRMED** | Control board internal wiring (`2026-12-16`) | Internal MDF board wiring completed: `15 A / 30 mA` ELCB, dual SMPS, `Screw Shield 1.0`, `IBT-4 ×3` (`DR-013`), relay, buzzer, and lever-type terminal sockets ([hardware/photos/](hardware/photos/)) |
| **CONFIRMED** | Main frame & gantry structural assembly (`2026-12-21`) | Assembled `NFSL6-3030` frame, `KSRM45-400` rails ×3, `01–09` machined parts (incl. `08 床板` & `09 操作盤`), and `116` bearing holder ([frame_gantry_assembly_2026-12-21.jpg](hardware/photos/frame_gantry_assembly_2026-12-21.jpg); drivetrain, motors, claw & electronics pending) |
| **PENDING** | `540K300` motor, `IBT-4` & PSU verification | Pre-power-on checks pending: `IBT-4` `HIGH` 100% duty test, `5 V / 5 A` SMPS trim, solenoid SMPS `12 V` measurement, `~8 V` battery → DC jack check, relay `H/L` alignment, and AC terminal insulation |
| **PENDING** | Experimental Z-axis timings | Determine final values via `TST-MOT-03` after receiving physical parts |
| **PENDING** | Solenoid grip force, reliability & heating | Verify 12 V claw grip force (`~1.80 N @ 10 mm`) and gameplay duty thermal behavior via `TST-SOL-03` |
| **PENDING** | Full post-assembly validation | Physical motor speed/direction, sensor accuracy, power stability ([tests/integration-test.md](tests/integration-test.md)) |

### Current Limitations & Safety Notes
* **No Z-axis position feedback:** Fixed-time Z control (`700 ms` temporary) cannot detect physical end-stops; experimental timing calibration is mandatory.
* **External power mandatory:** Never power DC motors or the solenoid from the Arduino 5V rail; verify flyback diode protection and common ground.
* **No certified emergency stop:** The current design does not include a hardware E-stop switch.
* **Simulation vs. physical hardware:** Wokwi and MuJoCo verify logic/kinematics only; all physical tests in `tests/` remain `Not tested` until parts arrival and assembly (see [docs/electronics/safety-checklist.md](docs/electronics/safety-checklist.md) and [OPEN_ISSUES.md](OPEN_ISSUES.md)).

### Roadmap
* [x] Archive SolidWorks STEP CAD (`hardware/mechanical-drawings/Crane_Game.STEP.zip`, `2026-12-09`), complete `01–09` aluminum machining (`2026-12-11`), finish MDF control board internal wiring (`2026-12-16`), and complete main frame/gantry structural assembly (`2026-12-21`, `hardware/photos/`)
* [ ] Complete pre-power-on safety checks (AC insulation, `~8 V` battery → DC jack, `12 V` solenoid SMPS, relay `H/L` jumper) and verify `IBT-4` / calibrate `Z_DOWN_TIME` & `Z_UP_TIME` (`TST-MOT-03`)
* [ ] Run solenoid repeated-operation & thermal test (`TST-SOL-03`) and calibrate `TCRT5000` thresholds
* [ ] Execute physical bench and integration tests ([tests/integration-test.md](tests/integration-test.md))
* [ ] Add final assembled machine photos ([OPEN_ISSUES.md](OPEN_ISSUES.md))

</details>

---

<details>
<summary><strong>🇰🇷 한국어</strong></summary>

## 📌 개요 및 개발 배경
본 저장소는 도시샤대학 기계시스템공학과 기계설계제작 과제(4인 팀)로 진행 중인 **Arduino Uno R3 기반 물리적 인형뽑기(크레인 게임) 제작 프로젝트**의 공식 엔지니어링 아카이브입니다. 4인 팀 중 **제어·회로·펌웨어·시뮬레이션 총괄**을 담당했으며(기구 도면/CAD는 별도 팀원 담당), 초기 기계 구상부터 Wokwi 회로 검증, MuJoCo 3D 물리 시뮬레이션, BOM 및 검증 계획까지 전 개발 이력을 기록·보존합니다.

* **문제점:** 초기 2보드 UART 연동 구상(`Demo-1`)은 통신 신뢰성과 디버깅 복잡도 한계가 있었고, 축별 리미트 스위치를 포함하면 단일 Arduino Uno R3 핀 예산이 부족했습니다. 또한 실물 조립 전 제어 로직과 기구 간섭을 검증할 환경이 필요했습니다.
* **해결책:** 제작 여건과 핀 제약을 고려해 **단일 Arduino Uno R3로 통합하고 각 축 리미트 스위치를 제거**하는 구조로 재설계(`DR-001` / `DR-002`)했으며, 비동기 `millis()` 상태 머신 펌웨어를 구현하고 조립 전 **Wokwi 4단계 회로 시뮬레이션 + MuJoCo / Blender CAD 3D 물리 시뮬레이션**으로 사전 검증했습니다.

상세 문서: [docs/project-overview/project-overview.md](docs/project-overview/project-overview.md) | [project-objectives.md](docs/project-overview/project-objectives.md) | [project-requirements.md](docs/project-overview/project-requirements.md)

## ✨ 주요 기능 및 시스템 구성
* **X/Y축 조이스틱 직접 구동:** 아날로그 조이스틱(`A0` / `A1`) 입력에 따라 정/역방향 구동하며 중립 구간(`350–670`)에서 즉시 정지합니다. 가상 좌표 추적, 자동 원점 복귀, 별도 기계적 스토퍼는 미구현입니다(`DR-010`).
* **통합 `D3` 버튼 및 Z축·솔레노이드 제어:** `GRAB/RELEASE`(`D3`) 1회 입력 시 솔레노이드를 연속 ON(`GRABBED`)하고, 2회 입력 시 솔레노이드 OFF 후 고정 시간 Z축 하강·상승(`Z_DOWN_TIME` / `Z_UP_TIME` = `700 ms`, **TEMPORARY** 임시값)을 수행합니다.
* **비접촉 IR 득점 판정 및 60초 타이머:** 3개의 `TCRT5000` 반사형 IR 센서(`D4` / `D5` / `D6`, 10/20/30점)로 공 통과를 감지하며, 시작 시 오검출 방지(`scoreSensorsArmed`)와 릴리즈 구간 득점 누락 방지를 지원합니다. `1602 I2C LCD`(`0x27` 잠정)와 패시브 부저(`A2`)로 상태·점수·남은 시간(`60 s`)을 출력합니다.

> **참고:** 아래 다이어그램은 **현재 단일 Arduino Uno R3** 구성의 개념도입니다(`2026-12-16` 제어 보드 내부 배선 시 `IBT-4 ×3`·`15 A / 30 mA` 누전차단기·듀얼 SMPS로 업그레이드, `DR-013`). 실물 통전 전 AC 단자 절연, 공통 GND, 릴레이 `H/L` 점퍼, 솔레노이드 SMPS `12 V` 출력을 반드시 확인하세요.

```mermaid
flowchart TD
    subgraph Inputs["Inputs"]
        B[Analog Joystick<br/>A0 HORZ / A1 VERT]
        C[Buttons INPUT_PULLUP<br/>D2 START / D3 GRAB-RELEASE]
        D[TCRT5000 IR Sensors x3<br/>D4 / D5 / D6]
    end

    A[Arduino Uno R3<br/>Screw Shield 1.0]

    subgraph Actuation["Actuation & External Power (15A/30mA ELCB)"]
        E1[IBT-4 Driver #1<br/>X: D7-D8]
        E2[IBT-4 Driver #2<br/>Y: D9-D10]
        E3[IBT-4 Driver #3<br/>Z: D11-D12]
        F1[DC Geared Motors<br/>X-Axis & Y-Axis]
        F2[DC Geared Motor<br/>Z-Axis Drum]
        G[Relay Module<br/>D13]
        H[Solenoid<br/>Continuous ON in GRABBED]
        P1[Motor SMPS<br/>AC-DC 5V / 5A]
        P2[Solenoid SMPS<br/>Verify 12V]
    end

    subgraph Feedback["UI Feedback (Uno Direct)"]
        I[1602 LCD I2C<br/>A4 SDA / A5 SCL]
        J[Passive Buzzer<br/>A2]
    end

    B --> A
    C --> A
    D --> A
    A --> E1
    A --> E2
    A --> E3
    P1 --> E1
    P1 --> E2
    P1 --> E3
    E1 --> F1
    E2 --> F1
    E3 --> F2
    A --> G
    P2 --> G
    G --> H
    A --> I
    A --> J
```

### 현재 단일 아두이노 핀 배치
| 기능 | Arduino 핀 | 연결 대상 | 비고 |
| :--- | :--- | :--- | :--- |
| 조이스틱 X | `A0` | Joystick `HORZ` | 아날로그 입력 |
| 조이스틱 Y | `A1` | Joystick `VERT` | 아날로그 입력 |
| START 버튼 | `D2` | 푸시 버튼 | `INPUT_PULLUP` |
| GRAB/RELEASE 버튼 | `D3` | 푸시 버튼 | `INPUT_PULLUP` (통합 버튼) |
| 득점 센서 1 | `D4` | TCRT5000 `OUT` | 10점 (설정 가능) |
| 득점 센서 2 | `D5` | TCRT5000 `OUT` | 20점 (설정 가능) |
| 득점 센서 3 | `D6` | TCRT5000 `OUT` | 30점 (설정 가능) |
| X축 모터 | `D7` / `D8` | `IBT-4 #1` `IN1` / `IN2` | MOSFET H-브리지 (`DR-013`) |
| Y축 모터 | `D9` / `D10` | `IBT-4 #2` `IN1` / `IN2` | MOSFET H-브리지 (`DR-013`) |
| Z축 모터 | `D11` / `D12` | `IBT-4 #3` `IN1` / `IN2` | MOSFET H-브리지 (`DR-013`) |
| 솔레노이드 릴레이 | `D13` | Relay `IN` | `GRABBED` 중 연속 ON |
| 부저 | `A2` | 패시브 부저 | `tone()` 출력 |
| 예비 | `A3` | 미사용 | 예약 |
| LCD SDA | `A4` | I2C `SDA` | 1602 LCD (`0x27` 잠정) |
| LCD SCL | `A5` | I2C `SCL` | 1602 LCD (`0x27` 잠정) |
| USB 시리얼 | `D0` / `D1` | 예약 | USB 디버깅 및 업로드 |

회로·핀 배치 상세: [docs/electronics/arduino-pin-map.md](docs/electronics/arduino-pin-map.md)

### 게임 동작 및 상태 머신
```mermaid
stateDiagram-v2
    [*] --> WAIT_START
    WAIT_START --> READY: START pressed (reset score & 60s timer)
    READY --> GRABBED: GRAB/RELEASE 1st press (Solenoid ON, X/Y enabled)
    GRABBED --> RELEASE_DOWN: GRAB/RELEASE 2nd press (Solenoid OFF, Z down)
    RELEASE_DOWN --> RELEASE_UP: Z_DOWN_TIME elapsed (700ms TEMPORARY)
    RELEASE_UP --> READY: Z_UP_TIME elapsed (700ms TEMPORARY)
    READY --> GAME_OVER: 60s timer expired
    GRABBED --> GAME_OVER: 60s timer expired (Solenoid OFF, motors STOP)
    RELEASE_DOWN --> GAME_OVER: 60s timer expired (all motors STOP)
    RELEASE_UP --> GAME_OVER: 60s timer expired (all motors STOP)
    GAME_OVER --> READY: START pressed (new game)
```

제어 시스템 상세: [docs/control-system/game-flow.md](docs/control-system/game-flow.md) | [docs/control-system/state-machine.md](docs/control-system/state-machine.md)

## 🛠️ 기술 스택
| 구분 | 사용 기술 |
| :--- | :--- |
| **언어** | Arduino (C/C++) / Python |
| **라이브러리·엔진** | `Wire` / `LiquidCrystal_I2C` / `MuJoCo` / `Blender (bpy)` |
| **하드웨어** | Arduino Uno R3 (`Screw Shield 1.0`) / `IBT-4` ×3 / `540K300` DC 기어드 모터 ×3 / `15A/30mA` 누전차단기·듀얼 SMPS / TCRT5000 ×3 / 릴레이＋`CBS12400320` 솔레노이드 / 1602 I2C LCD / 패시브 부저 |
| **시뮬레이션·도구** | Wokwi (4단계 회로 검증) / MuJoCo Studio (3D 물리 시뮬레이션) |

## 💡 기술적 고민 및 개발 이력
* **PDCA 기반 보드 아키텍처 재설계:** 초기 2보드 UART 연동(`Demo-1`) → 입출력 보드 독립 분리 검토 → 제작 여건과 핀 제약을 고려한 **단일 Arduino Uno R3 통합 및 리미트 스위치 제거**로 아키텍처를 단순화했습니다([design-decisions.md](docs/development-history/design-decisions.md)).
* **펌웨어 신뢰성 개선:** [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino)에서 ① `RELEASE_DOWN` / `RELEASE_UP` 중 득점 누락 버그 수정(`updateSensors()`), ② 시작 시 오검출 방지 `scoreSensorsArmed` 도입, ③ 16자 고정폭 패딩으로 LCD 깜빡임 완화, ④ `updateJoystick()`의 명시적 `if / else if / else` 분기로 L298N `IN1–IN4` 마이크로초 단위 `LOW` 글리치를 제거했습니다.
* **하드웨어 안전 및 BOM 정비:** 역기전력 플라이백 다이오드 확인, L298N 적합성 기준(정격/기동/스톨 전류·발열), 외부 전원 분리 기준을 정리하고 한·일 실물 BOM 및 일본어 제출본([docs/bom/BOM-notes.md](docs/bom/BOM-notes.md))을 구축했습니다.
* **조립 전 End-to-End 시뮬레이션:** Wokwi 4단계 회로 시뮬레이션에 더해 2020 알루미늄 프레임, X/Y 벨트-풀리 갠트리, 3홀 득점판·리턴 슈트, 윈치·솔레노이드·3발 클로를 Blender CAD 메시와 MuJoCo 물리 엔진으로 검증했습니다([simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)).

### 단계별 보드 변천 (Wokwi)
| 단계 | Wokwi 프로젝트 | 구성 및 배경 |
| :--- | :--- | :--- |
| **Stage 1 (Demo-1)** | [480097044793910273](https://wokwi.com/projects/480097044793910273) | 초기 2보드 UART 연동 구상 (X/Y/Z 리미트 스위치 포함) |
| **Stage 2 (Input Board)** | [480317286008085505](https://wokwi.com/projects/480317286008085505) | 입출력 분리 검토 — 입력 측 보드 (조이스틱, 버튼, 센서 3개, X/Y 리미트) |
| **Stage 2 (Output Board)** | [480317243630920705](https://wokwi.com/projects/480317243630920705) | 입출력 분리 검토 — 출력 측 보드 (모터 LED 6개, 릴레이/솔레노이드, 부저, LCD, Z 리미트) |
| **Stage 3 (Final)** | [480946866927629313](https://wokwi.com/projects/480946866927629313) | **단일 Arduino Uno R3** 통합 및 핀 제약 해결을 위한 **전 축 리미트 스위치 제거** |

![Stage 1 Demo-1 Board](simulation/wokwi-demo1/board.png)
![Stage 2 Input Board](simulation/wokwi-input-test/board.png)
![Stage 2 Output Board](simulation/wokwi-output-test/board.png)
![Stage 3 Final Board](simulation/wokwi-current/board.png)
![MuJoCo 3D Crane Game Simulation](simulation/mujoco-crane-sim/preview.png)

### 초기 안 vs. 현재 방향 비교
| 항목 | 초기 단계 (아카이브) | 현재 방향 (Final) |
| :--- | :--- | :--- |
| 컨트롤러 | Arduino Uno 2대 (UART 연동 → 입출력 독립) | 단일 Arduino Uno R3 (`D0/D1` 예약) |
| 축 리미트 스위치 | X/Y/Z 리미트 스위치 포함 | 모든 축 엔드스톱 리미트 스위치 제거 |
| 득점 센서 | Wokwi 포토레지스터(LDR) 모듈 | TCRT5000 반사형 IR 모듈 ×3 |
| 모터 모사/구동 | LED ×6 + 220Ω 저항 | `IBT-4` 드라이버 ×3 + DC 기어드 모터 ×3 (`DR-013`) |
| Z축 제어 | 상/하단 리미트 스위치 (`A2/A3`) | 고정 시간 제어 (`700ms` **TEMPORARY**, 실측 **PENDING**) |
| GRAB/RELEASE | 초기 플로차트의 분리/순차 로직 | 단일 통합 버튼 (`D3`) |
| 솔레노이드 구동 | 초기 테스트 500 ms 펄스 | `GRABBED` 상태 동안 연속 ON |

### 주요 링크 및 저장소 안내
* **Wokwi 시뮬레이션:** [Stage 1](simulation/wokwi-demo1/) | [Stage 2 Input](simulation/wokwi-input-test/) | [Stage 2 Output](simulation/wokwi-output-test/) | [Stage 3 Current](simulation/wokwi-current/)
* **3D 물리 시뮬레이션:** [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/) (`sim_plugin.py`, `viewer_plugin.py`, `messages.py`, `build_crane_meshes.py`)
* **펌웨어:** [firmware/current/claw_machine.ino](firmware/current/claw_machine.ino) | Wokwi 원본 스냅샷: [simulation/wokwi-current/sketch.ino](simulation/wokwi-current/sketch.ino) | 프로토타입: [firmware/prototypes/](firmware/prototypes/)
* **기구·전기·BOM·아카이브:** [docs/mechanical/mechanical-overview.md](docs/mechanical/mechanical-overview.md) | [docs/electronics/system-architecture.md](docs/electronics/system-architecture.md) | [docs/bom/BOM-notes.md](docs/bom/BOM-notes.md) | [docs/archive/INDEX.md](docs/archive/INDEX.md) | [CHANGELOG.md](CHANGELOG.md)

## 💻 설치 및 실행 방법
```bash
# 1. 레포지토리 클론
git clone https://github.com/Gimandol/arduino-claw-machine.git
cd arduino-claw-machine

# 2. Wokwi 브라우저 시뮬레이션 실행 (회로·로직 확인)
# 브라우저에서 https://wokwi.com/projects/480946866927629313 열기
# 로컬 아카이브: simulation/wokwi-current/ (sketch.ino, diagram.json, libraries.txt)

# 3. Arduino IDE로 실기 펌웨어 빌드 및 업로드
# Arduino IDE에서 firmware/current/claw_machine.ino 열기
# 필요 라이브러리: Wire (기본 내장), LiquidCrystal_I2C
# 보드(Arduino Uno) 및 시리얼 포트 선택 후 업로드
```

### 업로드 전 하드웨어 확인 항목 ([firmware/current/README.md](firmware/current/README.md))
1. `1602 I2C LCD` 주소 확인 (`0x27` vs `0x3F`)
2. 실물 `TCRT5000` 모듈의 `SENSOR_ACTIVE_STATE` (`LOW` vs `HIGH`) 확인
3. 실물 릴레이 모듈의 `RELAY_ACTIVE_LOW` (`false` vs `true`) 확인
4. 실물 부품 수령 후 `Z_DOWN_TIME` / `Z_UP_TIME` 실험 결정 (`700 ms`는 **TEMPORARY** 임시값)
5. 전 전력 인가 전 X/Y/Z 모터 회전 방향 및 프레임 끝단 동작 확인 (리미트 스위치·별도 기계적 스토퍼 없음)
6. **3D 물리 시뮬레이션:** [simulation/mujoco-crane-sim/](simulation/mujoco-crane-sim/)의 `sim_plugin.py` / `viewer_plugin.py`를 MuJoCo Studio에서 실행해 물리 거동과 상태 머신 확인 가능

## 🗺️ 설계 현황·안전 주의사항 및 향후 계획

### 설계 확정 상태 (2026-12-21 기준)
| 상태 | 항목 | 세부 내용 |
| :--- | :--- | :--- |
| **CONFIRMED** | 기구 치수·프레임·구동계 | 외곽 `565×627×822.5 mm` (`NFSL6-3030`), `KSRM45-400`, `XL` 벨트·풀리, `φ80/70/60` 득점 홀 |
| **CONFIRMED** | 알루미늄 가공(01–09) 완료 / 3D프린팅(10–15) | `01–09` 알루미늄 기계가공 완료(`2026-12-11`), 단품·통합 벤치 테스트 스케치(`lcd-test`, `sensor-test`, `actuator-test`, `bench_test`) 준비 완료. 클로(`10–13`)·조이스틱 커버(`14–15`) 3D 프린팅 제작 ([fabrication-notes.md](docs/mechanical/fabrication-notes.md)) |
| **CONFIRMED** | X/Y축 조이스틱 직접 구동 | 입력 방향에 따라 정/역방향 구동, 중립 시 즉시 정지 (별도 기계적 스토퍼 없음) |
| **CONFIRMED** | 가상 위치 추적·자동 복귀 미구현 | 소프트웨어 가상 좌표·이동 거리 계산·자동 원점 복귀 미구현 (`DR-010`) |
| **CONFIRMED** | Z축 고정 시간 제어 방식 | `millis()` 기반 고정 시간 제어 (`Z_DOWN_TIME`, `Z_UP_TIME` 상단 상수 관리) |
| **CONFIRMED** | 수령 부품 사양 (솔레노이드·LCD I2C) | 타카하 기공 `CBS12400320` (`32 Ω` / `12 V`·`0.375 A`·100% 연속 통전 대응, 외부 다이오드 필수) 및 `HW-61` `PCF8574T` (`0x27` 기본 주소) 실물 수령·확인 |
| **TEMPORARY** | 기존 Z축 `700 ms` 설정값 | 미교정 임시값이며 확정 사양이 아님 |
| **CONFIRMED** | 제어 보드 내부 배선 완료 (`2026-12-16`) | MDF 보드 내 `15 A / 30 mA` 누전차단기, 듀얼 SMPS, `Screw Shield 1.0`, `IBT-4 ×3`(`DR-013`), 릴레이, 부저, 레버식 단자대 소켓 배선 완료 ([hardware/photos/](hardware/photos/)) |
| **CONFIRMED** | 메인 프레임·갠트리 골격 조립 (`2026-12-21`) | `NFSL6-3030` 프레임, `KSRM45-400` 레일 ×3, `01–09` 가공품(`08 床板`·`09 操作盤` 포함), `116 ベアリングホルダー` 조립 완료 ([frame_gantry_assembly_2026-12-21.jpg](hardware/photos/frame_gantry_assembly_2026-12-21.jpg); 구동계·모터·클로·전장부 미장착) |
| **PENDING** | `540K300` 모터·`IBT-4`·전원 실기 확인 | `IBT-4` `HIGH` 100% 구동 테스트, `5 V / 5 A` SMPS 조정, 솔레노이드 SMPS `12 V` 실측, `~8 V` 배터리→DC잭 확인, 릴레이 `H/L` 점퍼 일치, AC 단자 절연 차회 진행 예정 |
| **PENDING** | 실제 Z축 하강·상승 시간 | 부품 수령 후 작동 실험(`TST-MOT-03`)으로 최종 결정 |
| **PENDING** | 솔레노이드 파지력·반복 신뢰성·발열 | `12 V` 실기 파지력(`~1.80 N @ 10 mm`) 및 게임 주기 발열을 반복 실험(`TST-SOL-03`)으로 검증 |
| **PENDING** | 조립 후 최종 통합 성능 검증 | 모터 방향·속도, 센서 정확도, 전원 안정성 실기 검증 ([tests/integration-test.md](tests/integration-test.md)) |

### 현재 한계 및 안전 주의사항
* **Z축 위치 피드백 없음:** 고정 시간 제어(`700 ms` 임시값)는 물리적 끝단을 감지할 수 없으므로 실물 시간 교정이 필수입니다.
* **외부 전원 필수:** DC 모터와 솔레노이드를 Arduino 5V 레일에서 직접 구동하지 마세요. 플라이백 다이오드 보호와 공통 GND를 반드시 확인하세요.
* **비상 정지 스위치 미탑재:** 현재 설계에는 하드웨어 E-Stop 스위치가 포함되어 있지 않습니다.
* **시뮬레이션 vs. 실물 검증 구분:** Wokwi·MuJoCo는 로직/기구학 검증용이며, `tests/`의 모든 실물 테스트는 부품 수령 및 조립 전까지 `Not tested` 상태입니다(상세: [docs/electronics/safety-checklist.md](docs/electronics/safety-checklist.md) / [OPEN_ISSUES.md](OPEN_ISSUES.md)).

### 향후 계획
* [x] SolidWorks STEP CAD 아카이브(`hardware/mechanical-drawings/Crane_Game.STEP.zip`, `2026-12-09`), 알루미늄 부품 `01–09` 기계가공(`2026-12-11`), 제어 보드 내부 배선(`2026-12-16`), 및 메인 프레임·갠트리 골격 조립(`2026-12-21`, `hardware/photos/`) 완료
* [ ] 통전 전 안전 점검(AC 절연, `~8 V` 배터리→DC잭 확인, 솔레노이드 SMPS `12 V` 실측, 릴레이 `H/L` 점퍼 일치) 및 `IBT-4` / `Z_DOWN_TIME`·`Z_UP_TIME` 실험 교정 (`TST-MOT-03`)
* [ ] 솔레노이드 반복 작동·발열 실험 (`TST-SOL-03`) 및 `TCRT5000` 감도·극성 교정
* [ ] 조립 완료 후 실물 벤치 및 통합 테스트 수행 ([tests/integration-test.md](tests/integration-test.md))
* [ ] 최종 완제품 조립 사진 추가 ([OPEN_ISSUES.md](OPEN_ISSUES.md))

</details>
