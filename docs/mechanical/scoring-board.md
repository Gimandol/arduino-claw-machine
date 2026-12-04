# Scoring Board & Sensor Mounting / 득점 보드 및 센서 장착 / 得点ボード・センサ取付

## Scoring Holes / 득점 홀 구성 / 得点穴構成
- 3개의 득점 홀을 배치하며 각 홀의 배점은 펌웨어에서 설정 가능(현재 초기값: **10점 / 20점 / 30점**).
- 각 홀을 통과한 공은 하부 공 회수 구역(Ball Collection Area)으로 모이도록 설계한다.

## TCRT5000 Mounting Requirements / TCRT5000 장착 요구사항 / 取付要件
- **Sensing Principle:** 반사형 적외선(Reflective IR, 공칭 검출 거리 `1–25 mm`). 빔 차단형(Break-beam)이 아니므로 공 표면에서 반사된 적외선이 수광부로 돌아오는 각도와 거리를 확보해야 한다.
- **Opaque Cover / Housing:** 외란광(실내 조명) 영향을 줄이기 위해 불투명 커버 또는 소형 하우징을 설치하되, 적외선 발광·수광 경로를 가리지 않도록 설계한다.
- **Unverified Dimensions (see `OPEN_ISSUES.md`):**
  - Ball diameter & mass / 공 직경 및 질량
  - Hole diameters & clearance / 득점 홀 직경 및 여유 간격
  - Exact sensor-to-ball distance and mounting angle / 센서-공 거리 및 장착 각도

## Historical Alternative (Not Implemented) / 과거 대안(미적용)
- 초기 LDR 단계에서 홀 하부에 겹쳐진 탄성 얇은 막(Elastic Membranes) 2장을 두어 공이 통과할 때만 빛이 들어오게 하는 기계적 차광 아이디어를 검토했으나, TCRT5000 선정 이후 구현하지 않은 실험적 대안으로 보존한다.
