"""Blender helpers: photoreal materials, tubes, lathes, lofts, plates with holes, Poly Haven loader (CC0)."""
import bpy, bmesh, math, os, json, random, urllib.request
from mathutils import Vector, Matrix, Quaternion, noise
V = Vector
CACHE = os.environ.get('PH_CACHE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache'))
os.makedirs(CACHE, exist_ok=True)
pi = math.pi

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def link(o, parent=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; o.empty_display_size = .05; return link(o, parent)

# ------------------------------------------------------------------ materials
_M = {}
class N:
    """small node-tree helper"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.l = s.t.links
        s.b = s.n['Principled BSDF']; s.out = s.n['Material Output']
    def add(s, kind, **k):
        x = s.n.new(kind)
        for a, v in k.items():
            if a.startswith('i_'):
                x.inputs[a[2:].replace('_', ' ')].default_value = v
            else: setattr(x, a, v)
        return x
    def ln(s, a, b): s.l.new(a, b)
    def set(s, **k):
        for a, v in k.items():
            i = s.b.inputs[a.replace('_', ' ')]
            i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return s
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

def mat(name, col='#888888', rough=.5, metal=0., bump=0., bscale=400., coat=0., dust=0., var=.12, spec=.5, aniso=0., rvar=.25, wear=0., **kw):
    """physically based material: colour/roughness breakup, micro bump, and a dust layer that collects in noise patches"""
    if name in _M: return _M[name]
    s = N(name); c = srgb(col) if isinstance(col, str) else col
    s.set(Roughness=rough, Metallic=metal); s.b.inputs['Specular IOR Level'].default_value = spec
    if aniso: s.b.inputs['Anisotropic'].default_value = aniso
    if coat: s.b.inputs['Coat Weight'].default_value = coat; s.b.inputs['Coat Roughness'].default_value = .06
    tc = s.add('ShaderNodeTexCoord')
    n1 = s.add('ShaderNodeTexNoise', i_Scale=14., i_Detail=6., i_Roughness=.65); s.ln(tc.outputs['Object'], n1.inputs['Vector'])
    # colour variation
    mx = s.add('ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*[x * (1 - var) for x in c], 1); mx.inputs[7].default_value = (*[min(1, x * (1 + var)) for x in c], 1)
    s.ln(n1.outputs['Fac'], mx.inputs[0]); col_out = mx.outputs[2]
    rr = s.add('ShaderNodeMapRange'); rr.inputs[1].default_value = .3; rr.inputs[2].default_value = .7; rr.inputs[3].default_value = rough * (1 - rvar); rr.inputs[4].default_value = min(1, rough * (1 + rvar))
    n2 = s.add('ShaderNodeTexNoise', i_Scale=60., i_Detail=8., i_Roughness=.7); s.ln(tc.outputs['Object'], n2.inputs['Vector']); s.ln(n2.outputs['Fac'], rr.inputs[0]); ro = rr.outputs[0]
    if dust:
        geo = s.add('ShaderNodeNewGeometry'); sep = s.add('ShaderNodeSeparateXYZ'); s.ln(tc.outputs['Object'], sep.inputs[0])
        n3 = s.add('ShaderNodeTexNoise', i_Scale=9., i_Detail=10., i_Roughness=.72); s.ln(geo.outputs['Position'], n3.inputs['Vector'])
        r = s.add('ShaderNodeMapRange'); r.inputs[1].default_value = .62 - dust * .3; r.inputs[2].default_value = .8 - dust * .1; r.inputs[3].default_value = 0; r.inputs[4].default_value = min(.85, dust); s.ln(n3.outputs['Fac'], r.inputs[0])
        d = s.add('ShaderNodeMix', data_type='RGBA'); d.inputs[7].default_value = (*srgb('#8d7c66'), 1); s.ln(r.outputs[0], d.inputs[0]); s.ln(col_out, d.inputs[6]); col_out = d.outputs[2]
        dr = s.add('ShaderNodeMix'); s.ln(r.outputs[0], dr.inputs[0]); s.ln(ro, dr.inputs[2]); dr.inputs[3].default_value = .92; ro = dr.outputs[0]
        if metal:
            dm = s.add('ShaderNodeMix'); s.ln(r.outputs[0], dm.inputs[0]); dm.inputs[2].default_value = metal; dm.inputs[3].default_value = 0; s.ln(dm.outputs[0], s.b.inputs['Metallic'])
    s.ln(col_out, s.b.inputs['Base Color']); s.ln(ro, s.b.inputs['Roughness'])
    if bump:
        nb = s.add('ShaderNodeTexNoise', i_Scale=bscale, i_Detail=4.); s.ln(tc.outputs['Object'], nb.inputs['Vector'])
        bp = s.add('ShaderNodeBump', i_Strength=bump, i_Distance=.001); s.ln(nb.outputs['Fac'], bp.inputs['Height']); s.ln(bp.outputs[0], s.b.inputs['Normal'])
    _M[name] = s.m; return s.m

def leather(name='leather', col='#1b1715'):
    if name in _M: return _M[name]
    s = N(name); s.set(Base_Color=srgb(col), Roughness=.52)
    tc = s.add('ShaderNodeTexCoord'); vo = s.add('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=420.); s.ln(tc.outputs['Object'], vo.inputs['Vector'])
    no = s.add('ShaderNodeTexNoise', i_Scale=30., i_Detail=8.); s.ln(tc.outputs['Object'], no.inputs['Vector'])
    ma = s.add('ShaderNodeMapRange'); ma.inputs[2].default_value = .12; s.ln(vo.outputs[0], ma.inputs[0])
    b = s.add('ShaderNodeBump', i_Strength=.35, i_Distance=.0008); s.ln(ma.outputs[0], b.inputs['Height']); s.ln(b.outputs[0], s.b.inputs['Normal'])
    r = s.add('ShaderNodeMapRange'); r.inputs[3].default_value = .4; r.inputs[4].default_value = .68; s.ln(no.outputs['Fac'], r.inputs[0]); s.ln(r.outputs[0], s.b.inputs['Roughness'])
    _M[name] = s.m; return s.m

def emis(name, col, strength):
    if name in _M: return _M[name]
    s = N(name); s.set(Base_Color=srgb(col), Emission_Color=(*srgb(col), 1), Emission_Strength=strength); _M[name] = s.m; return s.m

def glass(name='glass', col='#ffffff', rough=.02, thin=True, alpha=.25):
    """thin sheet glass/plastic that lets light and shadow rays through"""
    if name in _M: return _M[name]
    s = N(name); g = s.add('ShaderNodeBsdfGlossy', i_Roughness=rough); tr = s.add('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*srgb(col), 1)
    fr = s.add('ShaderNodeFresnel', i_IOR=1.5); mx = s.add('ShaderNodeMixShader'); ad = s.add('ShaderNodeMath', operation='ADD', use_clamp=True); ad.inputs[1].default_value = alpha * .15
    s.ln(fr.outputs[0], ad.inputs[0]); s.ln(ad.outputs[0], mx.inputs[0]); s.ln(tr.outputs[0], mx.inputs[1]); s.ln(g.outputs[0], mx.inputs[2]); s.ln(mx.outputs[0], s.out.inputs[0])
    _M[name] = s.m; return s.m

def cheap_indirect(s, col, shader=None):
    """bounced light sees a flat-colour version of an expensive surface (big speed-up, no visible change)"""
    lp = s.add('ShaderNodeLightPath'); d = s.add('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*srgb(col), 1); mx = s.add('ShaderNodeMixShader'); s.ln(lp.outputs['Is Camera Ray'], mx.inputs[0]); s.ln(d.outputs[0], mx.inputs[1]); s.ln(shader or s.b.outputs[0], mx.inputs[2]); s.ln(mx.outputs[0], s.out.inputs[0])
# ------------------------------------------------------------------ geometry
def smooth(o, ang=40):
    me = o.data; me.shade_smooth()
    if ang < 180:
        me.set_sharp_from_angle(angle=math.radians(ang))
    return o
def meshobj(name, verts, faces, m=None, parent=None, sm=40):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); me.validate()
    o = bpy.data.objects.new(name, me); link(o, parent)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    if sm: smooth(o, sm)
    return o
def catmull(P, n=10, closed=False):
    P = [V(p) for p in P]; out = []; L = len(P)
    for i in range(L if closed else L - 1):
        if closed: a, b, c, d = P[(i - 1) % L], P[i], P[(i + 1) % L], P[(i + 2) % L]
        else: a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, L - 1)]
        for k in range(n):
            t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return out
def tube(P, r, m, parent=None, name='tube', curve=True, closed=False, res=6, radii=None):
    pts = catmull(P, 10, closed) if curve and len(P) > 2 else [V(p) for p in P]
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = closed; sp.use_smooth = True
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        if radii: sp.points[i].radius = radii(i / (len(pts) - 1))
    if m: cu.materials.append(m)
    return link(bpy.data.objects.new(name, cu), parent)
def tubes(segs, r, m, parent=None, name='tubes', res=3):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    for P in segs:
        sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1)
        for i, p in enumerate(P): sp.points[i].co = (*p, 1)
    cu.materials.append(m); return link(bpy.data.objects.new(name, cu), parent)
def lathe(prof, m, parent=None, axis='Y', loc=(0, 0, 0), seg=64, name='lathe', sm=35, rot=None, scale=None):
    """prof = [(radius, height along axis)]"""
    vs, fs = [], []; n = len(prof)
    for i in range(seg):
        a = i / seg * 2 * pi
        for r, h in prof: vs.append((r * math.cos(a), r * math.sin(a), h))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1): fs.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    R = {'Z': Matrix(), 'Y': Matrix.Rotation(-pi / 2, 4, 'X'), 'X': Matrix.Rotation(pi / 2, 4, 'Y')}[axis]; me.transform(R)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc
    if rot: o.rotation_euler = rot
    if scale: o.scale = scale
    if m: me.materials.append(m)
    return smooth(o, sm)
def between(o, a, b):
    """aim an object built along +Z from the origin so that it runs a → b"""
    a, b = V(a), V(b); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); return o
def box(size, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.004, name='box', seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(size) * .45), segments=seg, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; o.rotation_euler = rot
    if m: me.materials.append(m)
    return smooth(o, 35)
def circ(r, n=48, c=(0, 0), a0=0): return [(c[0] + r * math.cos(a0 + i / n * 2 * pi), c[1] + r * math.sin(a0 + i / n * 2 * pi)) for i in range(n)]
def rrect(w, h, r, n=8, c=(0, 0)):
    out = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, pi / 2), (-w / 2 + r, -h / 2 + r, pi), (w / 2 - r, -h / 2 + r, 1.5 * pi)):
        for i in range(n + 1): out.append((c[0] + cx + r * math.cos(a + i / n * pi / 2), c[1] + cy + r * math.sin(a + i / n * pi / 2)))
    return out
def plate(loops, th, m, parent=None, loc=(0, 0, 0), axis='Y', bev=.0015, name='plate', rot=None):
    """a flat part cut from sheet or cast: outline loops (holes allowed) in the XZ plane (axis Y), thickness th"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(th / 2 - bev, 1e-5); cu.bevel_depth = bev; cu.bevel_resolution = 2
    for L in loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(L) - 1); sp.use_cyclic_u = True
        for i, (x, y) in enumerate(L): sp.points[i].co = (x, y, 0, 1)
    if m: cu.materials.append(m)
    tmp = bpy.data.objects.new(name, cu); link(tmp); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp)
    if axis == 'Y': me.transform(Matrix.Rotation(pi / 2, 4, 'X'))
    elif axis == 'X': me.transform(Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'X'))
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc
    if rot: o.rotation_euler = rot
    return smooth(o, 30)
