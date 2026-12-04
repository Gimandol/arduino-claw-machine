"""Build CAD-matched 3D visual meshes for the Arduino Crane Game in headless Blender.

Run with:
  PYTHONDONTWRITEBYTECODE=1 <blender_bpy_python> build_crane_meshes.py
"""

import math
import os
import sys

sys.dont_write_bytecode = True

BMU_DIR = r"C:\Users\HomePc\.gemini\config\plugins\robotics\skills\blender-creation\scripts"
if BMU_DIR not in sys.path:
  sys.path.insert(0, BMU_DIR)

import bpy
import bmesh
import mathutils
import blender_mesh_utils as bmu

OUT_MESH_DIR = (
    r"c:\Users\HomePc\OneDrive - 同志社大学\3回生\機械設計制作\crane_game_sim\meshes"
)
SCRATCH_BLEND = (
    r"C:\Users\HomePc\.gemini\antigravity\brain\f1321808-fab8-4da5-ae9d-1f3a65f76613"
    r"\scratch\crane_game.blend"
)

DECK_Z = 0.160
TRAY_Z = 0.024
HOLES = (
    (-0.065, -0.075),
    (0.095, -0.015),
    (-0.025, 0.085),
)
HOLE_RADIUS = 0.036


def _new_mesh_obj(name: str, bm: bmesh.types.BMesh) -> bpy.types.Object:
  bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
  mesh = bpy.data.meshes.new(name)
  bm.to_mesh(mesh)
  bm.free()
  obj = bpy.data.objects.new(name, mesh)
  bpy.context.collection.objects.link(obj)
  return obj


def _bool_diff(target_obj: bpy.types.Object, cutter_obj: bpy.types.Object) -> None:
  """Safely applies a DIFFERENCE boolean in Blender 4.5 and removes cutter_obj."""
  bpy.context.view_layer.objects.active = target_obj
  for o in bpy.data.objects:
    o.select_set(o == target_obj)
  mod = target_obj.modifiers.new(name='_BoolDiff', type='BOOLEAN')
  mod_name = mod.name
  mod.operation = 'DIFFERENCE'
  mod.solver = 'EXACT'
  if hasattr(mod, 'use_self'):
    mod.use_self = True
  mod.object = cutter_obj
  bpy.ops.object.modifier_apply(modifier=mod_name)
  target_obj.data.update()
  mesh_data = cutter_obj.data
  bpy.data.objects.remove(cutter_obj, do_unlink=True)
  if mesh_data.users == 0:
    bpy.data.meshes.remove(mesh_data)


def _join_objects(name: str, objs: list[bpy.types.Object]) -> bpy.types.Object:
  """Merges multiple mesh objects into one cleanly without leaving stale meshes."""
  bm = bmesh.new()
  for obj in objs:
    bm.from_mesh(obj.data)
    mesh_data = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh_data)
  return _new_mesh_obj(name, bm)


def _add_extrusion_2020_to_bm(
    bm: bmesh.types.BMesh,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    half_size: float = 0.011,
) -> None:
  """Adds a grooved 2020 V-slot aluminum extrusion bar between p0 and p1."""
  v0 = mathutils.Vector(p0)
  v1 = mathutils.Vector(p1)
  axis = v1 - v0
  length = axis.length
  if length < 1e-6:
    return
  z_dir = axis.normalized()
  up_ref = (
      mathutils.Vector((1.0, 0.0, 0.0))
      if abs(z_dir.z) > 0.9
      else mathutils.Vector((0.0, 0.0, 1.0))
  )
  x_dir = up_ref.cross(z_dir).normalized()
  y_dir = z_dir.cross(x_dir).normalized()

  h = half_size
  c = h * 0.84
  gw = h * 0.28
  gi = h * 0.16
  gd = h * 0.77

  prof = [
      (-c, -h), (-gw, -h), (-gi, -gd), (gi, -gd), (gw, -h), (c, -h),
      (h, -c), (h, -gw), (gd, -gi), (gd, gi), (h, gw), (h, c),
      (c, h), (gw, h), (gi, gd), (-gi, gd), (-gw, h), (-c, h),
      (-h, c), (-h, gw), (-gd, gi), (-gd, -gi), (-h, -gw), (-h, -c),
  ]
  ring0 = [bm.verts.new(v0 + x_dir * px + y_dir * py) for px, py in prof]
  ring1 = [bm.verts.new(v1 + x_dir * px + y_dir * py) for px, py in prof]
  n = len(prof)
  for i in range(n):
    j = (i + 1) % n
    bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
  bm.faces.new(list(reversed(ring0)))
  bm.faces.new(ring1)


