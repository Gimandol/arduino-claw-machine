# 3D Physics & Robotics Simulation (MuJoCo Studio + Blender CAD) / 3D 물리 로보틱스 시뮬레이션 / 3D物理ロボティクスシミュレーション

![MuJoCo 3D Crane Game Demo](demo.gif)

![MuJoCo 3D Crane Game Simulation Preview](preview.png)

## Overview / 개요 / 概要
**KR:** 아두이노 크레인 게임의 기구부(2020 V-slot 알루미늄 프레임, 벨트·풀리 2축 갠트리, 3홀 득점판 및 10/20/30점 아노다이징 링, 하부 경사 리턴 슈트 및 전면 회수 트레이, 전면 조작 패널, 윈치 드럼, 솔레노이드 플런저, 3발 클로)를 Blender CAD 메시와 **MuJoCo 물리 엔진**으로 구현한 3D 로보틱스 시뮬레이션입니다.

**JP:** Arduinoクレーンゲームの機構部（2020 V-slotアルミフレーム、ベルト・プーリー2軸ガントリー、10/20/30点色分けリング付き3穴デッキ、下部リターンシュート・前面トレイ、操作パネル、ウインチドラム、ソレノイドプランジャ、3本爪グリッパ）をBlender CADメッシュと **MuJoCo物理エンジン** で再現した3Dロボティクスシミュレーションです。

## Key Simulated Mechanics / 구현된 주요 물리·제어 요소
- **Frame & Gantry:** 2020 aluminum extrusion frame + twin-rail X/Y belt-and-pulley gantry (`X/Y ∈ [-0.165, +0.165] m`)
- **Z-Axis Winch & Claw:** Drum radius `13 mm`, max extension `192 mm`, stepped solenoid housing with retracting pull-plunger + 3-prong claw lifting `42 mm` balls
- **Scoring Deck & Return Chute:** 3 circular scoring holes (`radius 36 mm`) in triangular layout (`10 / 20 / 30 pts`) feeding a sloped under-deck return chute into the front collection tray
- **Control Logic Mirror:** Mirrors the single-Arduino state machine (`60 s` timer, `START`, `D3` combined `GRAB/RELEASE` button, joystick X/Y control, and score tracking) via MuJoCo Studio's interactive GUI

## Files / 파일 구성
- [sim_plugin.py](sim_plugin.py) — MuJoCo `MjSpec` scene builder, winch/claw physics, scoring detection, and state machine (`SimPlugin`)
- [viewer_plugin.py](viewer_plugin.py) — MuJoCo Studio interactive control panel (`ViewerPlugin`: joystick, START, GRAB/RELEASE, score/timer HUD)
- [messages.py](messages.py) — Snapshot and control event dataclasses between `SimPlugin` and `ViewerPlugin`
- [build_crane_meshes.py](build_crane_meshes.py) — Headless Blender (`bpy`) procedural CAD mesh generator
- `meshes/*.obj` — 20 exported Blender visual CAD meshes
- [preview.png](preview.png) — 4-panel MuJoCo physics render (Hero 3/4 view, claw lifting 42 mm ball, color-coded 10/20/30pt rings, scored ball in front tray)

> **CAD Parity Note (2026-12-08):**
> - **KR:** 본 MuJoCo 시뮬레이션(`2026-12-03`)은 팀 CAD 도면 확정 전에 제어 상태 머신·기구학(벨트 갠트리, 윈치, 솔레노이드 3발 클로, 3홀 득점 판정)을 사전 검증하기 위해 제작한 **개념 검증용 모델**입니다(`2020` 프레임, 균일 `φ72 mm` 홀 + 리턴 슈트). 이후 확정된 실물 CAD(`2026-12-08`)는 `NFSL6-3030`(`565×627×822.5 mm`), `φ80/70/60 mm` 득점 홀 등을 사용하므로, 제어/로직 검증 목적상 시뮬레이션 코드·메시 수정은 필수가 아니며 실물 CAD 치수 일치가 필요할 때만 선택적으로 재빌드하면 됩니다.
> - **JP:** 本MuJoCoシミュレーション（`2026-12-03`）はCAD図面確定前に制御状態機械と機構動作を事前検証するための**概念検証モデル**です（`2020`フレーム、均一`φ72 mm`穴＋リターンシュート）。確定した実機CAD（`2026-12-08`）は`NFSL6-3030`（`565×627×822.5 mm`）および`φ80/70/60 mm`穴を採用していますが、制御ロジック検証上シミュレーションの修正は必須ではありません。
