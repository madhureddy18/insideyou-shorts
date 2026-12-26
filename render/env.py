"""High mountain pass: real DEM in the distance, a modelled snow-lined road near the camera."""
import numpy as np
from lib import *
import dem
def _h(ix, iy, s): 
    v = np.sin(ix * 127.1 + iy * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)
def vnoise(x, y, s=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy; fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10); fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    return (_h(ix, iy, s) * (1 - fx) + _h(ix + 1, iy, s) * fx) * (1 - fy) + (_h(ix, iy + 1, s) * (1 - fx) + _h(ix + 1, iy + 1, s) * fx) * fy
def fbm(x, y, o=5, s=0, g=.5, ridge=False):
    a, t, n = 1., 0., 0.
    for i in range(o):
        q = vnoise(x * 2 ** i + i * 17.3, y * 2 ** i - i * 9.1, s + i); q = 1 - abs(2 * q - 1) if ridge else q; t = t + a * q; n += a; a *= g
    return t / n
# ------------------------------------------------------------------ the road path: gentle bends
A1, L1, A2, L2 = 7.5, 34., 2.2, 13.
def path(x): return A1 * np.sin(x / L1) + A2 * np.sin(x / L2 + 1.)
def dpath(x): return A1 / L1 * np.cos(x / L1) + A2 / L2 * np.cos(x / L2 + 1.)
_X = np.linspace(-120, 220, 6801); _S = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_X), np.diff(path(_X))))])
S0 = np.interp(0, _X, _S)
def at(s):
    x = float(np.interp(s + S0, _S, _X)); return x, float(path(x)), math.atan(float(dpath(x)))
GR = .045                                                       # the road climbs
def road_z(x): return x * GR
def height(x, y, detail=True):
    yc = path(x); c = np.cos(np.arctan(dpath(x))); v = (y - yc) * c; n1 = fbm(x * .11, y * .11, 6, 3); n2 = fbm(x * .9, y * .9, 5, 9); n3 = fbm(x * .035, y * .035, 5, 21, ridge=True)
    h = np.zeros_like(x) + .012 * (fbm(x * 1.7, y * 1.7, 4, 5) - .5) - .012 * np.exp(-((np.abs(v) - .75) / .28) ** 2)
    st = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
    wall = (.75 + .9 * fbm(x * .16, y * .1, 4, 31)) * st(2.75 + .35 * n2, 3.35 + .5 * n2, v); up = np.maximum(v - 3.7, 0); h = h + wall + (up * (.62 + .5 * n3) + (n1 - .45) * 3.2 * st(4, 9, v) * 2 + (n2 - .5) * .35 * st(3.4, 4.5, v))
    w = np.maximum(-v - 3.5, 0); berm = (.10 + .28 * n2) * np.exp(-((v + 3.35) / .42) ** 2); h = h + berm - w * (.55 + .45 * n3) + (n1 - .5) * 3. * st(4.5, 10, -v) + (n2 - .5) * .4 * st(3.6, 5, -v)
    return h + road_z(x), v
def attr(me, name, a):
    t = me.attributes.new(name, 'FLOAT', 'POINT'); t.data.foreach_set('value', a.astype(np.float32).ravel())
def gridmesh(name, X, Y, Z, m, attrs={}):
    ny, nx = X.shape; co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); f = np.stack([i, i + 1, i + nx + 1, i + nx], 1).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    for k, a in attrs.items(): attr(me, k, a)
    me.materials.append(m); o = bpy.data.objects.new(name, me); return link(o)
def snow_mix(s, base_col, base_rough, fac, normal=None, tint='#e9eef5'):
    """layer snow over a surface inside material builder s"""
    c = s.add('ShaderNodeMix', data_type='RGBA'); s.ln(fac, c.inputs[0]); s.ln(base_col, c.inputs[6]); c.inputs[7].default_value = (*srgb(tint), 1); s.ln(c.outputs[2], s.b.inputs['Base Color'])
    r = s.add('ShaderNodeMix'); s.ln(fac, r.inputs[0]); s.ln(base_rough, r.inputs[2]); r.inputs[3].default_value = .62; s.ln(r.outputs[0], s.b.inputs['Roughness'])
    return c