def _add_box_to_bm(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    half_extents: tuple[float, float, float],
    bevel_m: float = 0.0,
    euler_xyz: tuple[float, float, float] | None = None,
) -> None:
  temp = bmesh.new()
  bmesh.ops.create_cube(temp, size=1.0)
  for v in temp.verts:
    v.co.x *= half_extents[0] * 2.0
    v.co.y *= half_extents[1] * 2.0
    v.co.z *= half_extents[2] * 2.0
  if bevel_m > 0.0:
    bmesh.ops.bevel(
        temp,
        geom=temp.edges[:],
        offset=bevel_m,
        segments=2,
        affect='EDGES',
        clamp_overlap=True,
    )
  rot = (
      mathutils.Euler(euler_xyz, 'XYZ').to_matrix()
      if euler_xyz is not None
      else mathutils.Matrix.Identity(3)
  )
  offset = mathutils.Vector(center)
  for v in temp.verts:
    v.co = (rot @ v.co) + offset
  # Copy into bm
  vert_map = {}
  for v in temp.verts:
    vert_map[v.index] = bm.verts.new(v.co)
  for f in temp.faces:
    bm.faces.new([vert_map[v.index] for v in f.verts])
  temp.free()


def _add_cyl_to_bm(
    bm: bmesh.types.BMesh,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    radius: float,
    segments: int = 20,
) -> None:
  v0 = mathutils.Vector(p0)
  v1 = mathutils.Vector(p1)
  axis = v1 - v0
  length = axis.length
  if length < 1e-6:
    return
  mid = (v0 + v1) * 0.5
  rot = axis.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
  mat = mathutils.Matrix.Translation(mid) @ rot
  temp = bmesh.new()
  bmesh.ops.create_cone(
      temp,
      cap_ends=True,
      cap_tris=False,
      segments=segments,
      radius1=radius,
      radius2=radius,
      depth=length,
  )
  for v in temp.verts:
    v.co = mat @ v.co
  vmap = {v.index: bm.verts.new(v.co) for v in temp.verts}
  for f in temp.faces:
    bm.faces.new([vmap[v.index] for v in f.verts])
  temp.free()


def _add_gusset_to_bm(
    bm: bmesh.types.BMesh,
    corner: tuple[float, float, float],
    dir_a: tuple[float, float, float],
    dir_b: tuple[float, float, float],
    leg: float = 0.020,
    thickness: float = 0.008,
) -> None:
  """Adds a triangular corner gusset bracket spanning corner + dir_a and dir_b."""
  c = mathutils.Vector(corner)
  da = mathutils.Vector(dir_a).normalized() * leg
  db = mathutils.Vector(dir_b).normalized() * leg
  normal = da.cross(db).normalized() * (thickness * 0.5)
  p0, p1, p2 = c, c + da, c + db
  f_verts = [bm.verts.new(p + normal) for p in (p0, p1, p2)]
  b_verts = [bm.verts.new(p - normal) for p in (p0, p1, p2)]
  bm.faces.new(f_verts)
  bm.faces.new(list(reversed(b_verts)))
  for i in range(3):
    j = (i + 1) % 3
    bm.faces.new((f_verts[i], b_verts[i], b_verts[j], f_verts[j]))


def _add_ring_to_bm(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    inner_r: float,
    outer_r: float,
    z_half: float,
    segments: int = 32,
) -> None:
  cx, cy, cz = center
  in_bot, in_top, out_bot, out_top = [], [], [], []
  for i in range(segments):
    a = 2.0 * math.pi * i / segments
    ca, sa = math.cos(a), math.sin(a)
    in_bot.append(bm.verts.new((cx + inner_r * ca, cy + inner_r * sa, cz - z_half)))
    in_top.append(bm.verts.new((cx + inner_r * ca, cy + inner_r * sa, cz + z_half)))
    out_bot.append(bm.verts.new((cx + outer_r * ca, cy + outer_r * sa, cz - z_half)))
    out_top.append(bm.verts.new((cx + outer_r * ca, cy + outer_r * sa, cz + z_half)))
  for i in range(segments):
    j = (i + 1) % segments
    bm.faces.new((out_bot[i], out_bot[j], out_top[j], out_top[i]))
    bm.faces.new((in_top[i], in_top[j], in_bot[j], in_bot[i]))
    bm.faces.new((in_top[i], out_top[i], out_top[j], in_top[j]))
    bm.faces.new((out_bot[i], in_bot[i], in_bot[j], out_bot[j]))


