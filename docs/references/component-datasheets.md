# Component Datasheets & Reference Specs / 주요 부품 사양 / 主要部品仕様

> Values marked **TBD** must be measured or confirmed from actual purchased hardware before final integration.

| Component | Model / Reference | Key Known Specs | Items to Verify on Physical Part |
|---|---|---|---|
| Controller | Arduino Uno R3 | ATmega328P, 5V logic, 14 digital I/O, 6 analog inputs | Genuine/compatible USB driver |
| Reflective IR Sensor (x3) | TCRT5000 5V 1-Way Module | 5V supply, 1–25 mm stated detection range, digital OUT (0/1) | Actual detection polarity (`LOW` vs `HIGH`), pot threshold |
| Motor Driver (x2) | L298N Dual H-Bridge | Dual channel H-bridge; significant Vce drop & heat under load | ENA/ENB jumper state, thermal rise with actual motors |
| Display | 1602 LCD + I2C Backpack | 16×2 characters, I2C (`A4` SDA, `A5` SCL) | Actual I2C address (`0x27` vs `0x3F`), contrast pot |
| DC Geared Motors (x3) | **TBD** | X, Y, Z axes | Rated voltage, load current, stall current |
| Solenoid (x1) | **TBD** | Driven via relay (`D13`) | Rated voltage, current, **100% continuous-duty rating** |
| Relay Module (x1) | **TBD** | Driven by `D13` | Trigger polarity (Active HIGH vs LOW), DC inductive contact rating |
| Passive Buzzer (x1) | Standard 5V Passive Buzzer | Driven by `tone()` on `A2` | Sound level & pin polarity |
