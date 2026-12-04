"""Simulation-side Studio plugin for the Arduino Crane Game.

Combines Blender-authored CAD meshes (2020 V-slot frame, belt-and-pulley
twin-rail gantry, boolean-perforated 3-hole deck with 10/20/30pt anodized rings,
sloped under-deck return chute + front tray, front console, stepped solenoid
with retracting pull-plunger, and dual-wire 3-prong claw) with a well-bucket
cable winch mechanism and smart D3 one-button pick/release state machine.
"""

import math
import os
import messages as user_messages
import mujoco
from mujoco.studio import messages
from mujoco.studio import plugin
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MESH_DIR = os.path.join(BASE_DIR, 'meshes')
SCENE_XML = os.path.join(BASE_DIR, 'scene.xml')

MESH_NAMES = (
    'alu_frame_vis',
    'frame_dark_vis',
    'deck_plate_vis',
    'hole_hardware_vis',
    'hole_ring_10_vis',
    'hole_ring_20_vis',
    'hole_ring_30_vis',
    'joystick_ball_vis',
    'arcade_buttons_vis',
    'lcd_screen_vis',
    'y_bridge_alu_vis',
    'y_bridge_dark_vis',
    'x_carriage_vis',
    'winch_drum_vis',
    'winch_coil_vis',
    'solenoid_housing_vis',
    'solenoid_trim_vis',
    'solenoid_plunger_vis',
    'claw_prong_vis',
    'claw_pad_vis',
)
MESH_FILES = [os.path.join(MESH_DIR, f'{name}.obj') for name in MESH_NAMES]

# 3 circular drop holes in triangular layout matching the CAD drawing
HOLES = (
    ('hole_1', -0.065, -0.075, 10, (0.20, 0.50, 0.90, 1.0)),
    ('hole_2', 0.095, -0.015, 20, (0.20, 0.75, 0.42, 1.0)),
    ('hole_3', -0.025, 0.085, 30, (0.95, 0.72, 0.14, 1.0)),
)
HOLE_RADIUS = 0.036

BALL_COLORS = (
    (0.92, 0.26, 0.22, 1.0),
    (0.20, 0.62, 0.94, 1.0),
    (0.98, 0.76, 0.12, 1.0),
    (0.24, 0.74, 0.42, 1.0),
    (0.70, 0.34, 0.86, 1.0),
    (0.96, 0.50, 0.18, 1.0),
    (0.18, 0.78, 0.76, 1.0),
    (0.92, 0.38, 0.62, 1.0),
    (0.55, 0.78, 0.24, 1.0),
    (0.95, 0.95, 0.95, 1.0),
)

GAME_DURATION = 60.0
DECK_Z = 0.160
EXT_MAX = 0.192
DRUM_RADIUS = 0.013
X_LIMIT = (-0.165, 0.165)
Y_LIMIT = (-0.165, 0.165)
Z_LIMIT = (-EXT_MAX, 0.0)


