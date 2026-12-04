# Arduino Uno R3 Pin Map / 아두이노 핀 배치표 / Arduinoピン配置表

> **Reference Revision:** Current Single-Arduino Uno R3 Design (supersedes 2-board Wokwi test pin maps).

| Arduino Pin | Signal / Function | Direction | Connected Module / Pin | Electrical / Firmware Notes |
|---|---|---|---|---|
| `D0` (RX) | USB Serial RX | Reserved | USB-Serial | Keep free for upload & debug |
| `D1` (TX) | USB Serial TX | Reserved | USB-Serial | Keep free for upload & debug |
| `D2` | `BTN_START` | Input | START Pushbutton | `INPUT_PULLUP` (Active `LOW`) |
| `D3` | `BTN_GRAB_RELEASE` | Input | GRAB/RELEASE Pushbutton | `INPUT_PULLUP` (Active `LOW`), combined button |
| `D4` | `SENSOR_1` | Input | TCRT5000 #1 `OUT` | 10 pts; verify polarity on hardware |
| `D5` | `SENSOR_2` | Input | TCRT5000 #2 `OUT` | 20 pts; verify polarity on hardware |
| `D6` | `SENSOR_3` | Input | TCRT5000 #3 `OUT` | 30 pts; verify polarity on hardware |
| `D7` | `X_IN1` | Output | L298N #1 `IN1` | X-axis motor direction |
| `D8` | `X_IN2` | Output | L298N #1 `IN2` | X-axis motor direction |
| `D9` | `Y_IN1` | Output | L298N #1 `IN3` | Y-axis motor direction |
| `D10` | `Y_IN2` | Output | L298N #1 `IN4` | Y-axis motor direction |
| `D11` | `Z_IN1` | Output | L298N #2 `IN1` | Z-axis motor direction |
| `D12` | `Z_IN2` | Output | L298N #2 `IN2` | Z-axis motor direction |
| `D13` | `SOLENOID_RELAY` | Output | Relay Module `IN` | Continuous ON in `GRABBED`; verify Active HIGH/LOW |
| `A0` | `JOY_X` | Analog In | Joystick `HORZ` | 0–1023 analog read |
| `A1` | `JOY_Y` | Analog In | Joystick `VERT` | 0–1023 analog read |
| `A2` | `BUZZER_PIN` | Output | Passive Buzzer | `tone()` frequency output |
| `A3` | Spare | Unused | — | Reserved for future expansion |
| `A4` | `I2C SDA` | I2C | 1602 LCD I2C `SDA` | Provisional address `0x27` (check `0x3F`) |
| `A5` | `I2C SCL` | I2C | 1602 LCD I2C `SCL` | Provisional address `0x27` (check `0x3F`) |
