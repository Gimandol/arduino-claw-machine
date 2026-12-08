# X/Y Gantry Mechanism / X·Y축 갠트리 기구 / X・Y軸ガントリー機構

## Purpose / 목적 / 目的
**KR:** 조이스틱 입력에 따라 클로 캐리지를 수평 평면(X, Y)에서 수동 위치 결정한다.
**JP:** ジョイスティック入力に応じて爪キャリッジを水平面（X・Y方向）で手動位置決めする。

## Design Elements / 설계 요소 / 設計要素
- **Linear Guides & Mounts:** `104` `KSRM45-400` 리니어 레일 ×3, `105` `PBT10` 필로우 블록 ×4 (`01 PBT台` ×4), `02 板1`, `04 板2`.
- **Belt, Pulley & Shaft Drive:**
  - `109` `ATP31XL025-B-P10` 풀리 ×4, `110` `A2017-BP-10-555` 샤프트 ×2, `111` `430XL025` 타이밍 벨트 ×2
  - `115` `ATP19XL025-B-P6` 풀리 ×2, `116` `ベアリングホルダー` ×1 (`06 ベアリングホルダー台`), `117` `408XL025` 타이밍 벨트 ×1, `118` `A2017-BP-6-40` 샤프트 ×1
  - `114` `DS1-30` 평치차 ×1, `126` `平歯車2` ×1, `03 ベルト抑え` ×3
- **Actuators:** `112` `ギアードモーター 540` ×2 (`113 モーターブラケット 540用` ×2, `05 モーター台1` / `07 モーター台2` 장착; `L298N #1` Ch A = X축, Ch B = Y축 — 실제 전류 사양과 L298N 적합성 확인 필수, [motor-driver.md](../electronics/motor-driver.md) 참조).
- **Guides & Frame Stiffness:** `NFSL6-3030` 압출 프레임에 볼트·너트로 체결하여 직각도와 벨트 장력을 조정 가능하게 설계.
- **Mechanical Travel Limits (`DR-010`):** 현재 단일 보드 핀 배치에는 X/Y 리미트 스위치가 없고 별도 기계적 스토퍼도 설치하지 않으므로(`DR-010`), 조이스틱 중립 복귀로 정지하며 프레임 끝단 충돌 시 스톨 전류 과부하를 주의해야 한다.

## Open Items / 미확정 항목 / 未確定事項
- Exact effective X/Y travel stroke (mm)
- `ギアードモーター 540` exact rated voltage, no-load current, and stall current