def surf(grid, m, parent=None, name='surf', th=0., closed_u=False, sub=2, sm=180, cap=False):
    """grid[i][j] control points → subdivided smooth surface; th = sheet thickness"""
    vs = [p for row in grid for p in row]; nu, nv = len(grid), len(grid[0]); fs = []
    for i in range(nu - 1):
        for j in range(nv if closed_u else nv - 1): fs.append((i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j))
    if cap: fs.append(tuple(range(nv))[::-1]); fs.append(tuple((nu - 1) * nv + j for j in range(nv)))
    o = meshobj(name, vs, fs, m, parent, sm)
    if th: md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = th; md.offset = 0
    if sub: md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = sub
    return o
def ring(x, zc, hw, up, dn, nexp=2.4, n=24, pinch=0., yc=0.):
    """superellipse cross-section in the YZ plane"""
    out = []
    for i in range(n):
        a = i / n * 2 * pi; c, s = math.cos(a), math.sin(a)
        y = math.copysign(abs(c) ** (2 / nexp), c) * hw; z = math.copysign(abs(s) ** (2 / nexp), s) * (up if s > 0 else dn)
        if pinch: y *= 1 - pinch * max(0, -z / max(dn, 1e-6)) ** 1.2
        out.append((x, yc + y, zc + z))
    return out
