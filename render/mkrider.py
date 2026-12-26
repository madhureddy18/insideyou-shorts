"""Pose the MakeHuman body (CC0) on the bike, drape riding gear with cloth simulation, save rider.blend"""
import bpy, sys, math
sys.path.insert(0, '.')
from lib import *
import lib
bpy.ops.wm.open_mainfile(filepath='/home/claude/real440/human.blend')
S = bpy.context.scene; body = bpy.data.objects['Human']; rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
bpy.context.view_layer.objects.active = body
if body.data.shape_keys:
    bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
# keep only the body surface
bm = bmesh.new(); bm.from_mesh(body.data); dl = bm.verts.layers.deform.active; bi = body.vertex_groups['body'].index
bmesh.ops.delete(bm, geom=[v for v in bm.verts if bi not in v[dl]], context='VERTS'); bm.to_mesh(body.data); bm.free()
for m in list(body.modifiers):
    if m.type != 'ARMATURE': body.modifiers.remove(m)
rig.rotation_euler = (0, 0, pi / 2); bpy.context.view_layer.update(); W = rig.matrix_world.copy(); Wi = W.inverted()
F0, F1, F2 = 1, 40, 62
PB = rig.pose.bones
for b in PB: b.rotation_mode = 'QUATERNION'; b.keyframe_insert('rotation_quaternion', frame=F0); b.keyframe_insert('location', frame=F0)
S.frame_set(F1)
def upd(): bpy.context.view_layer.update()
def aimb(n, d, twist=0.):
    b = PB[n]; upd(); cur = (b.tail - b.head).normalized(); d = (Wi.to_3x3() @ V(d)).normalized(); q = cur.rotation_difference(d)
    if twist: q = Quaternion(d, twist) @ q
    h = b.head.copy(); b.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ b.matrix; upd()
def ik(a, b, tgt, pole):
    A, B = PB[a], PB[b]; upd(); h = W @ A.head; t = V(tgt); la, lb = A.length, B.length; d = t - h; L = min(d.length, (la + lb) * .999); u = d.normalized(); ca = (la * la + L * L - lb * lb) / (2 * la * L); p = V(pole) - h; p = (p - u * p.dot(u)).normalized()
    k = h + u * (la * ca) + p * (la * math.sqrt(max(0, 1 - ca * ca))); aimb(a, k - h); aimb(b, t - k)
PB['Root'].location = (0, 0, 0)
pel = PB['pelvis']; upd(); goal = V((-.285, 0, .905)); hip = W @ PB['thigh_l'].head; hip.y = 0; mv = goal - hip; mm = pel.matrix.copy(); mm.translation = pel.matrix.translation + Wi.to_3x3() @ mv; pel.matrix = mm; upd()
aimb('pelvis', (.02, 0, 1)); aimb('spine_01', (.16, 0, 1)); aimb('spine_02', (.26, 0, 1)); aimb('spine_03', (.34, 0, 1)); aimb('neck_01', (.32, 0, 1)); aimb('head', (.06, 0, 1))
for s, y in (('l', 1), ('r', -1)):
    aimb('clavicle_' + s, (.30, y, -.06))
    ik('upperarm_' + s, 'lowerarm_' + s, (.262, y * .375, 1.205), (-.15, y * .75, 1.02))
    aimb('hand_' + s, (.93, y * .06, -.22), 0)
    for f in ('index', 'middle', 'ring', 'pinky'):
        aimb(f'{f}_01_{s}', (.72, y * .03, -.62)); aimb(f'{f}_02_{s}', (-.30, 0, -.95)); aimb(f'{f}_03_{s}', (-.92, 0, .1))
    aimb('thumb_01_' + s, (.6, -y * .5, -.5)); aimb('thumb_02_' + s, (.5, -y * .2, -.8)); aimb('thumb_03_' + s, (.45, y * .1, -.85))
    ik('thigh_' + s, 'calf_' + s, (-.262, y * .20, .425), (.5, y * .30, .75)); aimb('foot_' + s, (.93, y * .18, -.42)); aimb('ball_' + s, (1, y * .15, -.05))