def build_cabinet_meshes() -> dict[str, dict[str, int]]:
  stats = {}

  # 1. alu_frame_vis.obj: 2020 V-slot extrusions, gussets, bearing blocks, drive shafts
  bm = bmesh.new()
  # 4 vertical pillars
  for sx in (-0.22, 0.22):
    for sy in (-0.22, 0.22):
      _add_extrusion_2020_to_bm(bm, (sx, sy, 0.0), (sx, sy, 0.540), 0.011)
  # 3 horizontal perimeter rings
  for lz in (0.015, 0.155, 0.520):
    for sy in (-0.22, 0.22):
      _add_extrusion_2020_to_bm(bm, (-0.209, sy, lz), (0.209, sy, lz), 0.011)
    for sx in (-0.22, 0.22):
      _add_extrusion_2020_to_bm(bm, (sx, -0.209, lz), (sx, 0.209, lz), 0.011)
  # Front outrigger 2020 stubs supporting console plate (top flush at z=0.125)
  for sx in (-0.22, 0.22):
    _add_extrusion_2020_to_bm(bm, (sx, -0.292, 0.114), (sx, -0.231, 0.114), 0.011)
    _add_gusset_to_bm(bm, (sx, -0.231, 0.103), (0, -1, 0), (0, 0, -1), 0.022, 0.008)
  # Corner gusset brackets
  for sx, dx in ((-0.209, 1.0), (0.209, -1.0)):
    for sy, dy in ((-0.209, 1.0), (0.209, -1.0)):
      _add_gusset_to_bm(bm, (sx, sy, 0.509), (dx, 0, 0), (0, 0, -1), 0.018, 0.007)
      _add_gusset_to_bm(bm, (sx, sy, 0.509), (0, dy, 0), (0, 0, -1), 0.018, 0.007)
      _add_gusset_to_bm(bm, (sx, sy, 0.144), (dx, 0, 0), (0, 0, -1), 0.018, 0.007)
      _add_gusset_to_bm(bm, (sx, sy, 0.026), (dx, 0, 0), (0, 0, 1), 0.018, 0.007)
  # 4 top pillow-block bearing housings + front/rear horizontal drive shafts
  for sx in (-0.22, 0.22):
    for sy in (-0.205, 0.205):
      _add_box_to_bm(bm, (sx, sy, 0.542), (0.010, 0.011, 0.012), 0.0015)
      _add_cyl_to_bm(bm, (sx - 0.012, sy, 0.556), (sx + 0.012, sy, 0.556), 0.010, 16)
  for sy in (-0.205, 0.205):
    _add_cyl_to_bm(bm, (-0.236, sy, 0.556), (0.236, sy, 0.556), 0.0045, 16)
  # Rear Y-motor L-bracket
  _add_box_to_bm(bm, (0.030, 0.228, 0.535), (0.018, 0.016, 0.004), 0.001)
  _add_box_to_bm(bm, (0.030, 0.215, 0.548), (0.018, 0.004, 0.016), 0.001)

  alu_obj = _new_mesh_obj('alu_frame_vis', bm)
  stats['alu_frame_vis'] = bmu.finalize_and_export_obj(
      alu_obj, os.path.join(OUT_MESH_DIR, 'alu_frame_vis.obj'), crease_deg=35.0
  )

  # 2. frame_dark_vis.obj: pulleys, 2-strand Y belts, Y-motor, lower tray, console bezels, TCRT5000
  bm = bmesh.new()
  for sx in (-0.22, 0.22):
    for sy in (-0.205, 0.205):
      _add_cyl_to_bm(bm, (sx - 0.008, sy, 0.556), (sx - 0.006, sy, 0.556), 0.019, 24)
      _add_cyl_to_bm(bm, (sx + 0.006, sy, 0.556), (sx + 0.008, sy, 0.556), 0.019, 24)
      _add_cyl_to_bm(bm, (sx - 0.006, sy, 0.556), (sx + 0.006, sy, 0.556), 0.014, 20)
    # 2-strand timing belt loop along Y
    _add_box_to_bm(bm, (sx, 0.0, 0.571), (0.0035, 0.205, 0.0016))
    _add_box_to_bm(bm, (sx, 0.0, 0.541), (0.0035, 0.205, 0.0016))
  # Rear Y-axis DC geared motor + gearbox + coupler
  _add_cyl_to_bm(bm, (-0.005, 0.205, 0.556), (0.012, 0.205, 0.556), 0.009, 16)
  _add_cyl_to_bm(bm, (-0.018, 0.244, 0.556), (0.044, 0.244, 0.556), 0.014, 20)
  _add_box_to_bm(bm, (0.014, 0.228, 0.556), (0.014, 0.016, 0.014), 0.002)
  # Sloped under-deck ball-return chute & front collection tray
  chute_tilt = math.atan2(0.088 - 0.024, 0.480)
  _add_box_to_bm(
      bm,
      (0.0, -0.035, 0.056),
      (0.206, 0.242, 0.003),
      euler_xyz=(chute_tilt, 0.0, 0.0),
  )
  for sx in (-0.206, 0.206):
    _add_box_to_bm(
        bm,
        (sx, -0.035, 0.072),
        (0.004, 0.242, 0.018),
        euler_xyz=(chute_tilt, 0.0, 0.0),
    )
  _add_box_to_bm(bm, (0.0, 0.208, 0.104), (0.210, 0.004, 0.020))
  _add_box_to_bm(bm, (0.0, -0.278, 0.040), (0.210, 0.005, 0.022), bevel_m=0.001)
  # Console dark trim: joystick boot, button collars, LCD bezel
  _add_cyl_to_bm(bm, (-0.170, -0.260, 0.131), (-0.170, -0.260, 0.137), 0.015, 20)
  for bx in (-0.075, -0.025):
    _add_cyl_to_bm(bm, (bx, -0.260, 0.131), (bx, -0.260, 0.135), 0.014, 20)
  _add_box_to_bm(bm, (0.105, -0.260, 0.1335), (0.044, 0.019, 0.003), 0.001)
  # Under-deck TCRT5000 sensor housings
  for hx, hy in HOLES:
    _add_box_to_bm(bm, (hx, hy + HOLE_RADIUS + 0.010, DECK_Z - 0.022), (0.014, 0.006, 0.008), 0.001)

  dark_obj = _new_mesh_obj('frame_dark_vis', bm)
  stats['frame_dark_vis'] = bmu.finalize_and_export_obj(
      dark_obj, os.path.join(OUT_MESH_DIR, 'frame_dark_vis.obj'), crease_deg=35.0
  )

  # 3. deck_plate_vis.obj: Boolean-perforated white playfield deck + front console shelf
  bm_deck = bmesh.new()
  _add_box_to_bm(bm_deck, (0.0, 0.0, DECK_Z - 0.005), (0.212, 0.212, 0.005), 0.0015)
  deck_obj = _new_mesh_obj('deck_plate_vis', bm_deck)

  for idx, (hx, hy) in enumerate(HOLES):
    bm_cut = bmesh.new()
    _add_cyl_to_bm(bm_cut, (hx, hy, DECK_Z - 0.020), (hx, hy, DECK_Z + 0.020), HOLE_RADIUS, 36)
    cutter = _new_mesh_obj(f'hole_cutter_{idx}', bm_cut)
    _bool_diff(deck_obj, cutter)

  bm_shelf = bmesh.new()
  _add_box_to_bm(bm_shelf, (0.0, -0.260, 0.128), (0.235, 0.032, 0.003), 0.001)
  shelf_obj = _new_mesh_obj('console_shelf_tmp', bm_shelf)
  deck_combined = _join_objects('deck_plate_vis', [deck_obj, shelf_obj])
  stats['deck_plate_vis'] = bmu.finalize_and_export_obj(
      deck_combined, os.path.join(OUT_MESH_DIR, 'deck_plate_vis.obj'), crease_deg=35.0
  )

  # 4. hole_hardware_vis.obj: M3 standoffs + cap nuts, joystick shaft
  bm = bmesh.new()
  for hx, hy in HOLES:
    for p_idx in range(3):
      ang = math.radians(30.0 + p_idx * 120.0)
      px = hx + (HOLE_RADIUS + 0.011) * math.cos(ang)
      py = hy + (HOLE_RADIUS + 0.011) * math.sin(ang)
      _add_cyl_to_bm(bm, (px, py, DECK_Z), (px, py, DECK_Z + 0.020), 0.0022, 8)
      _add_cyl_to_bm(bm, (px, py, DECK_Z + 0.020), (px, py, DECK_Z + 0.0235), 0.0036, 6)
  _add_cyl_to_bm(bm, (-0.170, -0.260, 0.135), (-0.170, -0.260, 0.176), 0.0045, 16)
  hw_obj = _new_mesh_obj('hole_hardware_vis', bm)
  stats['hole_hardware_vis'] = bmu.finalize_and_export_obj(
      hw_obj, os.path.join(OUT_MESH_DIR, 'hole_hardware_vis.obj'), crease_deg=35.0
  )

  # 4b. Color-coded anodized hole bezel rings (10pt, 20pt, 30pt)
  for (hx, hy), pts in zip(HOLES, (10, 20, 30)):
    bm_ring = bmesh.new()
    _add_ring_to_bm(
        bm_ring,
        (hx, hy, DECK_Z + 0.0012),
        HOLE_RADIUS,
        HOLE_RADIUS + 0.0065,
        0.0014,
        36,
    )
    rname = f'hole_ring_{pts}_vis'
    ring_obj = _new_mesh_obj(rname, bm_ring)
    stats[rname] = bmu.finalize_and_export_obj(
        ring_obj, os.path.join(OUT_MESH_DIR, f'{rname}.obj'), crease_deg=35.0
    )

  # 5. joystick_ball_vis.obj
  bm = bmesh.new()
  bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.017)
  for v in bm.verts:
    v.co += mathutils.Vector((-0.170, -0.260, 0.184))
  for f in bm.faces:
    f.smooth = True
  jb_obj = _new_mesh_obj('joystick_ball_vis', bm)
  stats['joystick_ball_vis'] = bmu.finalize_and_export_obj(
      jb_obj, os.path.join(OUT_MESH_DIR, 'joystick_ball_vis.obj')
  )

  # 6. arcade_buttons_vis.obj
  bm = bmesh.new()
  for bx in (-0.075, -0.025):
    _add_cyl_to_bm(bm, (bx, -0.260, 0.134), (bx, -0.260, 0.140), 0.011, 20)
    _add_cyl_to_bm(bm, (bx, -0.260, 0.140), (bx, -0.260, 0.142), 0.0095, 20)
  ab_obj = _new_mesh_obj('arcade_buttons_vis', bm)
  stats['arcade_buttons_vis'] = bmu.finalize_and_export_obj(
      ab_obj, os.path.join(OUT_MESH_DIR, 'arcade_buttons_vis.obj'), crease_deg=35.0
  )

  # 7. lcd_screen_vis.obj
  bm = bmesh.new()
  _add_box_to_bm(bm, (0.105, -0.260, 0.1365), (0.036, 0.011, 0.0015))
  lcd_obj = _new_mesh_obj('lcd_screen_vis', bm)
  stats['lcd_screen_vis'] = bmu.finalize_and_export_obj(
      lcd_obj, os.path.join(OUT_MESH_DIR, 'lcd_screen_vis.obj'), crease_deg=35.0
  )

  return stats


