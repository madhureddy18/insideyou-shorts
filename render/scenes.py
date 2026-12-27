"""Every shot of 'Himalayan 440 — Part 1'. python3 scenes.py SHOT f0 f1 outdir [scale samples] (frames are film frames at 24 fps)"""
import sys, os
from bike import *
from env import *
import numpy as np
FPS = 24
def add_rider(parent):
    with bpy.data.libraries.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rider.blend')) as (a, b): b.objects = a.objects
    for o in b.objects: link(o)
    r = [o for o in b.objects if o.parent is None and o.type == 'EMPTY' and o.name.startswith('rider') and len(o.children) > 3][0]; r.parent = parent
    for o in bpy.data.objects:
        if o.name.startswith('bike_stand'): o.rotation_euler = (0, 0, 0); [setattr(c, 'hide_render', True) for c in o.children]
    return r
def hh(t, k=1.):                                                  # hand-held drift (metres / radians, small)
    return V((math.sin(t * 1.7 + 1) * .5 + math.sin(t * 3.9) * .25, math.sin(t * 1.3 + 4) * .5 + math.sin(t * 4.7 + 2) * .2, math.sin(t * 2.1 + 2) * .5 + math.sin(t * 5.3 + 1) * .2)) * .01 * k
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def keycam(c, f, pos, look, focus=None, roll=0., lens=None, fstop=None):
    aim(c, pos, look, focus, roll); keyall(c, f, ('location', 'rotation_quaternion')); c.data.dof.keyframe_insert('focus_distance', frame=f)
    if lens: c.data.lens = lens; c.data.keyframe_insert('lens', frame=f)
SHOTS = {}
def shot(name, t0, t1):
    def d(fn): SHOTS[name] = (round(t0 * FPS), round(t1 * FPS), fn); return fn
    return d
def mountains(sky='kloofendal_48d_partly_cloudy_puresky', skyrot=0., sun=1., rot=0., rocks=True, haze=26000., hz=1., hazecol='#a9bfd8', snowy=.5, x0=-60, x1=130, **k):
    hdri(sky, '4k', sun, rot=skyrot); near(x0, x1, snowy); far(rot=rot, haze=haze, hz=hz, hazecol=hazecol, **k)
    if rocks:
        if rocks != 'edge': scatter(['namaqualand_boulder_02', 'namaqualand_boulder_03', 'namaqualand_boulder_05', 'rock_07', 'rock_09'], 150, x0, x1, (3.6, 18), (.35, 2.2), 1); scatter(['namaqualand_boulder_02', 'namaqualand_boulder_04', 'rock_09'], 150, x0, x1, (-14, -3.5), (.25, 1.3), 2)
        scatter(['rock_07', 'rock_09'], 240, x0, x1, (-3.1, -2.3), (.04, .16), 5, sink=.1)
    kerbs(x0, x1)

# ================================================================== the pass
@shot('s01', 0, 3.3)
def s01(f0, f1):
    mountains(rot=-1.1); B, P = build(); add_rider(B); pos = ride(B, P, f0, f1, 0, 11.5, rough=1.6); c = camera(32, 4.)
    for f in range(f0 - 1, f1 + 2):
        p, a, s = pos[f]; u = (f - f0) / (f1 - f0); fw = V((math.cos(a), math.sin(a), GR)); rt = V((math.sin(a), -math.cos(a), 0)); q = p + fw * (1.55 - .55 * u) + rt * (1.35 + .25 * u) + V((0, 0, .34 + .10 * u)) + hh(f / 24, 1.6); keycam(c, f, q, p + fw * (.35 - .1 * u) + V((0, 0, .62 + .12 * u)), p + fw * .70 + rt * .1 + V((0, 0, .5)), .03)
@shot('s02', 3.3, 8.55)
def s02(f0, f1):
    mountains(rot=-1.1); B, P = build(); add_rider(B); pos = ride(B, P, f0, f1, 14, 12.5); c = camera(36, 5.6)
    for f in range(f0 - 1, f1 + 2):
        p, a, s = pos[f]; u = ease((f - f0) / (f1 - f0)); x, y, a2 = at(s - 9 - 6 * u); g = V((x, y, road_z(x))); lt = V((-math.sin(a2), math.cos(a2), 0)); q = g + lt * (3.2 + 6.4 * u) + V((0, 0, 2.6 + 6.0 * u)) + hh(f / 24, 2.5); fw = V((math.cos(a), math.sin(a), 0)); rt = V((math.sin(a), -math.cos(a), 0)); keycam(c, f, q, p + fw * (2.5 + 3.5 * u) + rt * (.3 + .4 * u) + V((0, 0, 2.6 + 1.4 * u)), p + V((0, 0, 1)))

@shot('s03', 8.55, 10.75)
def s03(f0, f1):
    mountains(rot=-1.1, skyrot=2.2, x0=-30, x1=90, rocks='edge'); B, P = build(); x, y, a = at(6); B.location = (x, y - .9, road_z(x) - .008); B.rotation_euler = (math.radians(-0), -math.atan(GR), a + .10); B.rotation_euler.x = math.radians(-7); P['steer'].rotation_euler = (0, 0, .0); c = camera(48, 2.8); p = V((x, y - .9, road_z(x))); fw = V((math.cos(a + .1), math.sin(a + .1), GR)); rt = V((math.sin(a + .1), -math.cos(a + .1), 0))
    for f in range(f0 - 1, f1 + 2):
        u = (f - f0) / (f1 - f0); q = p + fw * (3.3 - .45 * u) + rt * (2.15 - .1 * u) + V((0, 0, .62 + .10 * u)) + hh(f / 24, .8); keycam(c, f, q, p + fw * .10 + V((0, 0, .72)), p + fw * .45 + rt * .1 + V((0, 0, .75)))
@shot('s04', 10.75, 12.3)
def s04(f0, f1):
    mountains(rot=-1.1, skyrot=2.2, x0=-30, x1=60, rocks=False); B, P = build(); x, y, a = at(6); B.location = (x, y - .9, road_z(x)); B.rotation_euler = (0, -math.atan(GR), a); p = V((x, y - .9, road_z(x))); fw = V((math.cos(a), math.sin(a), GR)); rt = V((math.sin(a), -math.cos(a), 0)); c = camera(62, 3.2)
    for f in range(f0 - 1, f1 + 2):
        u = (f - f0) / (f1 - f0); l = p + fw * (.02 + .16 * u) + V((0, 0, .56 + .24 * u)); keycam(c, f, l + rt * (1.75 - .1 * u) + fw * (.75 + .1 * u) + V((0, 0, .16)) + hh(f / 24, .3), l, l + rt * .15)