for b in PB: b.keyframe_insert('rotation_quaternion', frame=F1); b.keyframe_insert('location', frame=F1)
S.frame_set(F1); upd(); print('hand', [tuple(round(c, 3) for c in W @ PB['hand_' + s].head) for s in 'lr'], 'foot', tuple(W @ PB['foot_l'].head), 'head', tuple(W @ PB['head'].head), tuple(W @ PB['head'].tail))
HEAD = (W @ PB['head'].head.copy(), W @ PB['head'].tail.copy())
# ------------------------------------------------------------------ garments = copies of body regions
names = {g.index: g.name for g in body.vertex_groups}
def weight(v, keys): return sum(g.weight for g in v.groups if any(names[g.group].startswith(k) for k in keys))
rest = [v.co.copy() for v in body.data.vertices]
def region(name, test, off, sub, m, solid=.003):
    o = body.copy(); o.data = body.data.copy(); o.name = name; link(o); o.data.materials.clear(); o.data.materials.append(m)
    keep = set(v.index for v in body.data.vertices if test(v)); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keep for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if sub: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.6)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off(v.co)
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data); bm.free(); return o
jm = lib.mat('jacket', '#3a3f42', .82, bump=.5, bscale=1500, var=.10, dust=.15); pm = lib.mat('pants', '#1d1f21', .85, bump=.5, bscale=1500, dust=.3)
def panels(m, bands):
    t = m.node_tree; b = t.nodes['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket; tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Object'], sp.inputs[0])
    for lo, hi, col, axis in bands:
        def cmp(op, v):
            n = t.nodes.new('ShaderNodeMath'); n.operation = op; n.inputs[1].default_value = v; t.links.new(sp.outputs[axis], n.inputs[0]); return n
        a, c = cmp('GREATER_THAN', lo), cmp('LESS_THAN', hi); mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; t.links.new(a.outputs[0], mu.inputs[0]); t.links.new(c.outputs[0], mu.inputs[1])
        mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*srgb(col), 1); t.links.new(mu.outputs[0], mx.inputs[0]); t.links.new(src, mx.inputs[6]); src = mx.outputs[2]
    t.links.new(src, b.inputs['Base Color'])