def bolt(loc, m, parent=None, r=.006, axis='Y', sgn=1, h=.005):
    hexa = [(r * math.cos(i * pi / 3), r * math.sin(i * pi / 3)) for i in range(6)]
    o = plate([hexa], h, m, parent, loc, axis, bev=.0008, name='bolt'); return o
def helix(a, b, R, r, turns, m, parent=None, name='spring'):
    n = int(turns * 24); a, b = V(a), V(b); d = b - a; q = d.to_track_quat('Z', 'Y'); L = d.length
    return tube([a + q @ V((R * math.cos(i / 24 * 2 * pi), R * math.sin(i / 24 * 2 * pi), L * i / n)) for i in range(n + 1)], r, m, parent, name, curve=False, res=4)
def gear(teeth, rp, th, m, parent=None, loc=(0, 0, 0), bore=.008, holes=0, axis='Y', mod=None, name='gear'):
    """gear with rounded trapezoid teeth"""
    md = mod or 2 * rp / teeth; ro, ri = rp + md * .95, rp - md * 1.1; L = []
    for i in range(teeth):
        a = i / teeth * 2 * pi; p = 2 * pi / teeth
        for f, rr in ((-.30, ri), (-.235, rp - md * .4), (-.17, rp + md * .3), (-.11, ro), (.11, ro), (.17, rp + md * .3), (.235, rp - md * .4), (.30, ri)): L.append((rr * math.cos(a + f * p), rr * math.sin(a + f * p)))
    loops = [L, circ(bore, 24)]
    for i in range(holes): a = i / holes * 2 * pi; loops.append(circ((ri - bore) * .22, 20, ((ri + bore) / 2 * math.cos(a), (ri + bore) / 2 * math.sin(a))))
    return plate(loops, th, m, parent, loc, axis, bev=.0006, name=name)