# ================================================================== Earth
@shot('s05', 12.3, 21.8)
def s05(f0, f1):
    import lib
    def T(url, n): return bpy.data.images.load(lib._get(url, f'{CACHE}/earth/{n}'))
    s = N('earth'); tc = s.add('ShaderNodeTexCoord'); day = s.add('ShaderNodeTexImage'); day.image = T('https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/july/world.topo.bathy.200407.3x21600x10800.jpg', 'day21k.jpg'); s.ln(tc.outputs['UV'], day.inputs[0]); hsv = s.add('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = 1.05; hsv.inputs['Value'].default_value = 1.15; s.ln(day.outputs[0], hsv.inputs['Color']); s.ln(hsv.outputs[0], s.b.inputs['Base Color'])
    sp = s.add('ShaderNodeSeparateColor'); s.ln(day.outputs[0], sp.inputs[0]); m = s.add('ShaderNodeMath', operation='SUBTRACT'); s.ln(sp.outputs[2], m.inputs[0]); s.ln(sp.outputs[0], m.inputs[1]); r = s.add('ShaderNodeMapRange'); r.inputs[1].default_value = .02; r.inputs[2].default_value = .07; r.inputs[3].default_value = .85; r.inputs[4].default_value = .38; s.ln(m.outputs[0], r.inputs[0]); s.ln(r.outputs[0], s.b.inputs['Roughness']); bw = s.add('ShaderNodeRGBToBW'); s.ln(day.outputs[0], bw.inputs[0]); bp = s.add('ShaderNodeBump', i_Strength=.25, i_Distance=.004); s.ln(bw.outputs[0], bp.inputs['Height']); s.ln(bp.outputs[0], s.b.inputs['Normal'])
    def globe(R, m, n=256):
        vs, uv, fs = [], [], []
        for j in range(n // 2 + 1):
            la = pi / 2 - j / (n // 2) * pi
            for i in range(n + 1): lo = -pi + i / n * 2 * pi; vs.append((R * math.cos(la) * math.cos(lo), R * math.cos(la) * math.sin(lo), R * math.sin(la))); uv.append((i / n, 1 - j / (n // 2)))
        for j in range(n // 2):
            for i in range(n): a = j * (n + 1) + i; fs.append((a, a + n + 1, a + n + 2, a + 1))
        me = bpy.data.meshes.new('g'); me.from_pydata(vs, [], fs); l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', [c for f in fs for k in f for c in uv[k]]); me.materials.append(m); me.shade_smooth(); return link(bpy.data.objects.new('globe', me))
    globe(1., s.m)
    k = N('clouds'); tc = k.add('ShaderNodeTexCoord'); im = k.add('ShaderNodeTexImage'); im.image = T('https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg', 'clouds8k.jpg'); im.image.colorspace_settings.name = 'Non-Color'; k.ln(tc.outputs['UV'], im.inputs[0]); k.set(Base_Color=(1, 1, 1), Roughness=.9); tr = k.add('ShaderNodeBsdfTransparent'); mx = k.add('ShaderNodeMixShader'); ga = k.add('ShaderNodeMath', operation='POWER'); ga.inputs[1].default_value = 1.35; k.ln(im.outputs[0], ga.inputs[0]); k2 = k.add('ShaderNodeMath', operation='MULTIPLY'); k2.inputs[1].default_value = .62; k.ln(ga.outputs[0], k2.inputs[0]); k.ln(k2.outputs[0], mx.inputs[0]); k.ln(tr.outputs[0], mx.inputs[1]); k.ln(k.b.outputs[0], mx.inputs[2]); k.ln(mx.outputs[0], k.out.inputs[0]); cl = globe(1.0032, k.m)
    # atmosphere: a rim that glows only where the sun lights it
    q = N('atmo'); lw = q.add('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; geo = q.add('ShaderNodeNewGeometry'); sun = V((math.cos(math.radians(22)) * math.cos(math.radians(38)), math.cos(math.radians(22)) * math.sin(math.radians(38)), math.sin(math.radians(22)))); dt = q.add('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.ln(geo.outputs['Normal'], dt.inputs[0]); dt.inputs[1].default_value = sun; dr = q.add('ShaderNodeMapRange'); dr.inputs[1].default_value = -.25; dr.inputs[2].default_value = .5; q.ln(dt.outputs['Value'], dr.inputs[0]); cr = q.add('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .0; e[0].color = (0, 0, 0, 1); e[1].position = 1.; e[1].color = (0, 0, 0, 1)
    for ps, vv in ((.55, .06), (.80, .55), (.90, 1.), (.965, .25)): n_ = e.new(ps); n_.color = (vv, vv, vv, 1)
    q.ln(lw.outputs['Facing'], cr.inputs[0]); mu = q.add('ShaderNodeMath', operation='MULTIPLY'); q.ln(cr.outputs[0], mu.inputs[0]); q.ln(dr.outputs[0], mu.inputs[1]); em = q.add('ShaderNodeEmission'); em.inputs[0].default_value = (.16, .42, 1., 1); mu2 = q.add('ShaderNodeMath', operation='MULTIPLY'); mu2.inputs[1].default_value = 1.6; q.ln(mu.outputs[0], mu2.inputs[0]); q.ln(mu2.outputs[0], em.inputs[1]); tr = q.add('ShaderNodeBsdfTransparent'); ad = q.add('ShaderNodeAddShader'); q.ln(em.outputs[0], ad.inputs[0]); q.ln(tr.outputs[0], ad.inputs[1]); q.ln(ad.outputs[0], q.out.inputs[0]); globe(1.022, q.m)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.6; l.angle = .009; l.color = (1, .97, .92); o = link(bpy.data.objects.new('sun', l)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-sun).to_track_quat('-Z', 'Y')
    w = bpy.data.worlds.new('sp'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.0006, .0008, .0015, 1); rnd = random.Random(7); st = emis('star', '#dfe8ff', 5.); vs, fs = [], []
    for i in range(900):
        d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); r = .035 * rnd.random() ** 3 + .010; u = d.orthogonal().normalized(); v2 = d.cross(u); b = len(vs); vs += [d * 60 + u * r * math.cos(a) + v2 * r * math.sin(a) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]; fs.append(tuple(range(b, b + 6)))
    meshobj('stars', vs, fs, st, None, 0)
    def P_(la, lo, r=1.): la, lo = math.radians(la), math.radians(lo); return V((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))
    A, C = P_(52.49, -1.12), P_(13.05, 80.2); ang = math.acos(A.dot(C)); sl = lambda t: (A * math.sin((1 - t) * ang) + C * math.sin(t * ang)) / math.sin(ang)
    arc = tube([sl(i / 80) * (1.004 + .115 * math.sin(pi * i / 80)) for i in range(81)], .0021, emis('arc', '#ffb24a', 9.), curve=False, name='arc'); arc.data.bevel_factor_mapping_end = 'SPLINE'
    tA, tB = round(17.0 * 24), round(19.9 * 24)
    def pin(p, f):
        g = empty('pin'); g.location = p; g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = p.to_track_quat('Z', 'Y'); lathe([(0, 0), (.0042, 0), (.0042, .0012), (0, .0012)], emis('pinc', '#ffd9a0', 14.), g, 'Z', seg=32); lathe([(.0105, .0004), (.0120, .0004), (.0120, .0012), (.0105, .0012)], emis('pinr', '#ffb24a', 8.), g, 'Z', seg=48)
        for k_, v_ in ((f - 1, .001), (f + 5, 1.35), (f + 9, 1.)): g.scale = (v_,) * 3; g.keyframe_insert('scale', frame=k_)
        return g
    pin(A * 1.0005, round(13.0 * 24)); pin(C * 1.0005, tB - 2); c = camera(50, 8); c.data.dof.use_dof = False; c.data.clip_start = .01
    for f in range(f0 - 1, f1 + 2):
        t = f / 24; a = ease((t - 12.0) / 2.6); b = ease((t - 16.7) / 3.7); arc.data.bevel_factor_end = max(.0001, ease((f - tA) / (tB - tA))); arc.data.keyframe_insert('bevel_factor_end', frame=f)
        n = sl(b); alt = 3.4 - 2.55 * a + (.95 * math.sin(pi * b)) - .03 * (t - 14) * (1 - b) - .035 * max(0, t - 20); up = V((0, 0, 1)); east = up.cross(n).normalized(); north = n.cross(east); tilt = .30 + .16 * b; pos = n * (1 + alt * .86) - north * (alt * tilt); aim(c, pos, n * (1. - .02) + north * .02); keyall(c, f, ('location', 'rotation_quaternion')); cl.rotation_euler = (0, 0, .0022 * (t - 12)); cl.keyframe_insert('rotation_euler', frame=f)
    sc = bpy.context.scene; sc['expo'] = .1; sc['bounce'] = 1; return dict(track={'england': A, 'chennai': C})

# ================================================================== indoors
def room(h, res='4k', strength=1., rot=0., floor='concrete_floor_01', fs=.5, size=9, tint=None, cam=None):
    hdri(h, res, strength, rot=rot, cam_strength=cam); return meshobj('floor', [(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)], tex(floor, '2k', fs, tint=tint))
@shot('s07', 21.8, 24.9)
def s07(f0, f1):
    room('small_hangar_01', '4k', .75, rot=.4, size=30, floor='concrete_floor', fs=.35); sc = bpy.context.scene; full, part = bpy.data.collections.new('full'), bpy.data.collections.new('part')
    for col, off, strip in ((full, 0, ()), (part, 0, ('tank', 'seat', 'tail', 'cockpit', 'exh'))):
        before = set(bpy.data.objects); B, P = build(name='b' + col.name, M=mats(0.02)); [bpy.data.objects.remove(o, do_unlink=True) for g in strip for o in list(P[g].children_recursive)]
        for o in set(bpy.data.objects) - before: sc.collection.objects.unlink(o); col.objects.link(o)
    pal = mat('stand', '#c99a1c', .45, coat=.3, dust=.25, bump=.1); rail = mat('rail', '#5a5f64', .4, .9, dust=.2)
    for i in range(9):
        x = -4.2 + i * 2.15; e = bpy.data.objects.new('i', None); link(e); e.instance_type = 'COLLECTION'; e.instance_collection = full if i % 9 > 3 else part; e.location = (x, 0, .34); box((1.7, .50, .05), pal, None, (x, 0, .315), bev=.01); box((.12, .30, .27), pal, None, (x + .5, 0, .16), bev=.01); box((.12, .30, .27), pal, None, (x - .5, 0, .16), bev=.01)
        if i % 2 == 0: e = bpy.data.objects.new('i', None); link(e); e.instance_type = 'COLLECTION'; e.instance_collection = full; e.location = (x + .6, 3.6, .02); e.rotation_euler = (0, 0, .25)
    for y in (-.33, .33): box((26, .06, .06), rail, None, (4, y, .03), bev=.01)
    for x, y, r_ in ((-2.6, 2.0, .2), (2.9, 1.9, -.4), (7.4, 2.1, .1)): model('industrial_storage_cart', '1k', (x, y, 0), (0, 0, r_))
    for x in (-3, 1.2, 5.4, 9.6): model('steel_frame_shelves_01', '1k', (x, 5.6, 0)); model('hanging_industrial_lamp', '1k', (x, .2, 3.6)); area((x, .2, 3.3), (x, 0, 0), .5, 90, (1, .93, .82))
    model('metal_tool_chest', '1k', (.6, 2.2, 0), (0, 0, .1)); model('overhead_crane', '1k', (3, 1.5, 3.6)) if False else None; c = camera(40, 2.8)
    for f in range(f0 - 1, f1 + 2): u = (f - f0) / (f1 - f0); x = -2.5 + 2.6 * u; keycam(c, f, V((x, -3.05, 1.12)) + hh(f / 24, .6), V((x + 1.75, .0, 1.02)), V((x + 1.2, -.3, .9)))
def desk(k0, k1):
    """drafting desk: paper with the pencil sketch drawing itself between frames k0 and k1"""
    top = .78; box((2.2, 1.1, .045), tex('wood_table_001', '2k', 1.2), None, (0, 0, top - .0225), bev=.004); g = empty('sheet', (0, 0, top + .0008)); g.rotation_euler = (0, 0, .04); W_, H_ = .50, .36
    o = surf([[(x * W_, y * H_, .0002 + .010 * max(0, abs(x) - .40) ** 2 * 10 * (1 if x > 0 else .4)) for x in [-.5 + i / 24 for i in range(25)]] for y in [-.5 + j / 12 for j in range(13)]], None, g, 'paper', sub=1); s = N('paperm'); s.set(Roughness=.9); o.data.materials.append(s.m)
    tc = s.add('ShaderNodeTexCoord'); mp = s.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / .46, 1 / (.46 * .7), 1); mp.inputs['Location'].default_value = (.5, .5, 0); s.ln(tc.outputs['Object'], mp.inputs[0]); im = s.add('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sketch.png')); im.extension = 'EXTEND'; im.interpolation = 'Cubic'; s.ln(mp.outputs[0], im.inputs[0]); iv = s.add('ShaderNodeMath', operation='SUBTRACT'); iv.inputs[0].default_value = 1; s.ln(im.outputs[0], iv.inputs[1]); al = s.add('ShaderNodeMath', operation='MULTIPLY'); s.ln(iv.outputs[0], al.inputs[0]); s.ln(im.outputs[1], al.inputs[1])
    # the pencil's progress: strokes appear roughly left to right, in patches
    sp = s.add('ShaderNodeSeparateXYZ'); s.ln(mp.outputs[0], sp.inputs[0]); no = s.add('ShaderNodeTexNoise', i_Scale=26., i_Detail=3., i_Roughness=.6); s.ln(tc.outputs['Object'], no.inputs['Vector']); pr = s.add('ShaderNodeValue'); a = s.add('ShaderNodeMath', operation='MULTIPLY_ADD'); s.ln(no.outputs['Fac'], a.inputs[0]); a.inputs[1].default_value = .55; s.ln(sp.outputs[0], a.inputs[2]); d = s.add('ShaderNodeMath', operation='SUBTRACT'); s.ln(pr.outputs[0], d.inputs[0]); s.ln(a.outputs[0], d.inputs[1]); mr = s.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .05; s.ln(d.outputs[0], mr.inputs[0]); rv = s.add('ShaderNodeMath', operation='MULTIPLY'); s.ln(al.outputs[0], rv.inputs[0]); s.ln(mr.outputs[0], rv.inputs[1])
    pn = s.add('ShaderNodeTexNoise', i_Scale=900., i_Detail=3.); s.ln(tc.outputs['Object'], pn.inputs['Vector']); bp = s.add('ShaderNodeBump', i_Strength=.25, i_Distance=.0003); s.ln(pn.outputs[0], bp.inputs['Height']); s.ln(bp.outputs[0], s.b.inputs['Normal']); mx = s.add('ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*srgb('#e4dccb'), 1); mx.inputs[7].default_value = (*srgb('#17181b'), 1); pw = s.add('ShaderNodeMath', operation='MULTIPLY', use_clamp=True); pw.inputs[1].default_value = 1.5; s.ln(rv.outputs[0], pw.inputs[0]); s.ln(pw.outputs[0], mx.inputs[0]); s.ln(mx.outputs[2], s.b.inputs['Base Color'])
    for f, v in ((k0, .15), (k1, 1.45)): pr.outputs[0].default_value = v; pr.outputs[0].keyframe_insert('default_value', frame=f)
    linear(s.t)
    pe = empty('pencil', (.155, -.205, top + .0040)); pe.rotation_euler = (0, 0, .30); lathe([(0, 0), (.0008, .003), (.0036, .020), (.0036, .165), (.0038, .166), (.0038, .176), (.0034, .177), (.0034, .186), (0, .187)], mat('pencilp', '#1f3f5c', .3, coat=.6), pe, 'X', seg=6, sm=20); lathe([(0, 0), (.0008, .003), (.0037, .0205)], mat('pwood', '#c49a6c', .8), pe, 'X', seg=24)
    ru = empty('ruler', (-.05, .222, top + .0014)); ru.rotation_euler = (0, 0, -.03); box((.32, .030, .0022), mat('steelr', '#b9bcbe', .25, 1., aniso=.6), ru, bev=.0004); tubes([[(-.155 + i * .005, -.0145, .0012), (-.155 + i * .005, -.0145 + (.012 if i % 10 == 0 else .008 if i % 2 == 0 else .005), .0012)] for i in range(63)], .00018, mat('ink', '#111111', .5), ru, res=1); return top
@shot('s08', 24.9, 30.7)
def s08(f0, f1):
    hdri('artist_workshop', '4k', .9, rot=2.4); top = desk(f0 - 10, f1 - 12); model('desk_lamp_arm_01', '1k', (-.42, .34, top), (0, 0, -.9)); model('measuring_tape_01', '1k', (.33, .10, top), (0, 0, .7)); M = mats(0.); area((-1.6, .8, 2.0), (0, 0, top), .8, 62, (1, .94, .84)); area((1.4, -1.2, 1.6), (0, 0, top), .6, 6, (.7, .82, 1.)); import cengine; P = cengine.build(M); P['root'].hide_render = True
    ps = P['piston']; ps.parent = None; ps.location = (.20, .30, top + .0245); ps.rotation_euler = (0, 0, -2.3)
    for o in P['root'].children_recursive: o.hide_render = True
    g = gear(34, .045, .012, M['steel'], None, (-.27, -.215, top + .006), bore=.012, holes=6, axis='Z'); gear(18, .026, .010, M['gold'], None, (-.205, -.250, top + .005), bore=.008, axis='Z'); c = camera(50, 3.2)
    for f in range(f0 - 1, f1 + 2): u = ease((f - f0) / (f1 - f0) * .92 + .04); l = V((.01 - .02 * u, .030 - .025 * u, top)); keycam(c, f, V((.26 - .30 * u, -.86 + .22 * u, top + .62 + .22 * u)) + hh(f / 24, .3), l, V((0, -.01, top)))
    bpy.context.scene['expo'] = .15
@shot('s09', 30.7, 35.45)
def s09(f0, f1):
    room('autoshop_01', '4k', .42, rot=2.6, size=8); B, P = build(M=mats(.05)); [bpy.data.objects.remove(o, do_unlink=True) for g in ('tank', 'seat', 'tail', 'cockpit', 'exh') for o in list(P[g].children_recursive)]; st = mat('lift', '#a02318', .4, coat=.5, dust=.2); box((2.5, .72, .10), st, None, (0, 0, .55), bev=.015); [box((.12, .5, .5), st, None, (x, 0, .25), bev=.02) for x in (-.7, .7)]; B.location = (0, 0, .60); model('portable_welding_cart', '1k', (-1.5, 1.35, 0), (0, 0, .6)); model('metal_tool_chest', '1k', (.9, 1.7, 0), (0, 0, pi)); model('industrial_storage_cart', '1k', (-.5, 2.0, 0), (0, 0, .2)); area((1.8, -2.2, 2.9), (0, 0, 1.1), 1.2, 85, (1, .93, .84)); area((-2.4, 1.6, 2.4), (0, 0, 1.2), .8, 90, (.72, .84, 1.))
    # a weld in progress on the subframe: flickering arc light and a shower of sparks
    wp = V((-.635, -.122, 1.385)); fl = bpy.data.lights.new('arc', 'POINT'); fl.color = (.55, .75, 1.); fl.shadow_soft_size = .012; lo = link(bpy.data.objects.new('arc', fl)); lo.location = wp + V((0, -.03, .02)); core = bpy.data.objects.new('core', lathe([(0, -.007), (.005, -.005), (.007, 0), (.005, .005), (0, .007)], emis('arcc', '#dfeaff', 140.), None, 'Z', seg=16).data); link(core); core.location = wp + V((0, -.012, .004)); [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.startswith('lathe') and x.data == core.data and x is not core]]; rnd = random.Random(5); sm = emis('sparkm', '#ff9a3c', 320.)
    on = lambda t: 0. if (t % 2.3) > 1.75 else 1.
    for f in range(f0 - 1, f1 + 2): t = (f - f0) / 24; e = on(t) * (14 + 18 * rnd.random()); fl.energy = e; fl.keyframe_insert('energy', frame=f); core.scale = (max(.001, on(t) * (.7 + .6 * rnd.random())),) * 3; core.keyframe_insert('scale', frame=f)
    for i in range(330):
        t0 = rnd.uniform(-.4, (f1 - f0) / 24)
        if not on(max(0, t0)): continue
        v = V((rnd.gauss(0, .8), -abs(rnd.gauss(.5, .7)), rnd.uniform(.2, 2.0))); life = rnd.uniform(.25, .7); o = lathe([(0, -.0035), (.0021, 0), (0, .0035)], sm, None, 'Z', seg=6, name='sp'); 
        for j in range(int(life * 24) + 2):
            t = j / 24; p = wp + v * t + V((0, 0, -4.9 * t * t)); f = f0 + t0 * 24 + j
            if p.z < .01: p.z = .01
            o.location = p; o.keyframe_insert('location', frame=f); o.scale = (max(.02, 1 - t / life),) * 3; o.keyframe_insert('scale', frame=f)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f + 1); o.keyframe_insert('scale', frame=f0 + t0 * 24 - 1); linear(o)
    c = camera(40, 2.8)
    for f in range(f0 - 1, f1 + 2): u = (f - f0) / (f1 - f0); a = -2.45 + .50 * u; keycam(c, f, V((3.35 * math.cos(a), 3.35 * math.sin(a), 1.75 - .15 * u)) + hh(f / 24, .7), V((-.06, 0, 1.10)), V((-.35, -.15, 1.15)))
@shot('s10', 35.45, 37.8)
def s10(f0, f1):
    hdri('artist_workshop', '4k', .8, rot=2.4); top = desk(f0 - 60, f1 + 30); area((-1.6, .8, 1.6), (0, 0, top), .5, 44, (1, .92, .8)); c = camera(85, 2.8)
    for f in range(f0 - 1, f1 + 2): u = (f - f0) / (f1 - f0); l = V((-.02 + .09 * u, .0 + .01 * u, top)); keycam(c, f, l + V((.16 - .1 * u, -.42, .30)) + hh(f / 24, .12), l, l)
def studio(clay=True):
    s = N('claystudio'); hdri('studio_small_09', '2k', .16, rot=.6, cam_strength=.0); fl = meshobj('floor', [(-14, -14, 0), (14, -14, 0), (14, 14, 0), (-14, 14, 0)], [(0, 1, 2, 3)], tex('concrete_floor_01', '2k', .5, tint=(.42, .42, .44))); area((-.6, -2.7, 2.9), (0, 0, .6), 1.6, 130, (1, .95, .88), sy=.8); area((2.8, 2.2, 2.2), (0, 0, .7), 1.8, 120, (.68, .80, 1.), sy=.5); area((-3., 1.8, 1.8), (0, 0, .7), 1.2, 90, (1, .86, .70), sy=.5)
@shot('s11', 37.8, 41.9)
def s11(f0, f1):
    studio(); B, P = build(M=mats(clay=True)); pl = lathe([(0, 0), (1.32, 0), (1.35, .02), (1.35, .10), (1.32, .12), (0, .12)], mat('turntable', '#26282b', .45, .3, bump=.1), None, 'Z', seg=128); B.location = (0, 0, .12); t_ = empty('turn'); B.parent = t_; cl = mats(clay=True)['x']; rnd = random.Random(3)
    for i in range(60): a = rnd.uniform(0, 6.3); r = rnd.uniform(.45, 1.2); s_ = rnd.uniform(.006, .022); tube([(r * math.cos(a) + s_ * math.cos(k) * (1 + k * .1), r * math.sin(a) + s_ * math.sin(k) * (1 + k * .1), .126 + k * .0012) for k in [q * .5 for q in range(rnd.randint(5, 12))]], .0022, cl, t_, res=2)
    wd = mat('toolw', '#a8743f', .45, coat=.4); st = mats(clay=False)['steel']
    for i, (x, y, r) in enumerate(((.55, -.62, .4), (.62, -.55, .7), (-.30, -.72, -.2))): e = empty('tool', (x, y, .134), t_); e.rotation_euler = (0, 0, r); lathe([(0, 0), (.007, .004), (.010, .03), (.008, .09), (.0085, .13), (.005, .14), (0, .14)], wd, e, 'X', seg=24); tube([(.13, 0, 0), (.18, 0, 0), (.20, .018, 0), (.225, .018, 0), (.235, 0, 0), (.225, -.018, 0), (.20, -.018, 0), (.18, 0, 0)], .0016, st, e)
    c = camera(50, 3.2)
    for f in range(f0 - 1, f1 + 2): t = (f - f0) / 24; u = (f - f0) / (f1 - f0); t_.rotation_euler = (0, 0, -.62 - .13 * t); t_.keyframe_insert('rotation_euler', frame=f); keycam(c, f, V((.35 - .3 * u, -4.35 + .75 * ease(u), 1.12 - .12 * u)) + hh(f / 24, .35), V((.0, 0, .74)), V((.15, -.35, .74)))
    linear(t_)
@shot('s12', 41.9, 45.0)
def s12(f0, f1):
    studio(); M = mats(clay=True); cm = M['x']; t = cm.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sp.inputs[0]); lx = t.nodes.new('ShaderNodeValue'); d = t.nodes.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; t.links.new(sp.outputs[0], d.inputs[0]); t.links.new(lx.outputs[0], d.inputs[1])
    ab = t.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; t.links.new(d.outputs[0], ab.inputs[0]); ln = t.nodes.new('ShaderNodeMapRange'); ln.inputs[1].default_value = .0015; ln.inputs[2].default_value = .007; ln.inputs[3].default_value = 1; ln.inputs[4].default_value = 0; t.links.new(ab.outputs[0], ln.inputs[0]); wf = t.nodes.new('ShaderNodeWireframe'); wf.inputs[0].default_value = .0011; bh = t.nodes.new('ShaderNodeMath'); bh.operation = 'GREATER_THAN'; bh.inputs[1].default_value = 0; t.links.new(d.outputs[0], bh.inputs[0]); wm = t.nodes.new('ShaderNodeMath'); wm.operation = 'MULTIPLY'; t.links.new(wf.outputs[0], wm.inputs[0]); t.links.new(bh.outputs[0], wm.inputs[1])
    ad = t.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 12.; t.links.new(ln.outputs[0], ad.inputs[0]); w2 = t.nodes.new('ShaderNodeMath'); w2.operation = 'MULTIPLY'; w2.inputs[1].default_value = 1.5; t.links.new(wm.outputs[0], w2.inputs[0]); t.links.new(w2.outputs[0], ad.inputs[2]); b.inputs['Emission Color'].default_value = (.10, .75, 1., 1); t.links.new(ad.outputs[0], b.inputs['Emission Strength'])
    old = b.inputs['Base Color'].links[0].from_socket; dk = t.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; t.links.new(bh.outputs[0], dk.inputs[0]); t.links.new(old, dk.inputs[6]); dk.inputs[7].default_value = (.10, .16, .22, 1); t.links.new(dk.outputs[2], b.inputs['Base Color'])
    B, P = build(M=M); lathe([(0, 0), (1.32, 0), (1.35, .02), (1.35, .10), (1.32, .12), (0, .12)], mat('turntable', '#26282b', .45, .3, bump=.1), None, 'Z', seg=128); B.location = (0, 0, .12)
    c = camera(50, 4.); lt = bpy.data.lights.new('l', 'AREA'); lt.shape = 'RECTANGLE'; lt.size = .01; lt.size_y = 1.6; lt.color = (.1, .75, 1.); lt.energy = 5; lo = link(bpy.data.objects.new('l', lt)); lo.rotation_euler = (0, 0, 0)
    for f in range(f0 - 1, f1 + 2):
        u = (f - f0) / (f1 - f0); x = 1.25 - 2.5 * ease(min(1, u * 1.08)); lx.outputs[0].default_value = x; lx.outputs[0].keyframe_insert('default_value', frame=f); lo.location = (x, 0, 1.75); lo.keyframe_insert('location', frame=f); a = -.98 - .16 * u; keycam(c, f, V((4.1 * math.cos(a), 4.1 * math.sin(a), 1.2)) + hh(f / 24, .3), V((.0, 0, .74)), V((.15, -.25, .74)))
    linear(t); linear(lo)

# ================================================================== the engine
def dark(rim=1., floor=True, h='industrial_workshop_foundry', s=.10, cs=.05, rot=0.):
    hdri(h, '4k', s, rot=rot, cam_strength=cs)
@shot('s13', 45.0, 50.75)
def s13(f0, f1):
    dark(s=.30, cs=.10, rot=3.0); M = mats(.02); e = engine(M, bare=True); e.location = (0, 0, .72); box((1.6, .8, .06), tex('wood_table_001', '2k', 1.2, tint=(.55, .5, .46)), None, (0, 0, .925), bev=.006); fr = mat('stand2', '#1a1b1d', .4, .4); [box((.05, .24, .02), fr, None, (x, 0, .965), bev=.004) for x in (-.12, .10)]
    area((.9, -1.3, 2.1), (.0, 0, 1.25), .7, 78, (1, .93, .82), sy=.35); area((-1.1, .9, 1.7), (0, 0, 1.25), .8, 55, (.60, .78, 1.), sy=.25); area((1.2, .8, 1.3), (0, 0, 1.2), .3, 20, (1, .55, .28), sy=.7); area((-.6, -1.5, 1.15), (0, 0, 1.2), .5, 20, (.9, .95, 1.)); model('adjustable_wrench', '1k', (.38, -.20, .957), (0, 0, .6)); model('ratchet_wrench', '1k', (-.42, -.16, .957), (0, 0, -.5)) ; c = camera(60, 2.8)
    for f in range(f0 - 1, f1 + 2): u = (f - f0) / (f1 - f0); v = ease(u); a = -2.25 + .95 * v; r = 1.75 - .45 * v; keycam(c, f, V((r * math.cos(a) + .02, r * math.sin(a), 1.32 + .10 * v)) + hh(f / 24, .25), V((.01 + .02 * v, 0, 1.20 + .045 * v)), V((.02, -.09, 1.22 + .05 * v)))
    bpy.context.scene['expo'] = .45
def cutaway(f0, f1, th, four, bright=1.):
    import cengine; M = mats(0.); P = cengine.build(M); hdri('studio_small_09', '2k', .2 * bright, rot=.2, cam_strength=.012); area((-.55, -1.1, .75), (0, 0, .12), .55, 8 * bright, (1, .97, .92)); area((.75, -.55, .45), (0, 0, .12), .25, 7 * bright, (1, .80, .60)); area((-.25, .75, .75), (0, 0, .12), .5, 16 * bright, (.55, .76, 1.)); area((.05, -1.0, .10), (0, 0, .05), .5, 2.5 * bright, (.95, .97, 1.)); cr = {}
    for f in range(f0 - 1, f1 + 2): t = th(f); cr[f] = cengine.pose(P, t, f, four(f) if four else t)
    for o in P['root'].children_recursive: linear(o)
    return P, cr, cengine
@shot('s14', 50.75, 58.3)
def s14(f0, f1):
    # slow: down stroke while the voice says "it travels eighty-six"
    def th(f):
        t = f / 24
        if t < 53.0: return -.55 + .55 * ease((t - 50.75) / 2.25)
        if t < 54.6: return pi * ease((t - 53.0) / 1.6)
        return pi + (t - 54.6) * 2.1 + (t - 54.6) ** 2 * .55
    P, cr, ce = cutaway(f0, f1, th, lambda f: th(f) + 2 * pi); c = camera(70, 8.)
    for f in range(f0 - 1, f1 + 2): u = ease((f - f0) / (f1 - f0)); keycam(c, f, V((.16 - .10 * u, -.80 - .28 * u, .235 - .02 * u)), V((.012 * (1 - u), 0, .178 - .055 * u)), V((0, -.01, .16)))
    return dict(track={'boreL': V((-ce.BORE, 0, 0)), 'boreR': V((ce.BORE, 0, 0))}, crown=cr, tdc=ce.TDC)
@shot('s15', 58.3, 62.65)
def s15(f0, f1):
    # intake 58.45–59.9, spark 60.05, bang 60.85: compress, fire, push down 61.0–62.6
    K = [(58.3, 0.), (58.5, .05), (59.75, pi), (60.72, 2 * pi - .04), (60.86, 2 * pi + .03), (61.5, 2.45 * pi), (62.65, 3 * pi)]
    def th(f):
        t = f / 24
        for (a, x), (b, y) in zip(K, K[1:]):
            if t <= b: q = max(0, (t - a) / (b - a)); return x + (y - x) * (q if (a, b) not in ((58.5, 59.75), (59.75, 60.72)) else q * q * (3 - 2 * q) * .6 + q * .4)
        return K[-1][1]
    P, cr, ce = cutaway(f0, f1, th, th, .8); c = camera(85, 5.6); tb, ts = 60.86, 60.05; TD = ce.DECK
    # spark
    sm = emis('sparkc', '#bfe0ff', 260.); sp = tube([(0, .0045, TD + .0085), (.0008, .0035, TD + .0075), (-.0005, .0025, TD + .0068), (.0004, .0015, TD + .0055)], .00045, sm, curve=False); sl = bpy.data.lights.new('sl', 'POINT'); sl.color = (.6, .8, 1.); sl.shadow_soft_size = .002; so = link(bpy.data.objects.new('sl', sl)); so.location = (0, -.004, TD + .004); rnd = random.Random(2)
    # mist: droplets that stream in with the valve open
    mi = mat('drop', '#cfe6f5', .1, var=0, coat=1.); pc = P['port_in']; import numpy as np; dr = lathe([(0, -.0005), (.0004, -.0002), (.0005, .0001), (0, .0006)], mi, None, 'Z', seg=6, name='drop').data
    for i in range(420):
        t0 = rnd.uniform(58.25, 59.75); o = bpy.data.objects.new('d', dr); link(o); y = rnd.uniform(.0, .010); a = rnd.uniform(0, 6.28); rr = rnd.uniform(0, .011); tgt = V((rnd.uniform(-.034, .030), rnd.uniform(.0, .02), 0)); k_ = rnd.uniform(.5, 1.5); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=t0 * 24 - 1); o.scale = (k_,) * 3; o.keyframe_insert('scale', frame=t0 * 24)
        for j in range(26):
            q = j / 25; f = t0 * 24 + q * 17
            if q < .55: idx = (1 - q / .55) * (len(pc) - 1); p = pc[int(idx)] + V((0, y + rr * .2, rr * math.sin(a) * .8)); p.x += rr * math.cos(a) * .3
            else: e = (q - .55) / .45; bot = cr.get(int(f), TD - .05); s0 = V((-.020, y, TD + .010)); p = s0.lerp(V((tgt.x, tgt.y, min(TD, bot + (TD - bot) * rnd.uniform(.2, .8)))), e ** .7)
            o.location = p; o.keyframe_insert('location', frame=f)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=max(f + 2, 60.2 * 24 + rnd.uniform(-8, 8))); linear(o)
    # flame: glowing volume-like body with moving noise, from chamber roof to piston crown
    s = N('flame'); tc = s.add('ShaderNodeNewGeometry'); no = s.add('ShaderNodeTexNoise', noise_dimensions='4D', i_Scale=62., i_Detail=5., i_Roughness=.62, i_Distortion=.9); s.ln(tc.outputs['Position'], no.inputs['Vector']); cr_ = s.add('ShaderNodeValToRGB'); e = cr_.color_ramp.elements; e[0].position = .30; e[0].color = (.25, .012, .0, 1); e[1].position = .74; e[1].color = (1., .80, .42, 1); m_ = e.new(.50); m_.color = (1., .22, .015, 1); s.ln(no.outputs['Fac'], cr_.inputs[0]); em = s.add('ShaderNodeEmission'); s.ln(cr_.outputs[0], em.inputs[0]); tr = s.add('ShaderNodeBsdfTransparent'); mx = s.add('ShaderNodeMixShader'); dn = s.add('ShaderNodeMapRange'); dn.inputs[1].default_value = .32; dn.inputs[2].default_value = .56; s.ln(no.outputs['Fac'], dn.inputs[0]); mu = s.add('ShaderNodeMath', operation='MULTIPLY'); s.ln(dn.outputs[0], mu.inputs[0]); s.ln(mu.outputs[0], mx.inputs[0]); s.ln(tr.outputs[0], mx.inputs[1]); s.ln(em.outputs[0], mx.inputs[2]); s.ln(mx.outputs[0], s.out.inputs[0]); fls = []
    for r in (.0395, .030, .019): o = lathe([(0, 0), (r * .8, 0), (r, .06), (r, .92), (r * .8, 1.), (0, 1.)], s.m, None, 'Z', seg=64, sm=180, name='flame'); fls.append(o)
    fl = bpy.data.lights.new('fl', 'POINT'); fl.color = (1, .48, .16); fl.shadow_soft_size = .02; fo = link(bpy.data.objects.new('fl', fl))
    for f in range(f0 - 1, f1 + 2):
        t = f / 24; on = ts <= t < tb and (int((t - ts) * 24) % 7 < 3); sl.energy = 1.6 * on * rnd.uniform(.6, 1.2); sl.keyframe_insert('energy', frame=f); sp.scale = (1, 1, 1) if on else (0, 0, 0); sp.keyframe_insert('scale', frame=f); q = max(0, t - tb); I = 0 if t < tb else min(1, q / .06) * math.exp(-q * 1.05); no.inputs['W'].default_value = t * 2.4; no.inputs['W'].keyframe_insert('default_value', frame=f); em.inputs[1].default_value = 5.5 * I + .001; em.inputs[1].keyframe_insert('default_value', frame=f); mu.inputs[1].default_value = .75 * min(1, I * 1.6); mu.inputs[1].keyframe_insert('default_value', frame=f); fl.energy = 1.5 * I * rnd.uniform(.85, 1.1); fl.keyframe_insert('energy', frame=f); lo_, hi = cr[f], TD + .012; g = min(1, q / .10)
        for o in fls: o.location = (0, 0, hi - (hi - lo_) * g); o.scale = (1, 1, max(.0001, (hi - lo_) * g)); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        fo.location = (0, -.02, (hi + lo_) / 2); fo.keyframe_insert('location', frame=f); u = ease((t - 58.3) / 4.35); sk = .0025 * math.exp(-q * 7) * (t >= tb); keycam(c, f, V((-.10 + .10 * u + sk * rnd.uniform(-1, 1), -.66 - .06 * u, .275 - .03 * u + sk * rnd.uniform(-1, 1))), V((-.012 + .012 * u, 0, .225 - .025 * u)), V((0, -.005, .22)))
    for o in fls + [fo, sp]: linear(o)
    return dict(tb=tb)
@shot('s16', 62.65, 66.25)
def s16(f0, f1):
    w = lambda f: 3 * pi + (f - f0) / 24 * 9.5; P, cr, ce = cutaway(f0, f1, w, w); M = mats(0.); G = P['root']; ax = P['ax2']; ra = V((-.665, -.092, -.072)); rw = wheel(.325, .125, .216, M, 'rw', .12, -1, sprocket=False); rw.location = ra + V((0, .13, 0)); r1, r2 = .0365, .0905; gear(38, .088, .006, M['steel'], rw, (0, -.13, 0), bore=.045, holes=8, name='sprocket'); lathe([(.02, -.135), (.05, -.135), (.05, -.06), (.02, -.06)], M['black'], rw, 'Y', seg=48); ch = empty('ch')
    c1, c2 = (ax.x, ax.z), (ra.x, ra.z); path = [(c1[0] + r1 * math.cos(t), 0, c1[1] + r1 * math.sin(t)) for t in (1.45, .7, 0, -.7, -1.45)] + [(c2[0] + r2 * math.cos(t), 0, c2[1] + r2 * math.sin(t)) for t in (-1.62, -2.4, -3.14, -3.9, -4.66)]; chain(path, M, ch, y=-.092); r_1, r_2 = P['ratio']
    for f in range(f0 - 1, f1 + 2): rw.rotation_euler = (0, w(f) * r_1 * r_2 * 15 / 38, 0); rw.keyframe_insert('rotation_euler', frame=f)
    linear(rw); area((-.9, -1.3, .8), (-.6, 0, -.05), .5, 22, (1, .95, .88)); area((-1.1, .7, .5), (-.6, 0, -.05), .4, 18, (.6, .8, 1.)); c = camera(50, 5.6)
    for f in range(f0 - 1, f1 + 2): u = ease((f - f0) / (f1 - f0)); keycam(c, f, V((.05 - .50 * u, -.70 - .45 * u, .16 - .02 * u)), V((-.03 - .42 * u, 0, .045 - .075 * u)), V((-.03 - .42 * u, -.04, 0)))
@shot('s17', 66.25, 72.4)
def s17(f0, f1):
    room('autoshop_01', '4k', .05, rot=2.6, size=10, cam=.035); B, P = build(M=mats(.06)); add_rider(B); B.location = (0, 0, .004); [box((.16, .20, .13), mat('chock', '#15161a', .6, bump=.2), None, (FA.x + d, 0, .06), (0, -d * 4.2, 0), .02) for d in (-.27, .27)]; rl = lathe([(0, -.32), (.16, -.32), (.16, .32), (0, .32)], mat('roller', '#8a8d90', .35, 1., bump=.6, bscale=120, var=.3), None, 'Y', (RA.x, 0, -.135), seg=80); box((.9, .9, .03), mat('dynoplate', '#c9a227', .5, .2, dust=.3), None, (RA.x - .62, 0, .006), bev=.004); box((.9, .9, .03), mat('dynoplate', '#c9a227'), None, (RA.x + .62, 0, .006), bev=.004); fl = bpy.data.objects['floor']; strap = mat('strap', '#c7431c', .7); [tubes([[(.30, s * .28, 1.10), (.95, s * .75, .03)]], .011, strap) for s in (-1, 1)]
    area((-1.6, -2.0, 2.0), (0, 0, .7), .9, 60, (1, .90, .76), sy=.3); area((-1.8, 1.8, 1.5), (0, 0, .7), 1.4, 95, (.45, .68, 1.), sy=.25); area((2.2, 1.2, 1.6), (0, 0, .8), .9, 60, (1, .42, .20), sy=.25); area((.2, -2.6, .5), (0, 0, .5), 1.2, 14, (.8, .9, 1.), sy=.3); rnd = random.Random(1); c = camera(40, 2.8)
    for f in range(f0 - 1, f1 + 2):
        t = (f - f0) / 24; v = 7 + 13 * ease(t / 2.4) ; s_ = 7 * t + 13 * max(0, t - 1.2) if False else sum((7 + 13 * ease(k / 24 / 2.4)) / 24 for k in range(max(0, f - f0))); P['rw'].rotation_euler = (0, s_ / .325, 0); P['rw'].keyframe_insert('rotation_euler', frame=f); rl.rotation_euler = (0, -s_ / .16, 0); rl.keyframe_insert('rotation_euler', frame=f); a = .0011 * v / 20; B.location = (a * rnd.uniform(-1, 1), a * rnd.uniform(-1, 1), .004 + a * rnd.uniform(0, 1)); B.keyframe_insert('location', frame=f)
        u = (f - f0) / (f1 - f0); an = -2.52 + .50 * ease(u); r = 2.55 - .25 * u; keycam(c, f, V((r * math.cos(an) - .25, r * math.sin(an), .62 + .22 * u)) + hh(f / 24, .5) + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * .0012 * v / 20, V((-.12 + .10 * u, 0, .70 + .10 * u)), V((-.55 + .3 * u, -.15, .55)))
    linear(P['rw']); linear(rl)

# ================================================================== the storm
def storm(strength=.62, **k):
    mountains(sky='snow_field_2_puresky', sun=strength, rot=-1.1, haze=1500., hazecol='#aab4c0', hz=strength * .95, snowy=.95, rocks='edge', **k)
@shot('s18', 72.4, 79.0)
def s18(f0, f1):
    storm(x0=-40, x1=120); B, P = build(M=mats(.5)); add_rider(B); pos = ride(B, P, f0, f1, 10, 7.6, 3.4, rough=1.5); L = bpy.data.lights.new('h', 'SPOT'); L.energy = 420; L.spot_size = .75; L.spot_blend = .7; L.color = (.92, .96, 1.); L.shadow_soft_size = .04; lo = bpy.data.objects.new('h', L); link(lo, P['steer']); lo.location = (.60, 0, .945); lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = V((1, 0, -.10)).to_track_quat('-Z', 'Y'); c = camera(58, 3.2)
    for f in range(f0 - 1, f1 + 2):
        p, a, s = pos[f]; u = (f - f0) / (f1 - f0); fw = V((math.cos(a), math.sin(a), GR)); rt = V((math.sin(a), -math.cos(a), 0)); keycam(c, f, p + fw * (6.4 - 2.3 * u) + rt * (1.55 - .2 * u) + V((0, 0, .78 + .25 * u)) + hh(f / 24, 2.4), p + V((0, 0, .98)), p + fw * .3 + V((0, 0, .95)))
    bpy.context.scene['expo'] = .65
@shot('s19', 79.0, 82.3)
def s19(f0, f1):
    storm(x0=-10, x1=80); B, P = build(M=mats(.55)); add_rider(B); pos = ride(B, P, f0, f1, 34, 2.6, .0, rough=1.2); c = camera(50, 2.8); p, a, s = pos[f1]; fw = V((math.cos(a), math.sin(a), GR)); rt = V((math.sin(a), -math.cos(a), 0))
    # the wheel slips: extra spin that dies away
    for f in range(f0 - 1, f1 + 2): t = (f - f0) / 24; r = pos[f][2]; P['rw'].rotation_euler = (0, r / .325 + 14 * (1 - math.exp(-t * 1.1)), 0); P['rw'].keyframe_insert('rotation_euler', frame=f); u = ease((f - f0) / (f1 - f0)); q0 = pos[f][0].lerp(p, .35); keycam(c, f, q0 + fw * (.35 + .45 * u) + rt * (2.05 + .2 * u) + V((0, 0, .36 + .14 * u)) + hh(f / 24, .8), q0 - fw * (.62 - .30 * u) + V((0, 0, .47 + .18 * u)), pos[f][0] - fw * .72 + rt * .1 + V((0, 0, .35)))
    linear(P['rw']); bpy.context.scene['expo'] = .65
@shot('s20', 82.3, 89.8)
def s20(f0, f1):
    storm(.34, x0=0, x1=90); B, P = build(M=mats(.55)); add_rider(B); x, y, a = at(40); B.location = (x, y, road_z(x)); B.rotation_euler = (0, -math.atan(GR), a); P['steer'].rotation_euler = (0, 0, 0); p = V((x, y, road_z(x))); fw = V((math.cos(a), math.sin(a), GR)); rt = V((math.sin(a), -math.cos(a), 0)); L = bpy.data.lights.new('h', 'SPOT'); L.spot_size = .85; L.spot_blend = .8; L.color = (.90, .95, 1.); L.shadow_soft_size = .05; lo = bpy.data.objects.new('h', L); link(lo, P['steer']); lo.location = (.62, 0, .945); lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = V((1, 0, -.06)).to_track_quat('-Z', 'Y'); led = mats()['led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; c = camera(60, 2.8)
    def on(t):
        if t < 83.55: return 1.
        if t < 84.3: return (.15, 1., .05, .7, .0, .45, .02, .3, .0)[min(8, int((t - 83.55) * 12))]
        return 0.
    for f in range(f0 - 1, f1 + 2): t = f / 24; k = on(t); L.energy = 1500 * k; L.keyframe_insert('energy', frame=f); led.default_value = 60 * k + .02; led.keyframe_insert('default_value', frame=f); u = (f - f0) / (f1 - f0); keycam(c, f, p + fw * (5.6 + 1.5 * u) + rt * (.75 + .2 * u) + V((0, 0, .80 + .28 * u)) + hh(f / 24, .9), p + V((0, 0, 1.0)), p + fw * .4 + V((0, 0, .95)))
    bpy.context.scene['expo'] = .5

def run(name, a, b, out, scale=1., samples=48, step=1):
    f0, f1, fn = SHOTS[name]; reset(); import lib; lib._M.clear(); info = fn(f0, f1) or {}; s = setup(round(1080 * scale), round(1920 * scale), samples); s.cycles.use_animated_seed = False
    if info.get('track') or info.get('crown'):
        from bpy_extras.object_utils import world_to_camera_view as w2c; import json; tr = {}
        for f in range(f0, f1):
            s.frame_set(f); T = dict(info.get('track', {}))
            if 'crown' in info: T = {'cl': V((-.0405, 0, info['crown'][f])), 'cr': V((.0405, 0, info['crown'][f])), 'top': V((.0405, 0, info['tdc'])), 'bot': V((.0405, 0, info['tdc'] - .086))}
            tr[f] = {k: [round(x, 5) for x in w2c(s, s.camera, v)] for k, v in T.items()}
        os.makedirs(out, exist_ok=True); json.dump(tr, open(f'{out}/{name}_track.json', 'w'))
    ex = s.get('expo'); s.view_settings.exposure = ex if ex is not None else -.3; s.frame_start, s.frame_end = f0, f1; os.makedirs(out, exist_ok=True); import time
    for f in range(a, b, step):
        p = f'{out}/{f:05d}.jpg'
        if os.path.exists(p): continue
        t = time.time(); s.frame_set(f); s.render.filepath = p + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.jpg', p); print('FRAME', name, f, round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    a = sys.argv; f0, f1, _ = SHOTS[a[1]]; k = [f0 + round((f1 - 1 - f0) * float(x[1:])) if x.startswith('%') else int(x) for x in a[2:4]]
    run(a[1], k[0], max(k[1], k[0] + 1), a[4], float(a[5]) if len(a) > 5 else 1., int(a[6]) if len(a) > 6 else 48)
