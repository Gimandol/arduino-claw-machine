# Scoring Board & Sensor Mounting / 득점 보드 및 센서 장착 / 得点ボード・センサ取付

## Scoring Holes / 득점 홀 구성 / 得点穴構成
- **확정 판재 (`08 床板`, `2026/5/19`):** `440.00 × 500.00 mm`, `t2` (`A5052`).
- **3개 득점 홀 치수 (좌하단 원점 기준):**
  - 홀 1: **`φ80.00 mm`** @ `(130.00, 360.00)` (`P.C.D. 100.00`, `4×φ6.50` 센서/브래킷 취부홀)
  - 홀 2: **`φ70.00 mm`** @ `(310.00, 300.00)` (`P.C.D. 90.00`, `4×φ6.50`)
  - 홀 3: **`φ60.00 mm`** @ `(170.00, 150.00)` (`P.C.D. 80.00`, `4×φ6.50`)
- 각 홀의 배점은 펌웨어에서 설정 가능하며 현재 초기값은 **10점 / 20점 / 30점**이다(홀 직경별 배점 매핑은 최종 조립 시 확정).

## TCRT5000 Mounting Requirements / TCRT5000 장착 요구사항 / 取付要件
- **Sensing Principle:** 반사형 적외선(Reflective IR, 공칭 검출 거리 `1–25 mm`). 빔 차단형(Break-beam)이 아니므로 공 표면에서 반사된 적외선이 수광부로 돌아오는 각도와 거리를 확보해야 한다.
- **Bare-Hole Mounting (차광 커버 미사용):** 현재 BOM 기준 별도의 불투명 차광 커버를 사용하지 않는 노출 홀(Bare-hole) 장착으로 진행하며, 실물 조립 후 실내 조명 아래에서 온보드 가변저항(감도)을 교정한다.
- **Unverified Dimensions (see `OPEN_ISSUES.md`):**
  - Ball diameter & mass / 공 직경 및 질량 *(최소 홀 `φ60 mm`를 여유롭게 통과하도록 선정)*
  - Point mapping per hole (`φ80 / φ70 / φ60`) / 홀별 배점(10/20/30점) 최종 할당
  - Exact sensor-to-ball distance and mounting angle / 센서-공 거리 및 장착 각도

## Historical Alternative (Not Implemented) / 과거 대안(미적용)
- 초기 LDR 단계에서 홀 하부에 겹쳐진 탄성 얇은 막(Elastic Membranes) 2장을 두어 공이 통과할 때만 빛이 들어오게 하는 기계적 차광 아이디어를 검토했으나, TCRT5000 선정 이후 구현하지 않은 실험적 대안으로 보존한다.