def build_gantry_and_winch_meshes() -> dict[str, dict[str, int]]:
  stats = {}
  bridge_origin = (0.0, 0.0, 0.542)

  # 1. y_bridge_alu_vis.obj: Twin parallel 2020 rails + slider endplates + X-motor L-bracket
  bm = bmesh.new()
  for sy in (-0.026, 0.026):
    _add_extrusion_2020_to_bm(bm, (-0.214, sy, 0.542), (0.214, sy, 0.542), 0.0085)
  for sx in (-0.218, 0.218):
    _add_box_to_bm(bm, (sx, 0.0, 0.546), (0.005, 0.038, 0.015), 0.001)
    # Slider blocks hugging the Y belts
    _add_box_to_bm(bm, (sx, 0.0, 0.562), (0.007, 0.016, 0.012), 0.001)
  # X-motor L-bracket at right side
  _add_box_to_bm(bm, (0.175, 0.020, 0.556), (0.016, 0.014, 0.004), 0.001)
  yb_alu = _new_mesh_obj('y_bridge_alu_vis', bm)
  stats['y_bridge_alu_vis'] = bmu.finalize_and_export_obj(
      yb_alu,
      os.path.join(OUT_MESH_DIR, 'y_bridge_alu_vis.obj'),
      crease_deg=35.0,
      body_pos=bridge_origin,
  )

  # 2. y_bridge_dark_vis.obj: X pulleys, 2-strand X timing belt, X-axis DC geared motor
  bm = bmesh.new()
  for sx in (-0.195, 0.195):
    _add_cyl_to_bm(bm, (sx, -0.008, 0.564), (sx, -0.006, 0.564), 0.014, 20)
    _add_cyl_to_bm(bm, (sx, 0.006, 0.564), (sx, 0.008, 0.564), 0.014, 20)
    _add_cyl_to_bm(bm, (sx, -0.006, 0.564), (sx, 0.006, 0.564), 0.010, 18)
  _add_box_to_bm(bm, (0.0, 0.0, 0.574), (0.195, 0.003, 0.0015))
  _add_box_to_bm(bm, (0.0, 0.0, 0.554), (0.195, 0.003, 0.0015))
  _add_cyl_to_bm(bm, (0.175, 0.012, 0.564), (0.175, 0.056, 0.564), 0.013, 20)
  _add_box_to_bm(bm, (0.175, 0.014, 0.564), (0.013, 0.012, 0.013), 0.002)
  yb_dark = _new_mesh_obj('y_bridge_dark_vis', bm)
  stats['y_bridge_dark_vis'] = bmu.finalize_and_export_obj(
      yb_dark,
      os.path.join(OUT_MESH_DIR, 'y_bridge_dark_vis.obj'),
      crease_deg=35.0,
      body_pos=bridge_origin,
  )

  # 3. x_carriage_vis.obj: Perforated saddle plate + dual bearing brackets + Z-winch motor
  bm_saddle = bmesh.new()
  _add_box_to_bm(bm_saddle, (0.0, 0.0, 0.554), (0.036, 0.038, 0.0035), 0.001)
  saddle_obj = _new_mesh_obj('x_saddle_tmp', bm_saddle)
  bm_cut = bmesh.new()
  _add_box_to_bm(bm_cut, (0.0, 0.0, 0.554), (0.012, 0.012, 0.020))
  cut_obj = _new_mesh_obj('x_saddle_cut_tmp', bm_cut)
  _bool_diff(saddle_obj, cut_obj)

  bm_parts = bmesh.new()
  for sx in (-0.026, 0.026):
    for sy in (-0.026, 0.026):
      _add_box_to_bm(bm_parts, (sx, sy, 0.542), (0.010, 0.009, 0.009), 0.001)
  for sx in (-0.020, 0.020):
    _add_box_to_bm(bm_parts, (sx, 0.0, 0.563), (0.003, 0.012, 0.011), 0.001)
  # Z-winch DC motor + gearbox mounted next to spool along X
  _add_cyl_to_bm(bm_parts, (0.022, 0.0, 0.560), (0.062, 0.0, 0.560), 0.011, 18)
  _add_box_to_bm(bm_parts, (0.029, 0.0, 0.560), (0.009, 0.012, 0.012), 0.0015)
  parts_obj = _new_mesh_obj('x_parts_tmp', bm_parts)
  xc_obj = _join_objects('x_carriage_vis', [saddle_obj, parts_obj])
  stats['x_carriage_vis'] = bmu.finalize_and_export_obj(
      xc_obj,
      os.path.join(OUT_MESH_DIR, 'x_carriage_vis.obj'),
      crease_deg=35.0,
      body_pos=bridge_origin,
  )

  # 4. winch_drum_vis.obj & winch_coil_vis.obj (origin at (0, 0, 0.560))
  drum_origin = (0.0, 0.0, 0.560)
  bm_drum = bmesh.new()
  _add_cyl_to_bm(bm_drum, (-0.022, 0.0, 0.560), (0.022, 0.0, 0.560), 0.0035, 16)
  for sx in (-0.0145, 0.0145):
    _add_cyl_to_bm(
        bm_drum,
        (sx - 0.0015, 0.0, 0.560),
        (sx + 0.0015, 0.0, 0.560),
        0.020,
        28,
    )
  drum_obj = _new_mesh_obj('winch_drum_vis', bm_drum)
  # Carve 4 circular spoke cutouts through both flanges so rotation is super clear!
  for k in range(4):
    ang = math.radians(k * 90.0 + 45.0)
    cy = 0.0125 * math.cos(ang)
    cz = 0.560 + 0.0125 * math.sin(ang)
    bm_sc = bmesh.new()
    _add_cyl_to_bm(bm_sc, (-0.025, cy, cz), (0.025, cy, cz), 0.0042, 16)
    sc_obj = _new_mesh_obj(f'drum_hole_{k}', bm_sc)
    _bool_diff(drum_obj, sc_obj)

  stats['winch_drum_vis'] = bmu.finalize_and_export_obj(
      drum_obj,
      os.path.join(OUT_MESH_DIR, 'winch_drum_vis.obj'),
      crease_deg=35.0,
      body_pos=drum_origin,
  )

  # Cable coil wrapped around core (alternating ribs)
  bm_coil = bmesh.new()
  _add_cyl_to_bm(bm_coil, (-0.013, 0.0, 0.560), (0.013, 0.0, 0.560), 0.0115, 24)
  for i in range(9):
    rx = -0.0112 + i * 0.0028
    _add_cyl_to_bm(bm_coil, (rx - 0.001, 0.0, 0.560), (rx + 0.001, 0.0, 0.560), 0.0132, 24)
  coil_obj = _new_mesh_obj('winch_coil_vis', bm_coil)
  stats['winch_coil_vis'] = bmu.finalize_and_export_obj(
      coil_obj,
      os.path.join(OUT_MESH_DIR, 'winch_coil_vis.obj'),
      crease_deg=35.0,
      body_pos=drum_origin,
  )

  return stats


