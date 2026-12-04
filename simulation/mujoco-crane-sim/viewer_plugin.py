"""Viewer-side Dear ImGui Studio plugin for the Arduino Crane Game."""

import messages as user_messages
from mujoco.studio import messages
from mujoco.studio import plugin
from mujoco.studio.app import plugins as app_plugins

imgui = app_plugins.imgui


class ViewerPlugin(plugin.ViewerPlugin):
  """Arduino Crane Game Control Panel (2-Button Hardware Layout + Debug Helpers)."""

  window_open: bool = True
  seed: int = 42
  ball_count: int = 8
  motor_speed: float = 0.35
  grab_force: float = 3.5
  telemetry: user_messages.CraneTelemetry = user_messages.CraneTelemetry()
  _last_sent_ctrl: tuple[float, ...] = ()

  @messages.handler
  def on_telemetry(self, snapshot: user_messages.CraneTelemetry) -> None:
    self.telemetry = snapshot

  def _send_button(self, action: str) -> None:
    self.viewer.send_to_sim(user_messages.ButtonEvent(action=action))

  def _send_scene_config(self) -> None:
    self.viewer.send_to_sim(
        user_messages.SceneConfig(seed=self.seed, ball_count=self.ball_count)
    )

  def _build_lcd_gui(self) -> None:
    t = self.telemetry
    imgui.TextUnformatted('1602 I2C LCD (KKHMF / PCF8574T @ 0x27)')
    imgui.PushStyleColor(imgui.Col.ChildBg, imgui.Vec4(0.06, 0.24, 0.12, 1.0))
    imgui.PushStyleColor(imgui.Col.Text, imgui.Vec4(0.55, 1.0, 0.62, 1.0))
    try:
      if imgui.BeginChild('##lcd_screen', imgui.Vec2(260, 48), 1):
        imgui.TextUnformatted(f'  {t.lcd_line1}')
        imgui.TextUnformatted(f'  {t.lcd_line2}')
    finally:
      imgui.EndChild()
      imgui.PopStyleColor(2)

  @messages.handler
  def on_build_gui(self, event: messages.BuildGuiEvent) -> None:
    del event
    if not self.window_open:
      return
    expanded, self.window_open = imgui.Begin(
        'Arduino Crane Game###CraneGameControlWindow', self.window_open
    )
    try:
      if not expanded:
        return

      t = self.telemetry
      self._build_lcd_gui()
      imgui.TextUnformatted(
          f'State: {t.game_state} | Score: {t.score} pt ({t.balls_scored}/{t.total_balls})'
      )
      imgui.TextUnformatted(f'Buzzer (A2): {t.buzzer_text}')
      imgui.Separator()

      # --- Authentic 2-Button Hardware Controls (D2 START / D3 PICK-RELEASE) ---
      imgui.TextUnformatted('Arduino Console Buttons:')
      if imgui.Button('[D2] START / RESTART (60s)'):
        self._send_button('start')
      imgui.SameLine()
      if imgui.Button('HOME'):
        self._send_button('home')

      if t.auto_pick_phase != '':
        d3_label = f'[D3] PICKING ({t.auto_pick_phase})...###d3_main_btn'
        d3_col = imgui.Vec4(0.68, 0.52, 0.14, 1.0)
      elif t.solenoid_on:
        d3_label = '[D3] RELEASE BALL!###d3_main_btn'
        d3_col = imgui.Vec4(0.84, 0.28, 0.14, 1.0)
      else:
        d3_label = '[D3] PICK (Auto Drop-Grab-Lift)###d3_main_btn'
        d3_col = imgui.Vec4(0.18, 0.50, 0.82, 1.0)

      imgui.PushStyleColor(imgui.Col.Button, d3_col)
      if imgui.Button(d3_label, imgui.Vec2(260, 30)):
        self._send_button('d3_action')
      imgui.PopStyleColor(1)
      imgui.SetItemTooltip(
          '1st click: Unwinds cable, pulls solenoid (GRAB), and winds up.\n'
          '2nd click (over hole): Releases ball.'
      )

      if t.solenoid_overheat_warn:
        imgui.TextColored(
            imgui.Vec4(1.0, 0.30, 0.25, 1.0),
            f'WARNING: Solenoid ON {t.solenoid_on_duration:.1f}s (Check continuous duty!)',
        )
      else:
        imgui.TextUnformatted(
            f'Solenoid Pull Relay (D13): {"ON" if t.solenoid_on else "OFF"} '
            f'({t.solenoid_on_duration:.1f}s)'
        )

      imgui.Separator()

      # --- Analog Joystick (A0/A1) ---
      imgui.TextUnformatted('Analog Joystick (A0/A1 - Hold to Move X/Y):')
      joy_x = 0.0
      joy_y = 0.0
      z_dir = 0.0

      imgui.Dummy(imgui.Vec2(66, 0))
      imgui.SameLine()
      imgui.Button('BACK (+Y)##joy_up', imgui.Vec2(82, 28))
      if imgui.IsItemActive():
        joy_y = 1.0

      imgui.Button('LEFT (-X)##joy_l', imgui.Vec2(62, 28))
      if imgui.IsItemActive():
        joy_x = -1.0
      imgui.SameLine()
      imgui.Button('FRONT (-Y)##joy_dn', imgui.Vec2(82, 28))
      if imgui.IsItemActive():
        joy_y = -1.0
      imgui.SameLine()
      imgui.Button('RIGHT (+X)##joy_r', imgui.Vec2(68, 28))
      if imgui.IsItemActive():
        joy_x = 1.0

      # --- TCRT5000 Scoring Sensors (D4, D5, D6) ---
      imgui.Separator()
      imgui.TextUnformatted('TCRT5000 IR Sensors (Scoring Holes):')
      for label, active, col in (
          ('D4 Hole 1 [Blue 10pt]', t.sensor_1, imgui.Vec4(0.35, 0.68, 1.0, 1.0)),
          ('D5 Hole 2 [Green 20pt]', t.sensor_2, imgui.Vec4(0.35, 0.92, 0.52, 1.0)),
          ('D6 Hole 3 [Gold 30pt]', t.sensor_3, imgui.Vec4(0.98, 0.80, 0.28, 1.0)),
      ):
        draw_col = (
            imgui.Vec4(0.25, 0.95, 0.40, 1.0) if active else col
        )
        imgui.TextColored(
            draw_col, f'  {label}: {"DETECTED!" if active else "ready"}'
        )

      # --- Test & Debug Helpers ---
      imgui.Separator()
      imgui.TextUnformatted('Test & Debug Helpers:')
      imgui.Button('Manual Z UP##z_up', imgui.Vec2(124, 24))
      if imgui.IsItemActive():
        z_dir = 1.0
      imgui.SameLine()
      imgui.Button('Manual Z DOWN##z_dn', imgui.Vec2(128, 24))
      if imgui.IsItemActive():
        z_dir = -1.0

      if imgui.Button('Manual Claw Toggle'):
        self._send_button('toggle_grab')
      imgui.SameLine()
      if imgui.Button('Reset Balls'):
        self._send_button('reset_balls')

      sx_changed, new_x = imgui.SliderFloat('X Pos (m)', t.pos_x, -0.165, 0.165)
      sy_changed, new_y = imgui.SliderFloat('Y Pos (m)', t.pos_y, -0.165, 0.165)
      sz_changed, new_z = imgui.SliderFloat('Winch Z (m)', t.pos_z, -0.192, 0.0)
      if sx_changed or sy_changed or sz_changed:
        self.viewer.send_to_sim(
            user_messages.SetTargetEvent(
                x=new_x if sx_changed else t.pos_x,
                y=new_y if sy_changed else t.pos_y,
                z=new_z if sz_changed else t.pos_z,
            )
        )
      turns = t.cable_ext / (2.0 * 3.14159265 * 0.013)
      imgui.TextUnformatted(
          f'Winch Cable: +{t.cable_ext * 100.0:.1f} cm ({turns:.2f} turns)'
      )

      if imgui.Button('Hole 1 (10pt)'):
        self._send_button('goto_hole_1')
      imgui.SameLine()
      if imgui.Button('Hole 2 (20pt)'):
        self._send_button('goto_hole_2')
      imgui.SameLine()
      if imgui.Button('Hole 3 (30pt)'):
        self._send_button('goto_hole_3')

      # --- Hardware & Scene Parameters ---
      imgui.Separator()
      imgui.TextUnformatted('Hardware & Scene Parameters:')
      _, self.motor_speed = imgui.SliderFloat(
          'Motor Speed (m/s)', self.motor_speed, 0.10, 0.60
      )
      _, self.grab_force = imgui.SliderFloat(
          'Solenoid Grab Force', self.grab_force, 1.5, 6.0
      )

      scene_changed = False
      c_balls, new_balls = imgui.SliderInt('Ball Count', self.ball_count, 4, 10)
      if c_balls:
        self.ball_count = new_balls
        scene_changed = True
      c_seed, new_seed = imgui.InputInt('Layout Seed', self.seed)
      if c_seed:
        self.seed = max(0, new_seed)
        scene_changed = True
      if scene_changed:
        self._send_scene_config()

      if imgui.Button('Bake to scene.xml'):
        self.viewer.send_to_sim(user_messages.BakeEvent())

      ctrl_tuple = (
          joy_x,
          joy_y,
          z_dir,
          round(self.motor_speed, 3),
          round(self.grab_force, 3),
      )
      if ctrl_tuple != self._last_sent_ctrl:
        self._last_sent_ctrl = ctrl_tuple
        self.viewer.send_to_sim(
            user_messages.ControlSnapshot(
                joy_x=joy_x,
                joy_y=joy_y,
                z_dir=z_dir,
                motor_speed=self.motor_speed,
                grab_force=self.grab_force,
            )
        )
    finally:
      imgui.End()
