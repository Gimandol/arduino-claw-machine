# Solenoid & Relay Control / 솔레노이드 및 릴레이 제어 / ソレノイド・リレー制御

## 1. Confirmed Hardware Specification (`2026-12-09`, Received) / 실물 수령 사양 확정 / 実物受領仕様
- **Model:** Takaha Kiko Push Solenoid **`CBS12400320`** (タカハ機工 プッシュソレノイド `CBS1240`, MonotaRO order code `40638439`, [photo](../../hardware/photos/solenoid_CBS12400320.jpg))
- **Type & Coil:** Open-frame push-screw solenoid (`32 Ω` bare 2-wire coil, no polarity, **no built-in flyback diode**), with return spring and `M3` threaded push bar.
- **Electrical Rating:**
  - **DC 12 V (Recommended):** `0.375 A` (`4.5 W`), **100% continuous duty** — directly compatible with the `GRABBED` continuous-ON firmware.
  - **DC 24 V (Avoid for continuous hold):** `0.75 A` (`18 W`), **25% duty cycle max** — overheating/burnout risk if held ON continuously in `GRABBED`.
- **Dimensions & Force:** Frame `24 × 29 × 40 mm`, plunger `φ12 mm`, mass ~`148 g`, `10 mm` nominal stroke (`16 mm` max), ~`1.80 N` (~`183 gf`) push force at `10 mm` (DC 12 V continuous), `4×M3` tapped mounting holes on both faces.

## 2. Electrical Interface / 전기적 연결 / 電気接続
- **Control Pin:** Arduino `D13` → Red 1-Channel Relay Module `IN`
- **Load:** `CBS12400320` powered by dedicated External Solenoid DC Power Supply (`ソレノイド` silver SMPS — **must verify `DC 12 V` output with multimeter before connecting coil**) through relay contacts, with an external reverse-parallel flyback diode (e.g., `1N4007`) across the coil terminals.
- **Verify Trigger Polarity & `H/L` Jumper (`2026-12-16` Inspection `[PENDING]`):** 제어 보드 사진([driver_IBT4_relay_closeup_2026-12-16.jpg](../../hardware/photos/driver_IBT4_relay_closeup_2026-12-16.jpg))상 빨간 릴레이 모듈의 `H/L` 선택 점퍼에서 **`H` 쪽 핀이 노출(즉 `L` = Active LOW 설정 추정)**되어 있으나, 현재 `claw_machine.ino` 상단은 `RELAY_ACTIVE_LOW = false` (Active HIGH)이다. 다음 작업 시 점퍼를 `H`로 옮기거나 코드의 `RELAY_ACTIVE_LOW`를 `true`로 맞추고, 솔레노이드 SMPS OFF 상태에서 `bench_test.ino` (`h`/`l`/`t`)로 먼저 확인한다. *(참고: `D13`은 업로드/리셋 시 부트로더가 깜빡이므로 업로드 중에는 솔레노이드 SMPS 전원을 끈다.)*

## 3. Operational Requirement & Thermal Policy (2026-12-05) / 동작 요구사항 및 발열 평가
- **Gameplay Duty:** 1차 GRAB/RELEASE 버튼 입력 시 솔레노이드를 ON하고(`GRABBED`), 2차 버튼 입력(또는 60초 게임 종료) 시 OFF한다.
- **2026-12-05 Thermal Assessment Policy:** 실제 게임 플레이에서는 솔레노이드가 장시간 연속 작동하는 구조가 아니므로, 장시간 연속 통전을 전제로 한 과도한 발열 대책을 설계의 핵심 문제로 취급하지 않는다.
- **Verification Required `[PENDING]`:** 단, 실제 실험 결과가 없는 상태에서 발열 문제가 없다고 확정하지 않는다. 실제 부품을 수령한 뒤 반복 작동 실험(`TST-SOL-03`)을 통해 발열과 작동 신뢰성을 확인하고, 실제 작동 조건에 맞춰 최종 사용 가능성을 판단한다.

## 4. Hardware Safety Verifications `[PENDING]` / 필수 안전 검증 항목
1. **Repeated-Operation Reliability, 12 V Grip Force & Thermal Check (`TST-SOL-03`):** 실제 게임 사용 주기에 맞춘 반복 작동 시 코일 온도 상승, 12 V 구동 파지력(`~1.80 N @ 10 mm`), 및 파지/해제 신뢰성을 실측 확인한다.
2. **Inductive Load Flyback Protection (역기전력 보호):** `CBS12400320`은 보호 다이오드가 미내장된 2선식 유도성 부하(코일)이므로, OFF 시 역기전력 억제를 위해 코일 양단에 플라이백 다이오드(예: `1N4007`)를 극성에 맞게(캐소드 `+` / 애노드 `-`) 병렬 장착한다.
3. **Push vs. Pull Direction & Relay Contact Rating:** 통전 시 검은 플런저 측이 당겨지고 반대편 `M3` 푸시바가 밀려 나오므로 클로 링크(`10–13`) 동작 방향과 맞춰 조립하며, 릴레이 접점이 DC 12 V 유도 부하(`0.375 A`)를 안전하게 개폐할 수 있는지 확인한다.
