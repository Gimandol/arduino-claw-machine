# Arduino Uno R3 Pin Map / 아두이노 핀 배치표 / Arduinoピン配置表

> **Reference Revision:** Current Single-Arduino Uno R3 Design (`Screw Shield 1.0`, `IBT-4 ×3` per `DR-013`, supersedes 2-board Wokwi & `L298N` pin maps).

| Arduino Pin | Signal / Function | Direction | Connected Module / Pin | Electrical / Firmware Notes |
|---|---|---|---|---|
| `D0` (RX) | USB Serial RX | Reserved | USB-Serial | Keep free for upload & debug |
| `D1` (TX) | USB Serial TX | Reserved | USB-Serial | Keep free for upload & debug |
| `D2` | `BTN_START` | Input | START Pushbutton | `INPUT_PULLUP` (Active `LOW`) |
| `D3` | `BTN_GRAB_RELEASE` | Input | GRAB/RELEASE Pushbutton | `INPUT_PULLUP` (Active `LOW`), combined button |
| `D4` | `SENSOR_1` | Input | TCRT5000 #1 `OUT` | 10 pts; verify polarity on hardware |
| `D5` | `SENSOR_2` | Input | TCRT5000 #2 `OUT` | 20 pts; verify polarity on hardware |
| `D6` | `SENSOR_3` | Input | TCRT5000 #3 `OUT` | 30 pts; verify polarity on hardware |
| `D7` | `X_IN1` | Output | `IBT-4 #1` `IN1` | X-axis motor direction (`DR-013`; supersedes `L298N #1`) |
| `D8` | `X_IN2` | Output | `IBT-4 #1` `IN2` | X-axis motor direction (`DR-013`; supersedes `L298N #1`) |
| `D9` | `Y_IN1` | Output | `IBT-4 #2` `IN1` | Y-axis motor direction (`DR-013`; supersedes `L298N #1`) |
| `D10` | `Y_IN2` | Output | `IBT-4 #2` `IN2` | Y-axis motor direction (`DR-013`; supersedes `L298N #1`) |
| `D11` | `Z_IN1` | Output | `IBT-4 #3` `IN1` | Z-axis motor direction (`DR-013`; supersedes `L298N #2` Ch A+B parallel) |
| `D12` | `Z_IN2` | Output | `IBT-4 #3` `IN2` | Z-axis motor direction (`DR-013`; supersedes `L298N #2` Ch A+B parallel) |
| `D13` | `SOLENOID_RELAY` | Output | Relay Module `IN` | `CBS12400320` (`DC 12 V / 0.375 A`, external `1N4007` flyback diode mandatory); continuous ON in `GRABBED`; **check `H/L` jumper** (2026-12-16 photo shows `H` pin exposed → likely Active LOW vs `RELAY_ACTIVE_LOW = false`) |
| `A0` | `JOY_X` | Analog In | Joystick `HORZ` | 0–1023 analog read (`SW` pin unused) |
| `A1` | `JOY_Y` | Analog In | Joystick `VERT` | 0–1023 analog read (`SW` pin unused) |
| `A2` | `BUZZER_PIN` | Output | Passive Buzzer | `tone()` frequency output |
| `A3` | Spare | Unused | — | Reserved for future expansion |
| `A4` | `I2C SDA` | I2C | 1602 LCD I2C `SDA` | `HW-61 / PCF8574T` on mini breadboard jig (`A0–A2` open → `0x27` hardware default; verify via I2C scanner) |
| `A5` | `I2C SCL` | I2C | 1602 LCD I2C `SCL` | `HW-61 / PCF8574T` on mini breadboard jig (`A0–A2` open → `0x27` hardware default; verify via I2C scanner) |