panels(jm, [(1.345, 9, '#a3a196', 2), (1.330, 1.345, '#c4521f', 2)])
Z = lambda v: v.co.z
arm = ('upperarm', 'lowerarm', 'clavicle'); wr = PB['hand_l'].bone.head_local
def isj(v): return (weight(v, arm + ('spine',)) > .5 or (weight(v, ('pelvis',)) > .3 and Z(v) > .90) or (weight(v, ('neck',)) > .1 and Z(v) < 1.535)) and weight(v, ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb')) < .45 and weight(v, ('thigh',)) < .75 and Z(v) < 1.545 and Z(v) > .84
def isp(v): return (weight(v, ('pelvis', 'thigh', 'calf')) > .5 or Z(v) < 1.06 and weight(v, ('spine',)) > .3) and Z(v) > .23 and Z(v) < 1.03 and weight(v, ('lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')) < .1
jacket = region('jacket', isj, lambda c: .026 if c.z > 1.0 else .032, True, jm); pants = region('pants', isp, lambda c: (.004 if c.z > .93 else .017) + (.012 if c.z < .6 else 0), True, pm)
def cloth(o, pin, q=7, mass=.45, bend=2.2, tens=18.):
    vg = o.vertex_groups.new(name='pin')
    for v in o.data.vertices:
        w = pin(v)
        if w > 0: vg.add([v.index], w, 'REPLACE')
    c = o.modifiers.new('cloth', 'CLOTH'); st = c.settings; st.quality = q; st.mass = mass; st.air_damping = 2; st.tension_stiffness = tens; st.compression_stiffness = tens; st.shear_stiffness = 8; st.bending_stiffness = bend; st.tension_damping = 8; st.compression_damping = 8; st.vertex_group_mass = 'pin'
    st.use_internal_springs = False; c.collision_settings.distance_min = .004; c.collision_settings.collision_quality = 3; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .003; c.point_cache.frame_start = F0; c.point_cache.frame_end = F2; st.shrink_min = -.05
cm = body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .004; body.collision.cloth_friction = 12
def near(o): return {n: g.index for n, g in ((g.name, g) for g in o.vertex_groups)}
jg = near(jacket); pg = near(pants)
def gw(v, ids): return sum(g.weight for g in v.groups if g.group in ids)
hj = {i for n, i in jg.items() if n.startswith(('hand',))}; cl = {i for n, i in jg.items() if n.startswith('neck')}
cloth(jacket, lambda v: 1. if (v.co.z < .925 and abs(v.co.x) < .3) or v.co.z > 1.50 or gw(v, hj) > .18 else (.02 if v.co.z > 1.40 and abs(v.co.x) < .2 else 0))
cloth(pants, lambda v: 1. if v.co.z > .985 or v.co.z < .29 else 0, bend=1.4)
S.frame_start, S.frame_end = F0, F2
for f in range(F0, F2 + 1): S.frame_set(f)
# ------------------------------------------------------------------ bake
dg = bpy.context.evaluated_depsgraph_get(); out = []
def bake(o, name, m=None):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); n = bpy.data.objects.new(name, me); n['bake'] = 1; me.materials.clear(); me.materials.append(m); 
    for g in list(n.vertex_groups): pass
    return n
R = []
for o, n, m in ((jacket, 'rider_jacket', jm), (pants, 'rider_pants', pm)):
    b = bake(o, n, m); link(b); smooth(b, 180); t = b.modifiers.new('t', 'SOLIDIFY'); t.thickness = .003; sb = b.modifiers.new('s', 'SUBSURF'); sb.levels = sb.render_levels = 1; R.append(b)
bb = bake(body, 'rb', None); link(bb); grp = body.vertex_groups
def part(name, test, off, m, sub=1):
    """gloves, boots, neck: from the posed body"""
    me = bb.data.copy(); keep = set(v.index for v in body.data.vertices if test(v)); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keep for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    for _ in range(2 if off > .008 else 1): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); link(o); me.materials.clear(); me.materials.append(m); smooth(o, 180); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .003; s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub; R.append(o); return o
