# Power System Architecture / 전원 시스템 구성 / 電源システム構成

## 1. Power Domains / 전원 계통 분리 / 電源系統の分離
1. **Logic Domain (5V):** Arduino Uno R3, Joystick, Pushbuttons, TCRT5000 (x3), 1602 I2C LCD, Passive Buzzer, Relay logic input.
2. **Motor Power Domain (External DC):** L298N #1 & #2 motor supply (`+12V` / `VS` terminal) powering X, Y, Z DC geared motors.
3. **Solenoid Power Domain (External DC 12 V):** Relay switched contacts powering the `CBS12400320` solenoid coil (**DC 12 V / `0.375 A` steady-state**; recommend `12 V / ≥ 1 A` regulated DC supply).

## 2. Hard Rules / 필수 준수 사항 / 厳守事項
- **NEVER power DC motors or the solenoid from the Arduino 5V pin.**
- **Common Ground (공통 GND):** Arduino GND와 L298N 로직 GND는 반드시 공통 접지로 연결해야 제어 신호가 정상 동작한다.
- **Supply Capacity:** 모터 전원은 X/Y 동시 구동 및 기동 전류(Inrush/Startup current)를 감당할 수 있어야 한다.
- **Combining Supplies:** 모터 전원과 솔레노이드 전원을 하나로 통합할지 분리 유지할지는 실제 정격 전압, 전류 용량, 스위칭 노이즈 영향을 측정한 뒤 결정한다 (현재는 분리 표기).
- **No Breadboards for High Current:** 모터 및 솔레노이드 대전류 경로는 브레드보드를 사용하지 말고 정격 전선과 견고한 단자로 배선한다.