# ------------------------------------------------------------------ Poly Haven (CC0)
def _get(url, dst):
    if not os.path.exists(dst) or os.path.getsize(dst) == 0:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        for k in range(5):
            try:
                rq = urllib.request.Request(url, headers={'User-Agent': 'verse-films-render/1.0'}); open(dst + '.p', 'wb').write(urllib.request.urlopen(rq, timeout=90).read()); os.replace(dst + '.p', dst); break
            except Exception as e:
                if k == 4: raise
    return dst
def ph_files(a): return json.load(open(_get(f'https://api.polyhaven.com/files/{a}', f'{CACHE}/{a}/files.json')))
def hdri(a, res='4k', strength=1., rot=0., scene=None, cam_strength=None):
    p = _get(ph_files(a)['hdri'][res]['hdr']['url'], f'{CACHE}/{a}/{a}_{res}.hdr')
    s = scene or bpy.context.scene; w = bpy.data.worlds.new(a); s.world = w; w.use_nodes = True; t = w.node_tree; b = t.nodes['Background']
    e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord')
    t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0]); mp.inputs['Rotation'].default_value = (0, 0, rot); b.inputs[1].default_value = strength
    if cam_strength is not None:
        lp = t.nodes.new('ShaderNodeLightPath'); mx = t.nodes.new('ShaderNodeMix'); mx.inputs[2].default_value = strength; mx.inputs[3].default_value = cam_strength
        t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t.links.new(mx.outputs[0], b.inputs[1])
    return w