part('rider_gloves', lambda v: weight(v, ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb')) > .25, .0045, leather('gloveleather', '#141414'))
bt = part('rider_boots', lambda v: weight(v, ('foot', 'ball', 'calf')) > .5 and Z(v) < .34, .012, leather('bootleather', '#1a1512'))
bt.modifiers.clear(); q = bt.modifiers.new('t', 'SOLIDIFY'); q.thickness = .02; q.offset = -1; q = bt.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .011; q.use_smooth_shade = True; q = bt.modifiers.new('sm', 'SMOOTH'); q.iterations = 14; q.factor = .6; q = bt.modifiers.new('d', 'DISPLACE'); q.strength = .010; q.mid_level = 0; q = bt.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1
bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(bt.evaluated_get(bpy.context.evaluated_depsgraph_get())); bt.modifiers.clear(); bt.data = me; smooth(bt, 180)
part('rider_neck', lambda v: weight(v, ('neck', 'head')) > .3 and Z(v) < 1.62, .006, lib.mat('buff', '#24282b', .95, bump=.4))
bm_ = lib.mat('sole', '#0c0c0c', .85)
for s in (1, -1):
    a = W @ PB['foot_l' if s > 0 else 'foot_r'].head; t = W @ PB['ball_l' if s > 0 else 'ball_r'].tail; d = (t - a); d.z = 0; d.normalize(); mid = V((a.x, a.y, 0)).lerp(V((t.x, t.y, 0)), .42); lo = min((v.co.z for v in bb.data.vertices if abs(v.co.y - a.y) < .08 and abs(v.co.x - mid.x) < .15), default=.33)
    b = box((.285, .098, .024), bm_, None, (mid.x, mid.y, lo - .012), (0, 0, math.atan2(d.y, d.x)), .011, 'rider_sole'); R.append(b)
    for z in (.10, .17, .24):                                       # boot buckles
        pass
# ------------------------------------------------------------------ helmet (adventure style: shell, chin bar, peak, dark visor)
H = empty('rider_helmet'); c = HEAD[0] + (HEAD[1] - HEAD[0]) * .58 + V((.012, 0, 0)); H.location = c; H.rotation_euler = (0, .03, 0); R.append(H)
sh = lib.mat('helmet', '#d9d6cd', .28, coat=1., var=.03, dust=.12); bk = lib.mat('hblack', '#0d0e10', .45); vis = lib.mat('visor', '#050608', .05, .0, coat=1., var=0, spec=.8); acc = lib.mat('hstripe', '#b4421f', .35, coat=.8)
def shell(th, ph, k=1.):
    x, y, z = math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph); r = V((x * .152, y * .124, z * .146))
    f = max(0, x); jaw = max(0, -z - .1) * f; r.x += .075 * jaw ** .8 * 1.1; r.z *= 1 + (.10 * f if z < 0 else 0); 
    if z < -.45 : r.z = -.146 * (.45 + (-z - .45) * (.75 + .25 * f)) 
    return r * k
n, k = 48, 26; vs = [[shell(j / n * 2 * pi, -1.12 + i / k * (1.12 + pi / 2 - .02)) for j in range(n)] for i in range(k + 1)]; o = surf(vs, sh, H, 'shell', closed_u=True, th=.006, sub=1); R.append(o)
def patch(a0, a1, p0, p1, kk, m, name, bow=0.):
    g = []
    for i in range(9):
        p = p0 + (p1 - p0) * i / 8; g.append([shell(a0 + (a1 - a0) * j / 16, p + bow * (1 - (j / 8 - 1) ** 2), kk) for j in range(17)])
    q = surf(g, m, H, name, th=.003, sub=1); R.append(q); return q
patch(-1.22, 1.22, -.24, .40, 1.028, vis, 'visor', .02); patch(-1.30, 1.30, .37, .46, 1.034, bk, 'trimtop', .02); patch(-1.30, 1.30, -.32, -.22, 1.034, bk, 'trimbot', .02)
for s in (-1, 1):
    a = shell(s * 1.36, .12, 1.03); R.append(lathe([(0, 0), (.024, 0), (.022, .008), (0, .010)], bk, H, 'Y', tuple(a), seg=32, scale=(1, s, 1)))
    patch(s * 1.55, s * 2.6, .25, .42, 1.012, acc, 'stripe'); patch(s * .10, s * .42, -.62, -.48, 1.03, bk, 'vent')
R.append(surf([[(x, y * w, z - .018 * y * y * (1 + x * 2)) for y in (-1, -.8, -.4, 0, .4, .8, 1)] for x, w, z in ((.055, .108, .135), (.11, .104, .128), (.17, .092, .118), (.225, .074, .104), (.245, .06, .097))], sh, H, 'peak', th=.0045))
# jacket details: collar, zip, chest/shoulder panels handled in the material by position
keep = set(R) | {c for r in R for c in r.children_recursive}
root = empty('rider')
for r in R:
    if r.parent is None: r.parent = root
for o in list(bpy.data.objects):
    if o not in keep and o is not root: bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type == 'MESH': o.vertex_groups.clear()
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/real440/render/rider.blend', compress=True)
print('saved', len(bpy.data.objects))