def ground_material(snowy=.5, dirt='#6f6456'):
    s = N('ground'); tc = s.add('ShaderNodeTexCoord'); F = {}
    def ph(a, key, scale, non=True, res='2k'):
        f = ph_files(a)[key][res]; e = 'jpg' if 'jpg' in f else 'png'; import lib; p = lib._get(f[e]['url'], f'{CACHE}/{a}/{key}_{res}.{e}'); mp = s.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; s.ln(tc.outputs['Object'], mp.inputs[0]); i = s.add('ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); i.projection = 'BOX'; i.projection_blend = .25
        if non: i.image.colorspace_settings.name = 'Non-Color'
        s.ln(mp.outputs[0], i.inputs[0]); return i.outputs[0]
    at_ = lambda n: s.add('ShaderNodeAttribute', attribute_name=n).outputs['Fac']
    def mix(f, a, b, col=True):
        m = s.add('ShaderNodeMix', data_type='RGBA') if col else s.add('ShaderNodeMix'); s.ln(f, m.inputs[0]); s.ln(a, m.inputs[6 if col else 2]); s.ln(b, m.inputs[7 if col else 3]); return m.outputs[2 if col else 0]
    def ramp(x, a, b, c=0, d=1):
        m = s.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.ln(x, m.inputs[0]); m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = a, b, c, d; return m.outputs[0]
    def mth(op, a, b):
        m = s.add('ShaderNodeMath', operation=op, use_clamp=op == 'ADD'); 
        for k, q in enumerate((a, b)):
            if isinstance(q, (int, float)): m.inputs[k].default_value = q
            else: s.ln(q, m.inputs[k])
        return m.outputs[0]
    hs_ = s.add('ShaderNodeHueSaturation'); hs_.inputs['Saturation'].default_value = .3; hs_.inputs['Value'].default_value = .85; s.ln(ph('rocky_terrain_02', 'Diffuse', .33, False), hs_.inputs['Color']); vv = s.add('ShaderNodeValue'); vv.outputs[0].default_value = .85; rc, rr_, rh = hs_.outputs[0], vv.outputs[0], ph('rocky_terrain_02', 'Displacement', .33); ac, ar, ah = ph('asphalt_02', 'Diffuse', .4, False), ph('asphalt_02', 'Rough', .4), ph('asphalt_02', 'Displacement', .4); gc, gh = ph('gravel_floor_02', 'Diffuse', .5, False), ph('gravel_floor_02', 'Displacement', .5)
    nf = at_('nf'); n2 = s.add('ShaderNodeTexNoise', i_Scale=3.4, i_Detail=5., i_Roughness=.7); s.ln(tc.outputs['Object'], n2.inputs['Vector']); nf2 = n2.outputs['Fac']
    road, sn = at_('road'), at_('snow')
    edge = ramp(mth('ADD', road, mth('MULTIPLY', mth('SUBTRACT', nf2, .5), .9)), .42, .62); dirtmask = ramp(nf, .52, .66)
    ac = mix(mth('MULTIPLY', dirtmask, .55), ac, gc); base = mix(edge, mix(ramp(nf2, .4, .6), rc, gc), ac); rough = mix(edge, rr_, ar, False); hgt = mix(edge, rh, ah, False)
    # wet dark melt patches on the road
    wet = mth('MULTIPLY', ramp(nf, .43, .36), edge); dk = s.add('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); s.ln(wet, dk.inputs[0]); s.ln(base, dk.inputs[6]); dk.inputs[7].default_value = (.38, .38, .4, 1); base = dk.outputs[2]; wr = s.add('ShaderNodeMix'); s.ln(wet, wr.inputs[0]); s.ln(rough, wr.inputs[2]); wr.inputs[3].default_value = .12; rough = wr.outputs[0]
    fac = ramp(mth('ADD', sn, mth('MULTIPLY', mth('SUBTRACT', nf2, .5), .75)), .40, .60)
    snow_mix(s, base, rough, fac)
    sb = s.add('ShaderNodeTexNoise', i_Scale=22., i_Detail=4.); s.ln(tc.outputs['Object'], sb.inputs['Vector']); hh = mix(fac, hgt, mth('MULTIPLY', sb.outputs['Fac'], .55), False); hh = mth('ADD', hh, mth('MULTIPLY', fac, .5)); bp = s.add('ShaderNodeBump', i_Strength=.9, i_Distance=.035); s.ln(hh, bp.inputs['Height']); s.ln(bp.outputs[0], s.b.inputs['Normal'])
    cheap_indirect(s, '#b9bfc6' if snowy > .3 else '#8a8073'); return s.m
def far_material(haze=26000., hazecol='#a9bfd8', snowline=4700.):
    s = N('far'); geo = s.add('ShaderNodeNewGeometry'); a = lambda n: s.add('ShaderNodeAttribute', attribute_name=n).outputs['Fac']; tc = s.add('ShaderNodeTexCoord')
    n = s.add('ShaderNodeTexNoise', i_Scale=.0016, i_Detail=2.); n2 = s.add('ShaderNodeTexNoise', i_Scale=.012, i_Detail=7., i_Roughness=.7); s.ln(tc.outputs['Object'], n2.inputs['Vector'])
    rk = s.add('ShaderNodeValToRGB'); rk.color_ramp.elements[0].color = (*srgb('#4d443b'), 1); rk.color_ramp.elements[1].color = (*srgb('#8f8070'), 1); rk.color_ramp.elements[0].position = .32; rk.color_ramp.elements[1].position = .7; s.ln(n2.outputs['Fac'], rk.inputs[0])
    f = s.add('ShaderNodeMath', operation='ADD'); s.ln(a('snow'), f.inputs[0]); m = s.add('ShaderNodeMath', operation='MULTIPLY_ADD'); s.ln(n2.outputs['Fac'], m.inputs[0]); m.inputs[1].default_value = 1.5; m.inputs[2].default_value = -.75; s.ln(m.outputs[0], f.inputs[1])
    mr = s.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.ln(f.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .38; mr.inputs[2].default_value = .62; rg = s.add('ShaderNodeValue'); rg.outputs[0].default_value = .95; snow_mix(s, rk.outputs[0], rg.outputs[0], mr.outputs[0], tint='#e6ecf4')
    bp = s.add('ShaderNodeBump', i_Strength=.9, i_Distance=28.); s.ln(n2.outputs['Fac'], bp.inputs['Height']); s.ln(bp.outputs[0], s.b.inputs['Normal'])
    # aerial perspective
    cd = s.add('ShaderNodeCameraData'); d = s.add('ShaderNodeMath', operation='DIVIDE'); s.ln(cd.outputs['View Distance'], d.inputs[0]); d.inputs[1].default_value = -haze; e = s.add('ShaderNodeMath', operation='EXPONENT'); s.ln(d.outputs[0], e.inputs[0]); o = s.add('ShaderNodeMath', operation='SUBTRACT'); o.inputs[0].default_value = 1; s.ln(e.outputs[0], o.inputs[1])
    em = s.add('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(hazecol), 1); em.inputs[1].default_value = 1.; s.haze = em; mx = s.add('ShaderNodeMixShader'); s.ln(o.outputs[0], mx.inputs[0]); s.ln(s.b.outputs[0], mx.inputs[1]); s.ln(em.outputs[0], mx.inputs[2]); cheap_indirect(s, '#aeb4bb', mx.outputs[0]); return s.m, em
def far(rot=0., drop=150., lift=0., center=(0, 0), step=2, haze=26000., hazecol='#a9bfd8', hz=1., radius=900., snowline=4750.):
    H, px, cx, cy = dem.load(27.985, 86.815); H = H[::step, ::step]; q = px * step; cx, cy = cx / step + center[0] / q, cy / step - center[1] / q; ny, nx = H.shape; X = (np.arange(nx) - cx) * q; Y = (cy - np.arange(ny)) * q; X, Y = np.meshgrid(X, Y); z0 = float(H[int(cy), int(cx)])
    gy, gx = np.gradient(H, q); sl = np.hypot(gx, gy); from_n = np.clip((-gy) * .0 + 1, 0, 1); sn = np.clip((H - snowline) / 900, 0, 1) * 1.15 - np.clip(sl - .55, 0, 1) * 1.1 + .1 * (gy < 0)
    Xr = X * math.cos(rot) - Y * math.sin(rot); Yr = X * math.sin(rot) + Y * math.cos(rot); D = np.hypot(X, Y); Z = H - z0 + lift - drop * np.exp(-(D / radius) ** 2) - D ** 2 / (2 * 6371000.)
    # extra ridge detail the 60 m grid lacks
    Z = Z + (fbm(X * .004, Y * .004, 5, 51, ridge=True) - .5) * 90 * np.clip(sl * 1.6, .1, 1) * np.clip(D / 1500, 0, 1)
    m, em = far_material(haze, hazecol); em.inputs[1].default_value = hz; o = gridmesh('far', Xr, Yr, Z, m, {'snow': sn}); return o
def near(x0=-60, x1=130, snowy=.5, fine=.11, w=46.):
    xs = np.arange(x0, x1, fine); a = np.concatenate([np.arange(0, 5, .07), 5 + np.cumsum(np.geomspace(.07, 1.1, 90))]); a = a[a < w]; vs = np.concatenate([-a[:0:-1], a]); U, Vv = np.meshgrid(xs, vs); c = np.cos(np.arctan(dpath(U))); Y = path(U) + Vv / c; Z, v = height(U, Y)
    gy = np.gradient(Z, axis=0) / np.gradient(Y, axis=0); gx = np.gradient(Z, axis=1) / fine; sl = np.hypot(gx, gy); st = lambda a_, b_, t: np.clip((t - a_) / (b_ - a_), 0, 1)
    wall = st(2.55, 2.95, v) * (1 - st(6.5, 11, v) * .55); sn = np.maximum(wall * 1.25, st(3.2, 4.4, np.abs(v)) * (snowy + .35 * (fbm(U * .08, Y * .08, 4, 77) - .5) * 2)) - np.clip(sl - .95, 0, 1) * .8 * (v > 4.5) - np.clip(sl - .8, 0, 1) * .7 * (v < -3.6); sn = np.maximum(sn, .43 * np.exp(-((v + 2.7) / .5) ** 2) + .33 * np.exp(-(v / .3) ** 2) * (snowy > .45))
    if snowy > .8:                                                   # storm: snow lies on the road, thinner in the wheel tracks
        tr = np.exp(-((np.abs(v) - .75) / .30) ** 2); sn = np.maximum(sn, .60 + .42 * (fbm(U * .22, Y * .5, 5, 41) - .5) - .24 * tr)
    return gridmesh('near', U, Y, Z, ground_material(snowy), {'road': 1 - st(2.35, 3.0, np.abs(v)), 'snow': sn, 'nf': fbm(U * .55, Y * .55, 6, 88, .6)})
def scatter(ids, n, x0, x1, vr, sc, seed=1, res='1k', sink=.25, snowcap=False):
    rnd = random.Random(seed); src = []
    for a in ids:
        e = model(a, res); ms = [o for o in e.children_recursive if o.type == 'MESH']; src += [(o.data, max(o.dimensions)) for o in ms]
        for o in ms:
            for m in o.data.materials:
                if m and not m.get('cap'):
                    m['cap'] = 1; t = m.node_tree; b = [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'][0]; L = b.inputs['Base Color'].links; sk = L[0].from_socket if L else None; hs = t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .35; hs.inputs['Value'].default_value = .75
                    if sk: t.links.new(sk, hs.inputs['Color'])
                    g = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'], sp.inputs[0]); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.; t.links.new(g.outputs['Position'], nz.inputs['Vector']); ad = t.nodes.new('ShaderNodeMath'); t.links.new(sp.outputs[2], ad.inputs[0]); t.links.new(nz.outputs['Fac'], ad.inputs[1]); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1.22; mr.inputs[2].default_value = 1.34; t.links.new(ad.outputs[0], mr.inputs[0])
                    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(mr.outputs[0], mx.inputs[0]); t.links.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#e9eef5'), 1); t.links.new(mx.outputs[2], b.inputs['Base Color'])
        for o in list(e.children_recursive) + [e]: bpy.data.objects.remove(o)
    for i in range(n):
        x = rnd.uniform(x0, x1); v = rnd.uniform(*vr); y = path(x) + v / math.cos(math.atan(dpath(x))); z = float(height(np.array([x]), np.array([y]))[0][0]); d, big = rnd.choice(src); k = rnd.uniform(*sc) * (rnd.random() ** 1.6 * .8 + .35) / big; o = bpy.data.objects.new('rock', d); link(o); o.location = (x, y, z - sink * k * big * .3); o.rotation_euler = (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), rnd.uniform(0, 6.3)); o.scale = (k,) * 3
def kerbs(x0, x1, step=2.6):
    m = mat('kerbstone', '#cfcabd', .85, bump=.8, bscale=60, var=.3, dust=.5); s = float(np.interp(x0, _X, _S)) - S0; e = float(np.interp(x1, _X, _S)) - S0; rnd = random.Random(4)
    while s < e:
        x, y, a = at(s); nx, ny = math.sin(a), -math.cos(a); o = box((.62 + rnd.uniform(-.1, .1), .30, .42), m, None, (x + nx * 3.05, y + ny * 3.05, road_z(x) + .20 + rnd.uniform(-.05, .03)), (rnd.uniform(-.06, .06), rnd.uniform(-.05, .05), a + rnd.uniform(-.07, .07)), .035, 'kerb'); s += step
def snowfall(box_, n, size, vel, f0, f1, seed=2, name='flakes'):
    """one mesh of flakes, moving as a block (repeats are avoided by making the block tall)"""
    rnd = np.random.default_rng(seed); (ax, bx), (ay, by), (az, bz) = box_; P = np.stack([rnd.uniform(ax, bx, n), rnd.uniform(ay, by, n), rnd.uniform(az, bz, n)], 1); r = size * rnd.uniform(.5, 1.4, n); O = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]); F = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    vs = (P[:, None] + O[None] * r[:, None, None]).reshape(-1, 3); fs = (F[None] + (np.arange(n) * 6)[:, None, None]).reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs.tolist()); me.materials.append(mat('flake', '#f4f7fb', .8, var=0, x=1)); o = bpy.data.objects.new(name, me); link(o)
    for f in (f0, f1): t = (f - f0) / 24; o.location = V(vel) * t; o.keyframe_insert('location', frame=f)
    linear(o); return o
def linear(o):
    ad = o.animation_data
    if not ad or not ad.action: return
    for la in ad.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def ride(B, P, f0, f1, s0, v0, v1=None, rough=1., seed=3, rider=None, lean=1.):
    """key the bike along the road: speed v0→v1 m/s, wheel spin, lean into bends, suspension"""
    s = s0; v1 = v0 if v1 is None else v1; rnd = lambda t, k: math.sin(t * 7.3 * k + seed) * .5 + math.sin(t * 17.1 * k + seed * 2.3) * .3 + math.sin(t * 31. * k + seed * 5.1) * .2; pos = {}
    for f in range(f0 - 1, f1 + 2):
        t = (f - f0) / 24; u = min(1, max(0, (f - f0) / max(1, f1 - f0))); v = v0 + (v1 - v0) * u; x, y, a = at(s); _, _, a2 = at(s + 1.2); k = (a2 - a) / 1.2; ln = -math.atan(v * v * k / 9.81) * lean; amp = rough * min(1, v / 8); bz = .007 * amp * rnd(t, 1.); pt = -math.atan(GR) + .006 * amp * rnd(t + 3, .8)
        B.rotation_mode = 'XYZ'; B.location = (x, y, road_z(x) + bz); B.rotation_euler = (ln + .01 * amp * rnd(t + 9, .5), pt, a); P['fw'].rotation_euler = (0, (s + 100) / .348, 0); P['rw'].rotation_euler = (0, (s + 100) / .325, 0)
        for o in (B, P['fw'], P['rw']): o.keyframe_insert('rotation_euler', frame=f); 
        B.keyframe_insert('location', frame=f); pos[f] = (V((x, y, road_z(x))), a, s); s += v / 24
    for o in (B, P['fw'], P['rw']): linear(o)
    return pos
