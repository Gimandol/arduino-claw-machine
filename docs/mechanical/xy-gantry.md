# X/Y Gantry Mechanism / X·Y축 갠트리 기구 / X・Y軸ガントリー機構

## Purpose / 목적 / 目的
**KR:** 조이스틱 입력에 따라 클로 캐리지를 수평 평면(X, Y)에서 수동 위치 결정한다.
**JP:** ジョイスティック入力に応じて爪キャリッジを水平面（X・Y方向）で手動位置決めする。

## Design Elements / 설계 요소 / 設計要素
- **Linear Guides & Mounts:** `104` `KSRM45-400` 리니어 레일 ×3, `105` `PBT10` 필로우 블록 ×4 (`01 PBT台` ×4), `02 板1`, `04 板2`.
- **Belt, Pulley & Shaft Drive:**
  - `109` `ATP31XL025-B-P10` 풀리 ×4, `110` `A2017-BP-10-555` 샤프트 ×2 *(STEP 실측 길이 **`φ10 × 552.00 mm`** — `555` vs `552 mm` 절단 길이 확인 필요)*, `111` `430XL025` 타이밍 벨트 ×2
  - `115` `ATP19XL025-B-P6` 풀리 ×2, `116` `ベアリングホルダー` ×1 (`06 ベアリングホルダー台`, STEP 상 **`軸受台（カタログ外）`** `47×38×12 mm` 모델), `117` `408XL025` 타이밍 벨트 ×1, `118` `A2017-BP-6-40` 샤프트 ×1
  - `114` `DS1-30` 평치차 ×1, `126` `平歯車2` → **MISUMI `GEABP1.0-30-10-B-10`** ×1 (`POM`, 모듈 `1.0`, `30T`, 치폭 `10 mm`, 보스형 `φ10` 축경, `DS1-30`과 1:1), `03 ベルト抑え` ×3
- **Actuators:** `112` `ギアードモーター 540` ×2 (STEP 내부 모델 **`540K300`**, Tamiya `AO-8037`, 감속비 `300:1`, `7.2 V` 공칭 `54–55 rpm` / 무부하 `1.2 A`; `113 モーターブラケット 540用` ×2, `05 モーター台1` / `07 モーター台2` 장착; `L298N #1` Ch A = X축, Ch B = Y축 — 실제 수령 모터 형번 및 L298N 보호 대책은 [motor-driver.md](../electronics/motor-driver.md) 참조).
- **Guides & Frame Stiffness:** `NFSL6-3030` 압출 프레임에 볼트·너트로 체결하여 직각도와 벨트 장력을 조정 가능하게 설계.
- **Effective Travel & End-of-Travel Interference (STEP 2026-12-09 검증):**
  - **X축 유효 이동거리:** **`335.0 mm`** (`400 mm` 레일 − `65 mm` 슬라이더, 양 끝단 브래킷까지 `9.0 mm` 여유).
  - **Y축 유효 이동거리:** 레일 이론값은 `335.0 mm`이나, 전진 끝단(`+Y`)에서 `モーター-2`가 우측 전방 `PBT10-3`에 **`34.0 mm` 먼저** 간섭하고 후진 끝단(`-Y`)에서 `ATP19XL025-B-P6`·`シャフト6`이 후방 `PBT10-2`/`PBT10-4`에 **`10.0 mm` 먼저** 간섭하여 **실효 스트로크 약 `291.0 mm`**.
- **Mechanical Travel Limits (`DR-010`):** 현재 단일 보드 핀 배치에는 X/Y 리미트 스위치가 없고 별도 기계적 스토퍼도 설치하지 않으므로(`DR-010`), 조이스틱 중립 복귀로 정지하며 특히 Y축 끝단 모터·풀리 충돌 및 스톨 전류 과부하를 주의해야 한다.

## Open Items / 미확정 항목 / 未確定事項
- Physical confirmation of `540` motor model (`540K300` vs actual unit), rated voltage, and stall current
- Confirmation of `110 シャフト` length (`555 mm` vs `552 mm`) and Y-axis end-stop/bumper policy for `モーター-2`/`ATP19XL025` interference