def build_solenoid_and_claw_meshes() -> dict[str, dict[str, int]]:
  stats = {}

  # 1. solenoid_housing_vis.obj (local to claw_head at (0, 0, 0))
  bm = bmesh.new()
  # Top eyebolt stem + ring centered at (0, 0, 0.006)
  _add_cyl_to_bm(bm, (0.0, 0.0, -0.006), (0.0, 0.0, 0.002), 0.0035, 16)
  eyebolt_pts = []
  for i in range(18):
    a = 2.0 * math.pi * (i % 16) / 16.0
    eyebolt_pts.append((0.0055 * math.cos(a), 0.0, 0.006 + 0.0055 * math.sin(a), 0.0018))
  eye_mesh = bmu.swept_tube('eyebolt_tmp', eyebolt_pts, bevel_resolution=3)

  # Stepped upper & lower solenoid caps
  _add_cyl_to_bm(bm, (0.0, 0.0, -0.017), (0.0, 0.0, -0.006), 0.0235, 28)
  _add_cyl_to_bm(bm, (0.0, 0.0, -0.006), (0.0, 0.0, -0.003), 0.0195, 28)
  _add_cyl_to_bm(bm, (0.0, 0.0, -0.048), (0.0, 0.0, -0.032), 0.0235, 28)
  _add_cyl_to_bm(bm, (0.0, 0.0, -0.052), (0.0, 0.0, -0.048), 0.0190, 28)

  # 3 radial bottom clevis hinge yokes at 0, 120, 240 deg
  for idx in range(3):
    az = math.radians(idx * 120.0)
    ca, sa = math.cos(az), math.sin(az)
    tx, ty = -sa, ca
    cx, cy = 0.021 * ca, 0.021 * sa
    for side in (-0.0055, 0.0055):
      # Small rotated ear block built directly via box vertices
      temp = bmesh.new()
      bmesh.ops.create_cube(temp, size=1.0)
      for v in temp.verts:
        lx = v.co.x * 0.008 + 0.020
        ly = v.co.y * 0.003 + side
        lz = v.co.z * 0.009 - 0.050
        v.co.x = lx * ca - ly * sa
        v.co.y = lx * sa + ly * ca
        v.co.z = lz
      vmap = {v.index: bm.verts.new(v.co) for v in temp.verts}
      for f in temp.faces:
        bm.faces.new([vmap[v.index] for v in f.verts])
      temp.free()

  shell_tmp = _new_mesh_obj('sol_shell_tmp', bm)
  sol_obj = _join_objects('solenoid_housing_vis', [shell_tmp, eye_mesh])
  stats['solenoid_housing_vis'] = bmu.finalize_and_export_obj(
      sol_obj, os.path.join(OUT_MESH_DIR, 'solenoid_housing_vis.obj'), crease_deg=35.0
  )

  # 2. solenoid_trim_vis.obj: Center coil sleeve
  bm = bmesh.new()
  _add_cyl_to_bm(bm, (0.0, 0.0, -0.032), (0.0, 0.0, -0.017), 0.0243, 28)
  trim_obj = _new_mesh_obj('solenoid_trim_vis', bm)
  stats['solenoid_trim_vis'] = bmu.finalize_and_export_obj(
      trim_obj, os.path.join(OUT_MESH_DIR, 'solenoid_trim_vis.obj'), crease_deg=35.0
  )

  # 2b. solenoid_plunger_vis.obj: Retracting steel pull-plunger + linkage collar (origin at claw_head-local (0,0,-0.052))
  bm_pl = bmesh.new()
  _add_cyl_to_bm(bm_pl, (0.0, 0.0, 0.000), (0.0, 0.0, 0.022), 0.0065, 20)
  _add_cyl_to_bm(bm_pl, (0.0, 0.0, -0.004), (0.0, 0.0, 0.000), 0.0145, 24)
  pl_obj = _new_mesh_obj('solenoid_plunger_vis', bm_pl)
  stats['solenoid_plunger_vis'] = bmu.finalize_and_export_obj(
      pl_obj, os.path.join(OUT_MESH_DIR, 'solenoid_plunger_vis.obj'), crease_deg=35.0
  )

  # 3. claw_prong_vis.obj: CAD-matched arched dual-wire hoop prong + pull-lever tab around hinge (0, 0, 0)
  prong_pts = [
      (0.000,  0.0045,  0.000, 0.0020),
      (0.010,  0.0045, -0.012, 0.0020),
      (0.017,  0.0042, -0.028, 0.0020),
      (0.013,  0.0032, -0.043, 0.0020),
      (0.003,  0.0014, -0.055, 0.0020),
      (0.001,  0.0000, -0.056, 0.0020),
      (0.003, -0.0014, -0.055, 0.0020),
      (0.013, -0.0032, -0.043, 0.0020),
      (0.017, -0.0042, -0.028, 0.0020),
      (0.010, -0.0045, -0.012, 0.0020),
      (0.000, -0.0045,  0.000, 0.0020),
  ]
  hoop_mesh = bmu.swept_tube('claw_hoop_tmp', prong_pts, bevel_resolution=3)

  bm_pin = bmesh.new()
  _add_cyl_to_bm(bm_pin, (0.0, -0.007, 0.0), (0.0, 0.007, 0.0), 0.0022, 12)
  _add_cyl_to_bm(bm_pin, (0.0, 0.0, 0.0), (-0.008, 0.0, -0.002), 0.0018, 10)
  pin_obj = _new_mesh_obj('claw_pin_tmp', bm_pin)
  prong_obj = _join_objects('claw_prong_vis', [hoop_mesh, pin_obj])
  stats['claw_prong_vis'] = bmu.finalize_and_export_obj(
      prong_obj, os.path.join(OUT_MESH_DIR, 'claw_prong_vis.obj'), crease_deg=35.0
  )

  # 4. claw_pad_vis.obj: Small high-grip tip sleeve
  bm_pad = bmesh.new()
  _add_box_to_bm(bm_pad, (0.0032, 0.0, -0.0525), (0.0032, 0.0040, 0.0042), 0.0010)
  pad_obj = _new_mesh_obj('claw_pad_vis', bm_pad)
  stats['claw_pad_vis'] = bmu.finalize_and_export_obj(
      pad_obj, os.path.join(OUT_MESH_DIR, 'claw_pad_vis.obj'), crease_deg=35.0
  )

  return stats


def main() -> None:
  os.makedirs(OUT_MESH_DIR, exist_ok=True)
  os.makedirs(os.path.dirname(SCRATCH_BLEND), exist_ok=True)
  bmu.clear_scene()

  all_stats = {}
  all_stats.update(build_cabinet_meshes())
  all_stats.update(build_gantry_and_winch_meshes())
  all_stats.update(build_solenoid_and_claw_meshes())

  bpy.ops.wm.save_as_mainfile(filepath=SCRATCH_BLEND)
  total_tris = sum(s['tris'] + 2 * s['quads'] for s in all_stats.values())
  print(f'Exported {len(all_stats)} meshes to {OUT_MESH_DIR}, total tris ~{total_tris}:')
  for k, s in all_stats.items():
    print(f'  {k}: verts={s["verts"]}, quads={s["quads"]}, tris={s["tris"]}')


if __name__ == '__main__':
  main()
