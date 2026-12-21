# Hardware Artifacts Directory / 하드웨어 자료 디렉터리 / ハードウェア資料

Place physical engineering artifacts in the appropriate subdirectories as the build progresses:
- `circuit-diagrams/` – Final electrical schematics (KiCad / EasyEDA / PDF)
- `wiring-reference/` – Panel & terminal wiring harnesses and pinout labels
- `mechanical-drawings/` – CAD assemblies, 2D part drawings, DXF/STEP files
- `fabrication/` – University aluminum stock & bolt/nut specification PDFs, machining plans
- `photos/` – Physical assembly, received part verification, sensor bracket, and bench-test photos
  - `solenoid_CBS12400320.jpg` – Takaha Kiko Push Solenoid `CBS12400320` (MonotaRO `40638439`, received 2026-12-09)
  - `lcd_i2c_backpack_HW61_PCF8574T.jpg` – 1602 LCD I2C Backpack `HW-61` / `PCF8574T` 2-pack (`0x27` default, received 2026-12-09)
  - `control_board_wiring_2026-12-16.jpg` – MDF control board internal wiring (`15 A / 30 mA` ELCB, dual SMPS, Arduino Uno R3 + `Screw Shield 1.0`, `IBT-4 ×3`, 1-ch relay, WAGO lever sockets, blue battery)
  - `driver_IBT4_relay_closeup_2026-12-16.jpg` – Close-up of `IBT-4` Z-axis MOSFET driver (`100uF 63V` cap, `470` inductor, 4-pin header) and red 1-ch relay (`H/L` jumper)
  - `lcd_1602_HW61_breadboard_2026-12-16.jpg` – `1602 LCD` + `HW-61` (`PCF8574T`) I2C backpack aligned 1:1 on mini breadboard (`LED` jumper installed, `A0–A2` open → `0x27`)
  - `joystick_module_spacers_2026-12-16.jpg` – 5-pin analog joystick (`GND/+5V/VRX/VRY/SW`) with 4 nylon mounting spacers
  - `frame_gantry_assembly_2026-12-21.jpg` – Main aluminum frame (`NFSL6-3030`) & gantry structural assembly (`01–09` machined parts, `KSRM45-400` linear rails ×3, `116` bearing holder, `08 床板` 3-hole scoring board with 5/4/3 PCD bolts, and `09 操作盤` control panel; drivetrain, 3× `540K300` motors, Z-drum/claw, and electronics pending)
