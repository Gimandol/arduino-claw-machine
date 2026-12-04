"""Shared message definitions between sim_plugin.py and viewer_plugin.py
for the Arduino Crane Game MuJoCo simulation.
"""

import dataclasses
from mujoco.studio import messages


@dataclasses.dataclass(frozen=True)
class ControlSnapshot(messages.Snapshot):
  """UI -> sim: live joystick (A0/A1), Z-axis motor, and hardware tuning."""

  joy_x: float = 0.0  # -1.0 (left) .. +1.0 (right)
  joy_y: float = 0.0  # -1.0 (front/holes) .. +1.0 (back/balls)
  z_dir: float = 0.0  # -1.0 (down) .. +1.0 (up)
  motor_speed: float = 0.35  # m/s (L298N fixed-speed gantry travel)
  grab_force: float = 3.5  # Solenoid claw closing torque/gain


@dataclasses.dataclass(frozen=True)
class SetTargetEvent(messages.Event):
  """UI -> sim: direct target X/Y/Z position from sliders."""

  x: float = 0.0
  y: float = 0.0
  z: float = 0.0


@dataclasses.dataclass(frozen=True)
class ButtonEvent(messages.Event):
  """UI -> sim: discrete Arduino button / game action."""

  # One of: 'start', 'd3_action', 'toggle_grab', 'auto_pick', 'reset_balls',
  #         'home', 'goto_hole_1', 'goto_hole_2', 'goto_hole_3'
  action: str = 'start'


@dataclasses.dataclass(frozen=True)
class SceneConfig(messages.Snapshot):
  """UI -> sim: structural scene parameters that rebuild the MjSpec."""

  seed: int = 42
  ball_count: int = 8


@dataclasses.dataclass(frozen=True)
class BakeEvent(messages.Event):
  """UI -> sim: bake current Python MjSpec scene into scene.xml."""


@dataclasses.dataclass(frozen=True)
class CraneTelemetry(messages.Snapshot):
  """sim -> UI: live Arduino state, 1602 LCD lines, sensors, and score."""

  game_state: str = 'IDLE'  # IDLE, PLAYING, GAME_OVER
  time_left: float = 60.0
  score: int = 0
  balls_scored: int = 0
  total_balls: int = 8
  solenoid_on: bool = False
  solenoid_on_duration: float = 0.0
  solenoid_overheat_warn: bool = False
  auto_pick_phase: str = ''
  # TCRT5000 reflective IR sensors (D4, D5, D6): True when ball detected
  sensor_1: bool = False
  sensor_2: bool = False
  sensor_3: bool = False
  # Gantry & winch positions (meters)
  pos_x: float = 0.0
  pos_y: float = 0.0
  pos_z: float = 0.0
  cable_ext: float = 0.0  # Physical unwound cable length (0 .. 0.192 m)
  # 1602 I2C LCD (0x27) two-line text buffer (16 chars each)
  lcd_line1: str = 'CRANE GAME READY'
  lcd_line2: str = 'PRESS START (D2)'
  buzzer_text: str = 'SILENT'