class SimPlugin(plugin.SimPlugin):
  """Builds the Blender-meshed Arduino crane game MjSpec and winch controller."""

  # Scene parameters (rebuild MjSpec on change)
  seed: int = 42
  ball_count: int = 8

  # Live control parameters (from ViewerPlugin)
  joy_x: float = 0.0
  joy_y: float = 0.0
  z_dir: float = 0.0
  motor_speed: float = 0.35
  grab_force: float = 3.5

  # Arduino state machine
  game_state: str = 'IDLE'  # IDLE, PLAYING, GAME_OVER
  time_left: float = GAME_DURATION
  score: int = 0
  solenoid_on: bool = False
  solenoid_on_duration: float = 0.0
  auto_pick_phase: str = ''  # '', 'DOWN', 'GRAB_WAIT', 'UP'
  auto_pick_timer: float = 0.0
  buzzer_text: str = 'SILENT'
  buzzer_timer: float = 0.0

  # Gantry target positions (meters; target_z in [-EXT_MAX, 0.0])
  target_x: float = 0.02
  target_y: float = 0.02
  target_z: float = 0.0

  # Internal caches & throttling state (class-level defaults for hot-reload)
  spec: mujoco.MjSpec | None = None
  reset_requested: bool = False
  reset_data_requested: bool = False
  _step_counter: int = 0
  _last_telem_key: tuple[object, ...] = ()
  scored_ball_ids: tuple[int, ...] = ()
  ball_body_ids: tuple[int, ...] = ()
  act_x: int = -1
  act_y: int = -1
  act_z: int = -1
  act_drum: int = -1
  act_plunger: int = -1
  qpos_ext_adr: int = -1
  act_claws: tuple[int, ...] = ()

  def _add_perforated_deck_colliders(self, base) -> None:
    """Adds invisible (group=3) deck collision tiles leaving 3 drop holes open."""
    deck_half = 0.210
    grid_n = 14
    cell = (2.0 * deck_half) / grid_n
    thickness = 0.010
    z_center = DECK_Z - thickness / 2.0

    tile_idx = 0
    for gy in range(grid_n):
      cy = -deck_half + (gy + 0.5) * cell
      run_start = None
      for gx in range(grid_n + 1):
        solid = False
        if gx < grid_n:
          cx = -deck_half + (gx + 0.5) * cell
          in_hole = any(
              (cx - hx) ** 2 + (cy - hy) ** 2 < HOLE_RADIUS ** 2
              for _, hx, hy, _, _ in HOLES
          )
          solid = not in_hole
        if solid and run_start is None:
          run_start = gx
        elif not solid and run_start is not None:
          run_len = gx - run_start
          rx = -deck_half + (run_start + run_len / 2.0) * cell
          base.add_geom(
              name=f'deck_tile_{tile_idx}',
              type=mujoco.mjtGeom.mjGEOM_BOX,
              group=3,
              pos=[rx, cy, z_center],
              size=[run_len * cell / 2.0, cell / 2.0, thickness / 2.0],
              rgba=[0.20, 0.75, 0.35, 0.45],
              friction=[0.55, 0.008, 0.008],
          )
          tile_idx += 1
          run_start = None

  def build_spec(self) -> mujoco.MjSpec:
    rng = np.random.default_rng(self.seed)
    spec = mujoco.MjSpec()
    spec.compiler.degree = False
    spec.modelname = 'arduino_crane_game'
    spec.option.timestep = 0.005
    spec.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST

    spec.visual.headlight.diffuse = [0.68, 0.68, 0.68]
    spec.visual.headlight.ambient = [0.38, 0.38, 0.38]
    spec.visual.headlight.specular = [0.18, 0.18, 0.18]
    spec.visual.rgba.haze = [0.14, 0.20, 0.28, 1.0]
    spec.visual.global_.azimuth = 132
    spec.visual.global_.elevation = -26

    spec.add_texture(
        type=mujoco.mjtTexture.mjTEXTURE_SKYBOX,
        builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
        rgb1=[0.24, 0.36, 0.50],
        rgb2=[0.07, 0.10, 0.14],
        width=64,
        height=384,
    )
    spec.add_texture(
        name='floor_tex',
        type=mujoco.mjtTexture.mjTEXTURE_2D,
        builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER,
        mark=mujoco.mjtMark.mjMARK_EDGE,
        rgb1=[0.22, 0.26, 0.32],
        rgb2=[0.16, 0.20, 0.25],
        markrgb=[0.42, 0.48, 0.55],
        width=128,
        height=128,
    )
    floor_mat = spec.add_material(
        name='floor_mat', texrepeat=[6, 6], texuniform=True, reflectance=0.15
    )
    floor_mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = 'floor_tex'

    # PBR materials for Blender meshes
    for mat_name, rgba, metallic, roughness in (
        ('alu_mat', [0.78, 0.81, 0.85, 1.0], 0.75, 0.32),
        ('steel_mat', [0.86, 0.88, 0.92, 1.0], 0.88, 0.22),
        ('dark_mat', [0.18, 0.20, 0.24, 1.0], 0.25, 0.55),
        ('white_deck_mat', [0.94, 0.95, 0.97, 1.0], 0.05, 0.35),
        ('cable_coil_mat', [0.68, 0.72, 0.78, 1.0], 0.60, 0.40),
        ('crimson_mat', [0.88, 0.16, 0.14, 1.0], 0.08, 0.28),
        ('lcd_mat', [0.18, 0.78, 0.28, 1.0], 0.00, 0.25),
        ('solenoid_mat', [0.90, 0.92, 0.94, 1.0], 0.45, 0.30),
        ('pad_mat', [0.92, 0.34, 0.22, 1.0], 0.05, 0.65),
        ('ring_10_mat', [0.18, 0.48, 0.90, 1.0], 0.70, 0.25),
        ('ring_20_mat', [0.18, 0.72, 0.40, 1.0], 0.70, 0.25),
        ('ring_30_mat', [0.95, 0.72, 0.14, 1.0], 0.70, 0.25),
    ):
      mat = spec.add_material(name=mat_name, rgba=rgba)
      mat.metallic = metallic
      mat.roughness = roughness

    # Register Blender OBJ visual meshes
    for mname, mfile in zip(MESH_NAMES, MESH_FILES):
      mesh = spec.add_mesh(name=mname, file=mfile)
      mesh.inertia = mujoco.mjtMeshInertia.mjMESH_INERTIA_SHELL

    spec.default.geom.friction = [0.65, 0.008, 0.008]
    spec.default.geom.condim = 3
    spec.default.geom.solref = [0.015, 1.0]
    spec.default.geom.solimp = [0.92, 0.96, 0.001, 0.5, 2.0]

    world = spec.worldbody
    world.add_light(
        pos=[0.45, -0.55, 1.6],
        dir=[-0.20, 0.25, -1.0],
        type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,
    )
    world.add_light(
        pos=[-0.4, 0.35, 1.2],
        dir=[0.2, -0.15, -1.0],
        type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,
        diffuse=[0.35, 0.35, 0.4],
    )
    world.add_geom(
        name='ground',
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=[0, 0, 0.05],
        material='floor_mat',
    )

    # --- Stationary Cabinet Frame (Blender Visuals + Lightweight Colliders) ---
    base = world.add_body(name='cabinet_base', pos=[0, 0, 0])
    for gname, mname, matname in (
        ('alu_frame_vis', 'alu_frame_vis', 'alu_mat'),
        ('frame_dark_vis', 'frame_dark_vis', 'dark_mat'),
        ('deck_plate_vis', 'deck_plate_vis', 'white_deck_mat'),
        ('hole_hardware_vis', 'hole_hardware_vis', 'steel_mat'),
        ('hole_ring_10_vis', 'hole_ring_10_vis', 'ring_10_mat'),
        ('hole_ring_20_vis', 'hole_ring_20_vis', 'ring_20_mat'),
        ('hole_ring_30_vis', 'hole_ring_30_vis', 'ring_30_mat'),
        ('joystick_ball_vis', 'joystick_ball_vis', 'white_deck_mat'),
        ('arcade_buttons_vis', 'arcade_buttons_vis', 'crimson_mat'),
        ('lcd_screen_vis', 'lcd_screen_vis', 'lcd_mat'),
    ):
      base.add_geom(
          name=gname,
          type=mujoco.mjtGeom.mjGEOM_MESH,
          meshname=mname,
          material=matname,
          group=2,
          contype=0,
          conaffinity=0,
          mass=0,
      )

    # Sloped under-deck ball-return chute & front collection tray colliders (group=3)
    chute_tilt = math.atan2(0.088 - 0.024, 0.480)
    chute_rgba = [0.20, 0.75, 0.35, 0.45]
    base.add_geom(
        name='chute_floor_col',
        type=mujoco.mjtGeom.mjGEOM_BOX,
        group=3,
        pos=[0.0, -0.035, 0.056],
        size=[0.208, 0.244, 0.004],
        euler=[chute_tilt, 0.0, 0.0],
        rgba=chute_rgba,
        friction=[0.20, 0.003, 0.002],
    )
    base.add_geom(
        name='chute_front_col',
        type=mujoco.mjtGeom.mjGEOM_BOX,
        group=3,
        pos=[0.0, -0.278, 0.044],
        size=[0.212, 0.006, 0.028],
        rgba=chute_rgba,
    )
    for sx, cname in ((-0.210, 'chute_left_col'), (0.210, 'chute_right_col')):
      base.add_geom(
          name=cname,
          type=mujoco.mjtGeom.mjGEOM_BOX,
          group=3,
          pos=[sx, -0.035, 0.075],
          size=[0.006, 0.245, 0.035],
          rgba=chute_rgba,
      )
    base.add_geom(
        name='chute_rear_col',
        type=mujoco.mjtGeom.mjGEOM_BOX,
        group=3,
        pos=[0.0, 0.212, 0.105],
        size=[0.212, 0.006, 0.025],
        rgba=chute_rgba,
    )

    # Subtle translucent acrylic perimeter curbs keeping balls on the playfield
    curb_rgba = [0.78, 0.84, 0.90, 0.22]
    for sy, cname in ((-0.214, 'curb_front'), (0.214, 'curb_back')):
      base.add_geom(
          name=cname,
          type=mujoco.mjtGeom.mjGEOM_BOX,
          pos=[0, sy, DECK_Z + 0.025],
          size=[0.215, 0.004, 0.025],
          rgba=curb_rgba,
      )
    for sx, cname in ((-0.214, 'curb_left'), (0.214, 'curb_right')):
      base.add_geom(
          name=cname,
          type=mujoco.mjtGeom.mjGEOM_BOX,
          pos=[sx, 0, DECK_Z + 0.025],
          size=[0.004, 0.215, 0.025],
          rgba=curb_rgba,
      )

    self._add_perforated_deck_colliders(base)

    # --- Moving Y-Axis Twin-Rail Bridge ---
    y_bridge = world.add_body(name='y_bridge', pos=[0.0, 0.0, 0.542])
    y_bridge.mass = 0.40
    y_bridge.inertia = [0.005, 0.005, 0.008]
    y_bridge.add_joint(
        name='y_slide',
        type=mujoco.mjtJoint.mjJNT_SLIDE,
        axis=[0, 1, 0],
        range=list(Y_LIMIT),
        damping=2.0,
    )
    y_bridge.add_geom(
        name='y_bridge_alu_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='y_bridge_alu_vis',
        material='alu_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )
    y_bridge.add_geom(
        name='y_bridge_dark_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='y_bridge_dark_vis',
        material='dark_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )

    # --- Moving X-Axis Winch Carriage ---
    x_carriage = y_bridge.add_body(name='x_carriage', pos=[0.0, 0.0, 0.0])
    x_carriage.mass = 0.22
    x_carriage.inertia = [0.0005, 0.0005, 0.0005]
    x_carriage.add_joint(
        name='x_slide',
        type=mujoco.mjtJoint.mjJNT_SLIDE,
        axis=[1, 0, 0],
        range=list(X_LIMIT),
        damping=2.0,
    )
    x_carriage.add_geom(
        name='x_carriage_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='x_carriage_vis',
        material='alu_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )
    x_carriage.add_site(
        name='spool_exit_site',
        pos=[0.0, 0.0, 0.004],
        size=[0.002],
        group=4,
        rgba=[0.2, 0.8, 0.9, 0.35],
    )

    # --- Spinning Flanged Well-Winch Drum ---
    winch_drum = x_carriage.add_body(name='winch_drum', pos=[0.0, 0.0, 0.018])
    winch_drum.mass = 0.06
    winch_drum.inertia = [1.5e-5, 1.5e-5, 1.5e-5]
    winch_drum.add_joint(
        name='winch_spin',
        type=mujoco.mjtJoint.mjJNT_HINGE,
        axis=[1, 0, 0],
        limited=False,
        damping=0.05,
        armature=0.001,
    )
    winch_drum.add_geom(
        name='winch_drum_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='winch_drum_vis',
        material='steel_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )
    winch_drum.add_geom(
        name='winch_coil_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='winch_coil_vis',
        material='cable_coil_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )

    # --- Gentle 2-DOF Pendulum Gimbal + Well-Bucket Cable-Suspended Claw Head ---
    cable_gimbal = x_carriage.add_body(
        name='cable_gimbal', pos=[0.0, 0.0, 0.004]
    )
    cable_gimbal.mass = 0.02
    cable_gimbal.inertia = [1e-5, 1e-5, 1e-5]
    cable_gimbal.add_joint(
        name='swing_x',
        type=mujoco.mjtJoint.mjJNT_HINGE,
        axis=[0, 1, 0],
        range=[-0.16, 0.16],
        damping=0.18,
        stiffness=0.12,
        armature=0.001,
    )
    cable_gimbal.add_joint(
        name='swing_y',
        type=mujoco.mjtJoint.mjJNT_HINGE,
        axis=[-1, 0, 0],
        range=[-0.16, 0.16],
        damping=0.18,
        stiffness=0.12,
        armature=0.001,
    )

    claw_head = cable_gimbal.add_body(
        name='claw_head', pos=[0.0, 0.0, -0.088]
    )
    claw_head.add_joint(
        name='cable_ext',
        type=mujoco.mjtJoint.mjJNT_SLIDE,
        axis=[0, 0, -1],
        range=[0.0, EXT_MAX + 0.004],
        damping=1.2,
    )
    claw_head.add_geom(
        name='solenoid_housing_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='solenoid_housing_vis',
        material='solenoid_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )
    claw_head.add_geom(
        name='solenoid_trim_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='solenoid_trim_vis',
        material='dark_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )
    claw_head.add_geom(
        name='solenoid_col',
        type=mujoco.mjtGeom.mjGEOM_CYLINDER,
        group=3,
        pos=[0.0, 0.0, -0.026],
        size=[0.023, 0.024, 0],
        rgba=[0.20, 0.75, 0.35, 0.45],
        mass=0.26,
    )
    claw_head.add_site(
        name='claw_hook_site',
        pos=[0.0, 0.0, 0.006],
        size=[0.002],
        group=4,
        rgba=[0.2, 0.8, 0.9, 0.35],
    )

    # Retracting pull-type solenoid plunger linked visually to claw inner levers
    solenoid_plunger = claw_head.add_body(
        name='solenoid_plunger', pos=[0.0, 0.0, -0.052]
    )
    solenoid_plunger.mass = 0.02
    solenoid_plunger.inertia = [1e-5, 1e-5, 1e-5]
    solenoid_plunger.add_joint(
        name='plunger_slide',
        type=mujoco.mjtJoint.mjJNT_SLIDE,
        axis=[0, 0, 1],
        range=[0.0, 0.014],
        damping=0.5,
    )
    solenoid_plunger.add_geom(
        name='solenoid_plunger_vis',
        type=mujoco.mjtGeom.mjGEOM_MESH,
        meshname='solenoid_plunger_vis',
        material='steel_mat',
        group=2,
        contype=0,
        conaffinity=0,
        mass=0,
    )

    # Taut variable-length winch cable tendon from spool to claw eyebolt
    cable = spec.add_tendon(
        name='winch_cable',
        width=0.0018,
        rgba=[0.78, 0.82, 0.86, 1.0],
    )
    cable.wrap_site('spool_exit_site')
    cable.wrap_site('claw_hook_site')

    # --- 3-Prong Curved Wire Claw (Blender Visuals + Capsule Colliders) ---
    claw_friction = [2.4, 0.06, 0.06]
    for idx in range(3):
      az = math.radians(idx * 120.0)
      mount = claw_head.add_body(
          name=f'claw_mount_{idx}',
          pos=[0.0, 0.0, -0.050],
          euler=[0.0, 0.0, az],
      )
      finger = mount.add_body(name=f'claw_{idx}', pos=[0.021, 0.0, 0.0])
      finger.add_joint(
          name=f'claw_{idx}_hinge',
          type=mujoco.mjtJoint.mjJNT_HINGE,
          axis=[0, 1, 0],
          range=[-0.48, 0.52],
          damping=0.08,
          armature=0.002,
      )
      finger.add_geom(
          name=f'claw_{idx}_prong_vis',
          type=mujoco.mjtGeom.mjGEOM_MESH,
          meshname='claw_prong_vis',
          material='steel_mat',
          group=2,
          contype=0,
          conaffinity=0,
          mass=0,
      )
      finger.add_geom(
          name=f'claw_{idx}_pad_vis',
          type=mujoco.mjtGeom.mjGEOM_MESH,
          meshname='claw_pad_vis',
          material='pad_mat',
          group=2,
          contype=0,
          conaffinity=0,
          mass=0,
      )
      finger.add_geom(
          name=f'claw_{idx}_upper_col',
          type=mujoco.mjtGeom.mjGEOM_CAPSULE,
          group=3,
          fromto=[0.0, 0.0, 0.0, 0.017, 0.0, -0.028],
          size=[0.0035, 0, 0],
          rgba=[0.95, 0.55, 0.15, 0.50],
          mass=0.020,
          friction=claw_friction,
      )
      finger.add_geom(
          name=f'claw_{idx}_lower_col',
          type=mujoco.mjtGeom.mjGEOM_CAPSULE,
          group=3,
          fromto=[0.017, 0.0, -0.028, 0.002, 0.0, -0.055],
          size=[0.0045, 0, 0],
          rgba=[0.95, 0.55, 0.15, 0.50],
          mass=0.020,
          friction=claw_friction,
      )

    # --- Actuators (X/Y Gantry + Tension-Only Cable Winch + Drum + Plunger + Claw) ---
    for aname, jname, crange in (
        ('motor_x', 'x_slide', X_LIMIT),
        ('motor_y', 'y_slide', Y_LIMIT),
    ):
      act = spec.add_actuator(name=aname, target=jname)
      act.trntype = mujoco.mjtTrn.mjTRN_JOINT
      act.gaintype = mujoco.mjtGain.mjGAIN_FIXED
      act.biastype = mujoco.mjtBias.mjBIAS_AFFINE
      act.gainprm[0] = 420.0
      act.biasprm[1] = -420.0
      act.biasprm[2] = -16.0
      act.ctrlrange = list(crange)

    act_z = spec.add_actuator(name='motor_z', target='cable_ext')
    act_z.trntype = mujoco.mjtTrn.mjTRN_JOINT
    act_z.gaintype = mujoco.mjtGain.mjGAIN_FIXED
    act_z.biastype = mujoco.mjtBias.mjBIAS_AFFINE
    act_z.gainprm[0] = 380.0
    act_z.biasprm[1] = -380.0
    act_z.biasprm[2] = -14.0
    act_z.ctrlrange = [0.0, EXT_MAX]
    act_z.forcelimited = mujoco.mjtLimited.mjLIMITED_TRUE
    act_z.forcerange = [-45.0, 0.0]

    act_drum = spec.add_actuator(name='winch_drum_act', target='winch_spin')
    act_drum.trntype = mujoco.mjtTrn.mjTRN_JOINT
    act_drum.gaintype = mujoco.mjtGain.mjGAIN_FIXED
    act_drum.biastype = mujoco.mjtBias.mjBIAS_AFFINE
    act_drum.gainprm[0] = 6.0
    act_drum.biasprm[1] = -6.0
    act_drum.biasprm[2] = -0.4

    act_plunger = spec.add_actuator(name='plunger_act', target='plunger_slide')
    act_plunger.trntype = mujoco.mjtTrn.mjTRN_JOINT
    act_plunger.gaintype = mujoco.mjtGain.mjGAIN_FIXED
    act_plunger.biastype = mujoco.mjtBias.mjBIAS_AFFINE
    act_plunger.gainprm[0] = 40.0
    act_plunger.biasprm[1] = -40.0
    act_plunger.biasprm[2] = -2.0
    act_plunger.ctrlrange = [0.0, 0.012]

    for idx in range(3):
      act_c = spec.add_actuator(
          name=f'solenoid_claw_{idx}', target=f'claw_{idx}_hinge'
      )
      act_c.trntype = mujoco.mjtTrn.mjTRN_JOINT
      act_c.gaintype = mujoco.mjtGain.mjGAIN_FIXED
      act_c.biastype = mujoco.mjtBias.mjBIAS_AFFINE
      act_c.gainprm[0] = 10.0
      act_c.biasprm[1] = -10.0
      act_c.biasprm[2] = -0.30
      act_c.ctrlrange = [-0.48, 0.52]

    # --- Spawn 42mm Capsule/Ping-Pong Prize Balls Safely Away From the 3 Holes ---
    count = int(np.clip(self.ball_count, 1, 10))
    placed = []
    attempts = 0
    while len(placed) < count and attempts < 500:
      attempts += 1
      bx = float(rng.uniform(-0.165, 0.165))
      by = float(rng.uniform(-0.155, 0.165))
      near_hole = any(
          (bx - hx) ** 2 + (by - hy) ** 2 < (HOLE_RADIUS + 0.042) ** 2
          for _, hx, hy, _, _ in HOLES
      )
      if near_hole:
        continue
      near_ball = any(
          (bx - px) ** 2 + (by - py) ** 2 < 0.056 ** 2 for px, py in placed
      )
      if near_ball:
        continue
      placed.append((bx, by))

    for i, (bx, by) in enumerate(placed):
      bz = DECK_Z + 0.022
      body = world.add_body(name=f'ball_{i + 1}', pos=[bx, by, bz])
      body.add_freejoint(name=f'ball_{i + 1}_free')
      body.add_geom(
          name=f'ball_{i + 1}_geom',
          type=mujoco.mjtGeom.mjGEOM_SPHERE,
          size=[0.021, 0, 0],
          rgba=list(BALL_COLORS[i % len(BALL_COLORS)]),
          mass=0.018,
          condim=4,
          friction=[0.8, 0.005, 0.003],
      )

    return spec

  def _cache_ids(self, model: mujoco.MjModel) -> None:
    self.act_x = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, 'motor_x')
    self.act_y = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, 'motor_y')
    self.act_z = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, 'motor_z')
    self.act_drum = mujoco.mj_name2id(
        model, mujoco.mjtObj.mjOBJ_ACTUATOR, 'winch_drum_act'
    )
    self.act_plunger = mujoco.mj_name2id(
        model, mujoco.mjtObj.mjOBJ_ACTUATOR, 'plunger_act'
    )
    j_ext = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, 'cable_ext')
    self.qpos_ext_adr = int(model.jnt_qposadr[j_ext]) if j_ext >= 0 else -1
    self.act_claws = tuple(
        mujoco.mj_name2id(
            model, mujoco.mjtObj.mjOBJ_ACTUATOR, f'solenoid_claw_{i}'
        )
        for i in range(3)
    )

    ball_ids = []
    for i in range(1, 20):
      bid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, f'ball_{i}')
      if bid >= 0:
        ball_ids.append(bid)
    self.ball_body_ids = tuple(ball_ids)

  def _reset_game_state(self, start_playing: bool = False) -> None:
    self.game_state = 'PLAYING' if start_playing else 'IDLE'
    self.time_left = GAME_DURATION
    self.score = 0
    self.scored_ball_ids = ()
    self.solenoid_on = False
    self.solenoid_on_duration = 0.0
    self.auto_pick_phase = ''
    self.auto_pick_timer = 0.0
    self.target_x = 0.02
    self.target_y = 0.02
    self.target_z = 0.0
    self.buzzer_text = 'BEEP: START!' if start_playing else 'SILENT'
    self.buzzer_timer = 0.6 if start_playing else 0.0
    self._last_telem_key = ()

  @messages.handler
  def on_load_model(self, event: messages.LoadModelEvent) -> bool:
    if event.path:
      return False
    self.spec = self.build_spec()
    self.handle.set_model(self.spec, watch=MESH_FILES)
    return True

  @messages.handler
  def on_post_model(self, event: messages.PostModelEvent) -> None:
    self._cache_ids(event.model)
    self._last_telem_key = ()
    if self.reset_requested:
      self.reset_requested = False
      mujoco.mj_resetData(event.model, event.data)
      mujoco.mj_forward(event.model, event.data)
      self._reset_game_state(start_playing=False)

  @messages.handler
  def on_hot_reload(self, event: messages.HotReloadEvent) -> None:
    if self in event.plugins:
      self.handle.reload()

  @messages.handler
  def on_scene_config(self, snapshot: user_messages.SceneConfig) -> None:
    if snapshot.seed != self.seed or snapshot.ball_count != self.ball_count:
      self.seed = snapshot.seed
      self.ball_count = snapshot.ball_count
      self.reset_requested = True
      self.handle.reload()

  @messages.handler
  def on_control(self, snapshot: user_messages.ControlSnapshot) -> None:
    self.joy_x = float(np.clip(snapshot.joy_x, -1.0, 1.0))
    self.joy_y = float(np.clip(snapshot.joy_y, -1.0, 1.0))
    self.z_dir = float(np.clip(snapshot.z_dir, -1.0, 1.0))
    self.motor_speed = float(np.clip(snapshot.motor_speed, 0.05, 0.65))
    self.grab_force = float(np.clip(snapshot.grab_force, 1.0, 8.0))

  @messages.handler
  def on_set_target(self, event: user_messages.SetTargetEvent) -> None:
    self.auto_pick_phase = ''
    self.target_x = float(np.clip(event.x, *X_LIMIT))
    self.target_y = float(np.clip(event.y, *Y_LIMIT))
    self.target_z = float(np.clip(event.z, *Z_LIMIT))

  @messages.handler
  def on_button(self, event: user_messages.ButtonEvent) -> None:
    act = event.action
    if act == 'start':
      self._reset_game_state(start_playing=True)
      self.reset_data_requested = True
    elif act == 'd3_action':
      if self.auto_pick_phase != '':
        return
      if not self.solenoid_on:
        if self.game_state == 'IDLE':
          self.game_state = 'PLAYING'
        self.auto_pick_phase = 'DOWN'
        self.auto_pick_timer = 0.0
        self.buzzer_text = 'D3: LOWERING...'
        self.buzzer_timer = 0.5
      else:
        self.solenoid_on = False
        self.buzzer_text = 'D3: RELEASE!'
        self.buzzer_timer = 0.5
    elif act == 'toggle_grab':
      self.auto_pick_phase = ''
      self.solenoid_on = not self.solenoid_on
      self.buzzer_text = 'CLICK: GRAB ON' if self.solenoid_on else 'CLICK: RELEASE'
      self.buzzer_timer = 0.35
    elif act == 'auto_pick':
      if self.game_state == 'IDLE':
        self.game_state = 'PLAYING'
      self.solenoid_on = False
      self.auto_pick_phase = 'DOWN'
      self.auto_pick_timer = 0.0
      self.buzzer_text = 'AUTO PICK...'
      self.buzzer_timer = 0.5
    elif act == 'home':
      self.auto_pick_phase = ''
      self.target_x = 0.02
      self.target_y = 0.02
      self.target_z = 0.0
    elif act == 'reset_balls':
      self._reset_game_state(start_playing=(self.game_state == 'PLAYING'))
      self.reset_data_requested = True
    elif act in ('goto_hole_1', 'goto_hole_2', 'goto_hole_3'):
      idx = int(act[-1]) - 1
      self.auto_pick_phase = ''
      self.target_x = HOLES[idx][1]
      self.target_y = HOLES[idx][2]

  @messages.handler
  def on_bake(self, event: user_messages.BakeEvent) -> None:
    del event
    if self.spec is None:
      return
    with open(SCENE_XML, 'w', encoding='utf-8') as f:
      f.write(self.spec.to_xml())
    self.handle.dispatch(messages.LoadModelEvent(path=SCENE_XML))

  @messages.handler
  def on_pre_step(self, event: messages.PreStepEvent) -> None:
    model = event.model
    data = event.data

    if self.reset_data_requested:
      self.reset_data_requested = False
      mujoco.mj_resetData(model, data)
      mujoco.mj_forward(model, data)

    dt = float(model.opt.timestep)

    if self.game_state == 'PLAYING':
      self.time_left = max(0.0, self.time_left - dt)
      if self.time_left <= 0.0:
        self.game_state = 'GAME_OVER'
        self.solenoid_on = False
        self.auto_pick_phase = ''
        self.buzzer_text = 'BEEP: TIME UP!'
        self.buzzer_timer = 1.5

    if self.auto_pick_phase == 'DOWN':
      z_spd = max(self.motor_speed, 0.35)
      self.target_z = max(Z_LIMIT[0], self.target_z - z_spd * dt)
      if self.target_z <= Z_LIMIT[0] + 0.002:
        self.solenoid_on = True
        self.auto_pick_phase = 'GRAB_WAIT'
        self.auto_pick_timer = 0.25
        self.buzzer_text = 'D3: GRAB!'
        self.buzzer_timer = 0.4
    elif self.auto_pick_phase == 'GRAB_WAIT':
      self.auto_pick_timer -= dt
      if self.auto_pick_timer <= 0.0:
        self.auto_pick_phase = 'UP'
    elif self.auto_pick_phase == 'UP':
      z_spd = max(self.motor_speed, 0.35)
      self.target_z = min(Z_LIMIT[1], self.target_z + z_spd * dt)
      if self.target_z >= Z_LIMIT[1] - 0.002:
        self.auto_pick_phase = ''
    else:
      if self.game_state != 'GAME_OVER':
        self.target_x = float(
            np.clip(self.target_x + self.joy_x * self.motor_speed * dt, *X_LIMIT)
        )
        self.target_y = float(
            np.clip(self.target_y + self.joy_y * self.motor_speed * dt, *Y_LIMIT)
        )
        self.target_z = float(
            np.clip(self.target_z + self.z_dir * self.motor_speed * dt, *Z_LIMIT)
        )

    if self.solenoid_on:
      self.solenoid_on_duration += dt
    else:
      self.solenoid_on_duration = max(0.0, self.solenoid_on_duration - dt * 2.0)

    if self.buzzer_timer > 0.0:
      self.buzzer_timer = max(0.0, self.buzzer_timer - dt)
      if self.buzzer_timer == 0.0:
        self.buzzer_text = 'SILENT'

    if self.act_x >= 0:
      data.ctrl[self.act_x] = self.target_x
    if self.act_y >= 0:
      data.ctrl[self.act_y] = self.target_y

    target_ext = float(np.clip(-self.target_z, 0.0, EXT_MAX))
    if self.act_z >= 0:
      data.ctrl[self.act_z] = target_ext
    if self.act_drum >= 0:
      actual_ext = (
          float(data.qpos[self.qpos_ext_adr])
          if self.qpos_ext_adr >= 0
          else target_ext
      )
      data.ctrl[self.act_drum] = actual_ext / DRUM_RADIUS

    if self.act_plunger >= 0:
      data.ctrl[self.act_plunger] = 0.012 if self.solenoid_on else 0.0

    claw_target = (
        min(0.52, 0.20 + 0.06 * self.grab_force) if self.solenoid_on else -0.38
    )
    for aid in self.act_claws:
      if aid >= 0:
        data.ctrl[aid] = claw_target

  @messages.handler
  def on_post_step(self, event: messages.PostStepEvent) -> None:
    data = event.data

    # TCRT5000 throat sensors detect balls strictly in the upper hole throat
    # (0.110 < z < 0.152) so balls rolling along the lower chute do not false-trigger.
    sensor_flags = [False, False, False]
    scored_set = set(self.scored_ball_ids)

    for bid in self.ball_body_ids:
      bpos = data.xpos[bid]
      if DECK_Z - 0.050 < bpos[2] < DECK_Z - 0.008:
        for idx, (_hname, hx, hy, pts, _rgba) in enumerate(HOLES):
          dist = math.hypot(bpos[0] - hx, bpos[1] - hy)
          if dist < HOLE_RADIUS + 0.018:
            sensor_flags[idx] = True
            if bid not in scored_set:
              scored_set.add(bid)
              self.score += pts
              self.buzzer_text = f'SCORE! +{pts}pt (S{idx + 1})'
              self.buzzer_timer = 1.2
              if self.game_state == 'IDLE':
                self.game_state = 'PLAYING'

    self.scored_ball_ids = tuple(sorted(scored_set))

    self._step_counter += 1
    telem_key = (
        self.game_state,
        self.score,
        self.solenoid_on,
        self.auto_pick_phase,
        sensor_flags[0],
        sensor_flags[1],
        sensor_flags[2],
        self.buzzer_text,
    )
    if telem_key == self._last_telem_key and self._step_counter % 6 != 0:
      return
    self._last_telem_key = telem_key

    cable_ext = (
        float(data.qpos[self.qpos_ext_adr])
        if self.qpos_ext_adr >= 0
        else -self.target_z
    )

    if self.game_state == 'IDLE':
      l1 = 'CRANE GAME READY'
      l2 = f'SCORE:{self.score:03d} START'
    elif self.game_state == 'GAME_OVER':
      l1 = '   GAME OVER!   '
      l2 = f'FINAL SCORE: {self.score:03d}'
    else:
      sol_str = 'GRAB' if self.solenoid_on else 'OPEN'
      l1 = f'TIME:{int(self.time_left):02d}s SC:{self.score:03d}'
      l2 = f'SOL:{sol_str} S:{int(sensor_flags[0])}{int(sensor_flags[1])}{int(sensor_flags[2])}'

    self.handle.send_to_viewer(
        user_messages.CraneTelemetry(
            game_state=self.game_state,
            time_left=self.time_left,
            score=self.score,
            balls_scored=len(self.scored_ball_ids),
            total_balls=len(self.ball_body_ids),
            solenoid_on=self.solenoid_on,
            solenoid_on_duration=self.solenoid_on_duration,
            solenoid_overheat_warn=self.solenoid_on_duration > 15.0,
            auto_pick_phase=self.auto_pick_phase,
            sensor_1=sensor_flags[0],
            sensor_2=sensor_flags[1],
            sensor_3=sensor_flags[2],
            pos_x=self.target_x,
            pos_y=self.target_y,
            pos_z=self.target_z,
            cable_ext=cable_ext,
            lcd_line1=l1[:16].ljust(16),
            lcd_line2=l2[:16].ljust(16),
            buzzer_text=self.buzzer_text,
        )
    )
