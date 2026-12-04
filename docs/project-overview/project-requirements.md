# Project Requirements / 프로젝트 요구사항 / プロジェクト要件

## 1. Functional Requirements / 기능 요구사항 / 機能要件

| ID | Requirement (KR) | Requirement (JP) | Status |
|---|---|---|---|
| FR-01 | 조이스틱으로 X/Y축 수동 이동 제어 | ジョイスティックによるX/Y軸手動移動 | Current design |
| FR-02 | START 버튼으로 60초 게임 시작 및 점수/타이머 초기화 | STARTボタンで60秒ゲーム開始・スコア/タイマ初期化 | Current design |
| FR-03 | GRAB/RELEASE 1차 입력 시 솔레노이드 연속 ON 유지 및 X/Y 이동 허용 | GRAB/RELEASE 1回目押下でソレノイド連続ON維持・X/Y移動許可 | Current design |
| FR-04 | GRAB/RELEASE 2차 입력 시 솔레노이드 OFF 후 Z축 하강→상승 자동 수행 | GRAB/RELEASE 2回目押下でソレノイドOFF後、Z軸下降→上昇を自動実行 | Current design |
| FR-05 | 3개 득점 홀(10/20/30점)에 대해 TCRT5000으로 공 통과 1회만 가산 | 3つの得点穴（10/20/30点）をTCRT5000で1回のみ加算 | Current design |
| FR-06 | 게임 시작 시 센서 오검출 방지(Arming) 적용 | ゲーム開始時の誤検知防止（Arming機構）適用 | Current design |
| FR-07 | 1602 I2C LCD에 남은 시간과 현재 점수를 동시 표시 | 1602 I2C LCDに残り時間と現在スコアを同時表示 | Current design |
| FR-08 | 시간 종료 시 모든 모터 정지 및 솔레노이드 OFF | 時間終了時に全モータ停止・ソレノイドOFF | Current design |

## 2. Mechanical & Electrical Constraints / 기계·전기 제약 / 機械・電気制約

- **Materials:** 학교 지급 알루미늄 규격 자재 우선 사용 (정확한 치수는 원본 PDF 회수 후 확정).
- **Fastening:** 용접 최소화, 볼트·너트 기반 모듈형 체결, 가공 부품 수 최소화(초기 가이드 약 10개 이내 목표).
- **Controller:** Arduino Uno R3 1대 (`D0/D1` USB 시리얼 예약).
- **Power:** Arduino 5V로 모터/솔레노이드 구동 절대 금지; 외부 DC 전원 분리 및 공통 GND 확보.
- **Safety:** 솔레노이드 연속 통전 정격 및 플라이백 다이오드 보호 검증 필수; Z축 시간 제어 한계에 따른 물리적 스토퍼 필수.