def model(a, res='1k', loc=(0, 0, 0), rot=(0, 0, 0), scale=1., parent=None):
    f = ph_files(a)['gltf'][res]['gltf']; base = f'{CACHE}/{a}/{res}'; p = _get(f['url'], f'{base}/{a}.gltf')
    for k, v in f['include'].items(): _get(v['url'], f'{base}/{k}')
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); new = [o for o in bpy.data.objects if o not in before]
    e = empty(a, loc, parent); e.rotation_euler = rot; e.scale = (scale,) * 3
    for o in new:
        if o.parent is None: o.parent = e
    return e
def tex(a, res='2k', scale=1., name=None, bump=1., disp=0., tint=None, coords='Object'):
    """Poly Haven PBR surface"""
    nm = name or a
    if nm in _M: return _M[nm]
    F = ph_files(a); s = N(nm); tc = s.add('ShaderNodeTexCoord'); mp = s.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; s.ln(tc.outputs[coords], mp.inputs[0])
    def im(key, non=True):
        fm = F[key][res]; e = 'jpg' if 'jpg' in fm else 'png'; p = _get(fm[e]['url'], f'{CACHE}/{a}/{key}_{res}.{e}'); i = s.add('ShaderNodeTexImage'); i.image = bpy.data.images.load(p); i.projection = 'BOX'; i.projection_blend = .2
        if non: i.image.colorspace_settings.name = 'Non-Color'
        s.ln(mp.outputs[0], i.inputs[0]); return i
    d = im('Diffuse', False); c = d.outputs[0]
    if tint:
        mx = s.add('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*tint, 1); s.ln(c, mx.inputs[6]); c = mx.outputs[2]
    s.ln(c, s.b.inputs['Base Color'])
    if 'Rough' in F: s.ln(im('Rough').outputs[0], s.b.inputs['Roughness'])
    if 'Displacement' in F and bump:
        h = im('Displacement'); b = s.add('ShaderNodeBump', i_Strength=bump, i_Distance=.02 / max(scale, .01) * .5); s.ln(h.outputs[0], b.inputs['Height']); s.ln(b.outputs[0], s.b.inputs['Normal'])
    _M[nm] = s.m; return s.m

# ------------------------------------------------------------------ camera + render settings
def camera(lens=50, fstop=2.8, sensor=36):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); link(o); bpy.context.scene.camera = o; c.lens = lens; c.sensor_width = sensor; c.sensor_fit = 'VERTICAL'; c.sensor_height = sensor
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 9; c.clip_start = .005; c.clip_end = 200000; o.rotation_mode = 'QUATERNION'; return o
def aim(cam, pos, look, focus=None, roll=0.):
    pos, look = V(pos), V(look); cam.location = pos; q = (look - pos).to_track_quat('-Z', 'Y')
    if roll: q = q @ Quaternion((0, 0, 1), roll)
    if cam.rotation_quaternion.dot(q) < 0: q.negate()
    cam.rotation_quaternion = q; cam.data.dof.focus_distance = (V(focus) - pos).length if focus is not None else (look - pos).length
def keyall(o, f, paths):
    for p in paths: o.keyframe_insert(p, frame=f)
def area(loc, look, size, power, col=(1, 1, 1), sy=None, parent=None):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('area', l); link(o, parent); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (V(look) - V(loc)).to_track_quat('-Z', 'Y'); return o
def setup(w=720, h=1280, samples=64, mb=.5, exposure=0., look='AgX - Medium High Contrast', bounces=5, gi=2):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.adaptive_min_samples = 8; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = bounces; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = gi; c.transmission_bounces = 6; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.fps = 24; s.render.use_persistent_data = True
    s.render.use_motion_blur = mb > 0; s.render.motion_blur_shutter = mb
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96
    return s
