# Development Timeline / 개발 타임라인 / 開発タイムライン

> Exact dates are recorded only where verified. Earlier phases use approximate periods from project records.

| Phase | Period | Summary (KR) | Summary (JP) | Key Artifacts |
|---|---|---|---|---|
| **Phase 1** | Approx. Oct 2026 | 초기 기계 설계 구상: X/Y 갠트리, Z축 권취 드럼, 알루미늄 클로/서보 구상, 3개 득점 홀, 학교 지급 알루미늄 자재 검토 | 初期機械構想：X/Yガントリー、Z軸巻取ドラム、アルミ爪/サーボ構想、3得点穴、大学支給アルミ材検討 | `Claw_Machine_Design_Plan_KO_JA.docx` (Missing), `_Revised.docx` (Missing) |
| **Phase 2** | Late 2026 | 제어 플로우차트 작성: `millis()` 논블로킹 타이머, 상·하한 리미트 스위치 기반 Z축 제어, 이상 상태 처리 정의 | 制御フローチャート作成：`millis()`タイマ、上下リミットスイッチによるZ軸制御、異常状態処理を定義 | `크레인게임_제어플로우_한국어_편집본.docx` (Missing) |
| **Phase 3** | Late 2026 | 2보드 아두이노 아키텍처 검토 및 Wokwi 시뮬레이션 구축: 입력 보드(`SoftwareSerial` RX=D3, TX=D2) + 출력 보드(LED 모터 표시, LCD, 릴레이, 리미트 스위치) | 2ボードArduino構成検討およびWokwiシミュレーション構築：入力ボード（UART送信）＋出力ボード（LED表示・LCD・リレー・リミットSW） | [simulation/wokwi-input-test/](../../simulation/wokwi-input-test/), [simulation/wokwi-output-test/](../../simulation/wokwi-output-test/) |
| **Phase 4** | Late 2026 | Wokwi 트러블슈팅: UART `512,512,1,1` 초기값 문제, 버튼/센서 배선 수정, LDR 초기 오득점, LCD 공백, 중첩 `buttonPressed()` 버그 및 500ms 솔레노이드 펄스 수정 | Wokwiトラブルシューティング：UART初期値、配線修正、LDR開始時誤得点、LCD無表示、`buttonPressed()`二重判定、500msパルス修正 | [troubleshooting-history.md](troubleshooting-history.md) |
| **Phase 5** | Late 2026 | 단일 Arduino Uno R3 아키텍처 전환: 핀 배치 재설계(`D0/D1` 예약), GRAB/RELEASE 단일 버튼 통합, `GRABBED` 상태 솔레노이드 연속 ON, 시간 기반 Z축 제어(`700ms` 초기값), TCRT5000 반사형 IR 센서 선정 및 Arming 로직 정립 | 単一Arduino Uno R3化：ピン再配置（`D0/D1`予約）、GRAB/RELEASE統合ボタン、`GRABBED`連続ON、時間制御Z軸（初期値`700ms`）、TCRT5000採用およびArming論理確立 | [design-decisions.md](design-decisions.md), [firmware/current/claw_machine.ino](../../firmware/current/claw_machine.ino) |
| **Phase 6** | Late 2026 | 실물 BOM 정제: Wokwi 전용 LED/저항 및 일반 소모품 제외, 실제 제작 부품 중심 BOM 및 안전 체크리스트 정리 | 実機BOM整理：Wokwi専用LED/抵抗・汎用消耗品を除外し、実機製作部品中心のBOMと安全チェックリストを作成 | [docs/bom/BOM-notes.md](../bom/BOM-notes.md) |
| **Phase 7** | 2026-12-04 | GitHub 엔지니어링 아카이브 구축 및 Wokwi 원본 파일 회수·보존 | GitHubエンジニアリングアーカイブ構築およびWokwi原本ファイル回収・保存 | Repository `main` branch |
