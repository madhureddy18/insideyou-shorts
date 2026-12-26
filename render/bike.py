"""An original adventure motorcycle, real scale in metres (our own design, not a copy of any production bike).
Front = +X, left = +Y, ground z = 0. build() returns empties per sub-assembly so the bike can be exploded and assembled."""
from lib import *

FA = V((.735, 0, .348)); RA = V((-.725, 0, .325)); RAKE = math.radians(26)
def fork_x(z): return FA.x - (z - FA.z) * math.tan(RAKE)

def mats(dust=.35, paint='#1f3b3a', clay=False):
    if clay:
        c = N('clay'); c.set(Base_Color=srgb('#9a6a4c'), Roughness=.62); c.b.inputs['Subsurface Weight'].default_value = .08; c.b.inputs['Subsurface Radius'].default_value = (.01, .005, .003)
        tc = c.add('ShaderNodeTexCoord'); mp = c.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (12, 90, 90); c.ln(tc.outputs['Object'], mp.inputs[0])
        a = c.add('ShaderNodeTexNoise', i_Scale=2.2, i_Detail=6.); c.ln(mp.outputs[0], a.inputs['Vector']); b2 = c.add('ShaderNodeTexNoise', i_Scale=38., i_Detail=5.); c.ln(tc.outputs['Object'], b2.inputs['Vector'])
        ad = c.add('ShaderNodeMath', operation='ADD'); c.ln(a.outputs['Fac'], ad.inputs[0]); c.ln(b2.outputs['Fac'], ad.inputs[1]); bp = c.add('ShaderNodeBump', i_Strength=.35, i_Distance=.003); c.ln(ad.outputs[0], bp.inputs['Height']); c.ln(bp.outputs[0], c.b.inputs['Normal'])
        r = c.add('ShaderNodeMix', data_type='RGBA'); r.inputs[6].default_value = (*srgb('#8a5a3e'), 1); r.inputs[7].default_value = (*srgb('#ad7c5b'), 1); c.ln(b2.outputs['Fac'], r.inputs[0]); c.ln(r.outputs[2], c.b.inputs['Base Color'])
        class A(dict):
            clay = c.m
            def __missing__(s, k): return c.m
        return A()
    return dict(
        paint=mat('paint', paint, .3, .35, coat=1., var=.05, dust=dust * .7, bump=.03, bscale=900), accent=mat('accent', '#b9b4a4', .35, .0, coat=.8, var=.04, dust=dust * .7),
        black=mat('powder', '#101113', .5, .0, bump=.12, bscale=1400, dust=dust), plastic=mat('plastic', '#17181a', .62, bump=.25, bscale=900, dust=dust),
        cast=mat('cast', '#7e8286', .46, 1., bump=.35, bscale=700, dust=dust), engine=mat('engine', '#1c1d1f', .5, .5, bump=.3, bscale=800, dust=dust),
        steel=mat('steel', '#c6c9cc', .2, 1., aniso=.5, var=.05, dust=dust * .4), chrome=mat('chrome', '#e8eaec', .07, 1., var=.02), alu=mat('alu', '#b9bcbf', .32, 1., aniso=.4, dust=dust * .5),
        exh=mat('exh', '#6f655c', .32, 1., var=.35, dust=dust * .6), rubber=mat('rubber', '#0e0e0f', .82, bump=.4, bscale=500, dust=min(.9, dust * 1.8), spec=.35),
        tyre=mat('tyre', '#111112', .86, bump=.5, bscale=260, dust=min(.95, dust * 2.0), spec=.3), seat=leather(), gold=mat('gold', '#b08a45', .3, 1., dust=dust * .4), brake=mat('brakeblk', '#15161a', .35, .3, coat=.3, dust=dust * .5),
        zinc=mat('zinc', '#a9a38c', .35, 1.), red=emis('tail', '#ff1a08', 1.2), lens=glass('lens', '#f4f8ff', .03, alpha=1.), amber=mat('amber', '#d9660a', .25, coat=1.), cable=mat('cable', '#0b0b0c', .55), led=emis('led', '#eaf2ff', 6.), reflector=mat('refl', '#dfe3e8', .1, 1.),
        screen=glass('screen', '#b9c4c9', .04, alpha=1.), logo=mat('logo', '#d7d2c2', .4))

def tyre(R, W, rim, M, parent, knob=(46, 4), seed=1):
    """carcass from a real cross-section + moulded tread blocks"""
    hw = W / 2; H = R - rim; prof = []
    for i in range(25):                                           # bead → sidewall → crown → sidewall → bead
        t = i / 24 * 2 - 1; a = t * 1.92; y = hw * math.sin(max(-pi / 2, min(pi / 2, a * .92))) * (1 if abs(t) < .72 else 1 - (abs(t) - .72) * 1.15)
        rr = rim + H * (1 - abs(t) ** 2.7) if abs(t) > .0 else R; prof.append((rr - .008, y))
    c = lathe(prof, M['tyre'], parent, 'Y', seg=96, sm=60, name='carcass')
    # sidewall ribs
    for s in (-1, 1):
        for k in (.42, .5): lathe([(rim + H * k - .0012, s * hw * .99), (rim + H * k, s * hw * 1.012), (rim + H * k + .0012, s * hw * .99)], M['tyre'], parent, 'Y', seg=96)
    n, rows = knob; vs, fs = [], []; rnd = random.Random(seed)
    def block(a, y0, ang, L, Wd, h, skew):
        # local frame on the crown at lateral angle ang
        cr = R - .008 - (abs(y0) / hw) ** 2.7 * H * .72; tilt = math.copysign((abs(y0) / hw) ** 1.6 * .95, y0)
        for zz, k in ((-.004, 1.0), (h * .75, .95), (h, .84)):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                lx = sx * L / 2 * k; ly = sy * Wd / 2 * k + skew * lx
                y = y0 + ly * math.cos(tilt) + zz * math.sin(tilt); r = cr - ly * math.sin(tilt) + zz * math.cos(tilt); t = a + lx / R
                vs.append((r * math.cos(t), y, r * math.sin(t)))
        b = len(vs) - 12
        for l in (0, 4):
            for i in range(4): fs.append((b + l + i, b + l + (i + 1) % 4, b + l + 4 + (i + 1) % 4, b + l + 4 + i))
        fs.append((b + 8, b + 9, b + 10, b + 11))
    for i in range(n):
        a = i / n * 2 * pi; p = 2 * pi / n; Lk = 2 * pi * R / n
        if i % 2 == 0: block(a, hw * .17, 0, Lk * 1.15, W * .25, .0085, .25); block(a + p * .5, -hw * .17, 0, Lk * 1.15, W * .25, .0085, -.25)
        else: block(a, hw * .30, 0, Lk * .55, W * .16, .0085, 0); block(a + p * .5, -hw * .30, 0, Lk * .55, W * .16, .0085, 0)
        for s in (-1, 1): block(a + (p * .5 if s < 0 else 0), s * hw * (.66 if i % 2 else .72), 0, Lk * .62, W * .2, .0095, .15 * s)
    meshobj('tread', vs, fs, M['tyre'], parent, 30)

def wheel(R, W, rimr, M, name, disc_r, side, sprocket=False, spokes=36):
    e = empty(name); tyre(R, W, rimr, M, e, (44 if R > .335 else 40, 4))
    w = W * .36; r0 = rimr + .006
    lathe([(r0 + .006, -w), (r0 + .006, -w + .004), (r0 - .004, -w + .006), (r0 - .016, -w * .45), (r0 - .02, 0), (r0 - .016, w * .45), (r0 - .004, w - .006), (r0 + .006, w - .004), (r0 + .006, w), (r0 - .002, w + .001), (r0 - .012, w - .004), (r0 - .024, w * .5), (r0 - .029, 0), (r0 - .024, -w * .5), (r0 - .012, -w + .004), (r0 - .002, -w - .001), (r0 + .006, -w)], M['black'], e, 'Y', seg=96, sm=50, name='rim')
    # hub
    hw = .045; lathe([(.012, -hw - .028), (.022, -hw - .028), (.022, -hw - .006), (.041, -hw), (.041, -hw + .005), (.027, -hw + .016), (.025, 0), (.027, hw - .016), (.041, hw - .005), (.041, hw), (.022, hw + .006), (.022, hw + .028), (.012, hw + .028)], M['black'], e, 'Y', seg=48, name='hub')
    seg, nip = [], []
    for i in range(spokes):
        s = 1 if i % 2 else -1; a = i / spokes * 2 * pi; cr = 1 if (i // 2) % 2 else -1; ah = a + cr * .95
        p0 = V((.038 * math.cos(ah), s * (hw - .0025), .038 * math.sin(ah))); p1 = V(((r0 - .024) * math.cos(a), s * .006, (r0 - .024) * math.sin(a))); seg.append([p0, p1]); d = (p1 - p0).normalized(); nip.append([p1 - d * .016, p1 + d * .003])
    tubes(seg, .0019, M['steel'], e, 'spokes'); tubes(nip, .0032, M['zinc'], e, 'nipples')
    y = side * (hw + .024); ro, ri = disc_r, disc_r - .034; L = [circ(ro, 96), circ(ri, 96)]
    for i in range(36):
        for k, rr in enumerate((ri + .009, ri + .017, ri + .025)): a = (i + k * .34) / 36 * 2 * pi; L.append(circ(.0027, 10, (rr * math.cos(a), rr * math.sin(a))))
    plate(L, .0045, M['steel'], e, (0, y, 0), bev=.0004, name='disc')
    car = [[((ri + .003 if i % 2 == 0 else .062) * math.cos(a), (ri + .003 if i % 2 == 0 else .062) * math.sin(a)) for i in range(20) for a in [(i // 2 + (i % 2) * .5) / 10 * 2 * pi]], circ(.03, 32)]
    plate(car, .0055, M['black'], e, (0, y, 0), bev=.001, name='carrier')
    for i in range(10): a = i / 10 * 2 * pi; lathe([(0, 0), (.0062, 0), (.0062, .0085), (0, .0085)], M['steel'], e, 'Y', ((ri - .004) * math.cos(a), y - .00425, (ri - .004) * math.sin(a)), seg=16)
    for i in range(6): a = i / 6 * 2 * pi; bolt((.045 * math.cos(a), y + side * .004, .045 * math.sin(a)), M['zinc'], e, .005)
    if sprocket: gear(38, .088, .006, M['steel'], e, (0, -side * (hw + .028), 0), bore=.045, holes=8, name='sprocket')
    v = tube([(r0 - .03, 0, 0), (r0 - .055, .004, .002)], .003, M['black'], e, curve=False)
    return e

def chain(path, M, parent, pitch=.0159, y=0.):
    """roller chain along a closed XZ path"""
    P = catmull(path, 30, True); P.append(P[0]); d = [0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + (b - a).length)
    n = int(d[-1] / pitch) // 2 * 2; pts = []; k = 0
    for i in range(n):
        s = i / n * d[-1]
        while d[k + 1] < s: k += 1
        pts.append(P[k].lerp(P[k + 1], (s - d[k]) / (d[k + 1] - d[k])))
    L = d[-1] / n; r = .0066
    out = [(L / 2 + r * math.cos(a), r * math.sin(a)) for a in [i / 10 * pi - pi / 2 for i in range(11)]] + [(-L / 2 + r * math.cos(a), r * math.sin(a)) for a in [i / 10 * pi + pi / 2 for i in range(11)]]
    pl = plate([out], .0016, M['steel'], parent, bev=.0003, name='lk'); ro = lathe([(0, -.0085), (.0045, -.0085), (.0045, .0085), (0, .0085)], M['zinc'], parent, 'Y', seg=12, name='pin')
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; c = (a + b) / 2; an = -math.atan2(b.z - a.z, b.x - a.x); o = .0072 if i % 2 else .0052
        for s in (-1, 1): q = bpy.data.objects.new('lk', pl.data); link(q, parent); q.location = (c.x, y + s * o, c.z); q.rotation_euler = (0, an, 0)
        q = bpy.data.objects.new('pin', ro.data); link(q, parent); q.location = (a.x, y, a.z)
    bpy.data.objects.remove(pl); bpy.data.objects.remove(ro)

def engine(M, parent=None, bare=False):
    e = empty('engine', parent=parent); K, C, S = M['engine'], M['cast'], M['steel']
    # crankcase: cast body + two side covers
    o = [(-.215, .33), (-.20, .27), (-.10, .245), (.06, .245), (.135, .28), (.16, .36), (.135, .44), (.075, .475), (-.055, .475), (-.10, .45), (-.17, .445), (-.21, .40)]
    body = [(p.x, p.y) for p in catmull([(a, b, 0) for a, b in o], 6, True)]
    plate([body], .17, K, e, bev=.012, name='case'); plate([[(x * .985 - .0005, .355 + (z - .355) * .97) for x, z in body]], .012, C, e, (0, 0, 0), bev=.002, name='seam')
    for s, cx, r in ((-1, .045, .098), (1, .05, .083)):
        y0 = s * .085; pr = [(0, 0), (r + .012, 0), (r + .012, s * .010), (r, s * .016), (r - .002, s * .034), (r - .012, s * .043), (r * .55, s * .046), (r * .5, s * .042), (0, s * .042)]
        lathe(pr, K, e, 'Y', (cx, y0, .36), seg=80, name='cover'); lathe([(r * .47, s * .043), (r * .47, s * .0475), (r * .43, s * .048), (0, s * .048)], C, e, 'Y', (cx, y0, .36), seg=64)
        for i in range(9): a = i / 9 * 2 * pi + .2; bolt((cx + (r + .006) * math.cos(a), y0 + s * .0125, .36 + (r + .006) * math.sin(a)), S, e, .0048)
    out2 = [(p.x, p.y) for p in catmull([(-.205, .30, 0), (-.12, .275, 0), (-.05, .31, 0), (-.05, .40, 0), (-.11, .435, 0), (-.20, .40, 0)], 6, True)]
    plate([out2], .03, K, e, (0, -.10, 0), bev=.007, name='gearcover')
    for x, z in ((-.19, .31), (-.13, .288), (-.075, .31), (-.085, .41), (-.13, .428), (-.188, .39)): bolt((x, -.117, z), S, e, .0045)
    lathe([(0, 0), (.017, 0), (.017, -.008), (.012, -.012), (0, -.012)], C, e, 'Y', (-.02, -.13, .29), seg=6); lathe([(0, 0), (.013, 0), (.013, -.01), (0, -.01)], M['black'], e, 'Y', (.09, -.133, .435), seg=24)
    gear(15, .034, .006, S, e, (-.165, .118, .365), bore=.01, name='frontsprocket')
    # cylinder + head, leaning forward a little
    T = Matrix.Translation((.045, 0, .47)) @ Matrix.Rotation(math.radians(9), 4, 'Y'); g = empty('barrel', parent=e); g.matrix_local = T
    lathe([(0, 0), (.054, 0), (.054, .15), (0, .15)], K, g, 'Z', seg=48)
    for i in range(10):
        w = .152 if i > 1 else .138; plate([rrect(w, w * 1.04, .026)], .0036, K, g, (0, 0, .016 + i * .0135), 'Z', bev=.0012, name='fin')
    for sx in (-1, 1):
        for sy in (-1, 1): lathe([(.0075, 0), (.0075, .155)], C, g, 'Z', (sx * .052, sy * .052, 0), seg=16)
    plate([rrect(.15, .15, .024)], .014, C, g, (0, 0, .158), 'Z', bev=.002)
    for i in range(6): plate([rrect(.164 - i * .004, .158, .03)], .0042, K, g, (0, 0, .172 + i * .0125), 'Z', bev=.0013, name='hfin')
    lathe([(0, .16), (.05, .16), (.05, .245), (0, .245)], K, g, 'Z', seg=40)
    box((.125, .118, .034), K, g, (0, 0, .257), bev=.012, name='rocker'); box((.095, .088, .012), C, g, (0, 0, .277), bev=.005)
    for sx in (-1, 1):
        for sy in (-1, 1): bolt((sx * .05, sy * .047, .276), S, g, .0052, 'Z')
    for i in range(3): box((.09, .004, .004), K, g, (0, -.03 + i * .03, .2835), bev=.0015)
    pl = lathe([(0, 0), (.0065, 0), (.0065, .012), (.0095, .012), (.0095, .02), (.006, .021), (.0055, .045), (.0035, .046), (0, .046)], mat('ceramic', '#e9e6dd', .25), g, 'Z', seg=20); between(pl, (.0, -.066, .20), (.0, -.11, .222))
    cap = lathe([(0, 0), (.0095, 0), (.0095, .03), (.006, .038), (0, .038)], M['rubber'], g, 'Z', seg=20); between(cap, (.0, -.092, .213), (.0, -.13, .232))
    if not bare: tube([(.0, -.125, .23), (-.03, -.13, .26), (-.09, -.08, .30), (-.13, -.03, .33)], .0038, M['cable'], g)
    # oil cooler line, intake boot + throttle body, breather
    tube([(-.05, 0, .66), (-.085, 0, .672), (-.12, 0, .675)], .024, M['rubber'], e); lathe([(.026, -.03), (.03, -.03), (.03, .03), (.026, .03)], C, e, 'X', (-.145, 0, .676), seg=40); box((.035, .06, .04), M['black'], e, (-.145, .045, .68), bev=.006); tube([(-.17, 0, .678), (-.22, 0, .68)], .028, M['rubber'], e, curve=False)
    for x in (-.055, -.115): lathe([(.0265, -.004), (.0282, -.004), (.0282, .004), (.0265, .004)], S, e, 'X', (x, 0, .6735), seg=40)
    if bare: return e
    tube([(-.08, .06, .47), (-.12, .075, .55), (-.15, .06, .62)], .006, M['rubber'], e); tube([(.1, .07, .44), (.17, .09, .50), (.215, .055, .585)], .0055, M['cable'], e); tube([(.12, .06, .42), (.19, .08, .47), (.225, -.05, .60)], .0055, M['cable'], e)
    return e

def build(M=None, name='bike', parent=None):
    if hasattr(M, 'clay'):                                         # one material for every part
        g = globals(); keep = {k: g[k] for k in ('mat', 'emis', 'glass', 'leather')}; g.update({k: (lambda *a, **kw: M.clay) for k in keep})
        try: return _build(M, name, parent)
        finally: g.update(keep)
    return _build(M, name, parent)
def _build(M=None, name='bike', parent=None):
    M = mats() if M is None else M; B = empty(name, parent=parent); P = {}
    def grp(n, par=None): P[n] = empty(name + '_' + n, parent=par or B); return P[n]
    # ---------------------------------------------------------------- frame
    f = grp('frame'); k = M['black']; H0, H1 = V((fork_x(.995) - .034, 0, .985)), V((fork_x(.80) - .034, 0, .80))
    hd = lathe([(.0, 0), (.029, 0), (.029, .012), (.025, .016), (.025, (H0 - H1).length - .016), (.029, (H0 - H1).length - .012), (.029, (H0 - H1).length), (0, (H0 - H1).length)], k, f, 'Z', seg=40); between(hd, H1, H0)
    tube([H1 + V((-.01, 0, .10)), (.27, 0, .845), (.08, 0, .79), (-.10, 0, .765)], .021, k, f, 'backbone'); tube([H1 + V((-.01, 0, .02)), (.335, 0, .62), (.27, 0, .46)], .019, k, f, 'downtube')
    for s in (-1, 1):
        tube([(.27, 0, .46), (.245, s * .05, .38), (.215, s * .085, .255), (.13, s * .10, .222), (-.08, s * .105, .222), (-.20, s * .11, .27), (-.235, s * .112, .40), (-.215, s * .11, .55), (-.13, s * .10, .72), (-.09, s * .05, .765)], .0145, k, f, 'cradle')
        tube([(-.10, s * .045, .765), (-.18, s * .10, .762), (-.45, s * .115, .775), (-.80, s * .105, .80)], .0115, k, f, 'seatrail'); tube([(-.228, s * .112, .50), (-.40, s * .118, .64), (-.62, s * .112, .782)], .0105, k, f, 'stay')
        plate([[(p.x, p.y) for p in catmull([(-.27, .36, 0), (-.19, .33, 0), (-.18, .44, 0), (-.205, .53, 0), (-.25, .50, 0)], 6, True)], circ(.014, 24, (-.232, .425))], .012, k, f, (0, s * .128, 0), bev=.002); lathe([(0, 0), (.016, 0), (.016, s * .012), (.011, s * .015), (0, s * .015)], M['steel'], f, 'Y', (-.232, s * .134, .425), seg=6)
        plate([[(.30, .60), (.35, .74), (.33, .77), (.25, .80), (.27, .74)]], .004, k, f, (0, s * .018, 0), bev=.001)
        # foot peg + bracket
        tube([(-.215, s * .13, .33), (-.21, s * .16, .315)], .009, k, f, curve=False); pg = grp('peg%d' % s, f); box((.048, .10, .013), k, pg, (-.21, s * .215, .312), bev=.003)
        for i in range(6): box((.05, .005, .009), M['steel'], pg, (-.21, s * (.172 + i * .017), .322), bev=.001)
    tubes([[(-.45, -.115, .775), (-.45, .115, .775)], [(-.75, -.107, .797), (-.75, .107, .797)], [(.10, -.10, .222), (.10, .10, .222)]], .01, k, f)
    # skid plate
    surf([[(.265, y, .43), (.25, y, .33), (.205, y, .235), (.12, y, .203), (-.06, y, .20), (-.17, y, .215)] for y in (-.115, -.10, -.05, 0, .05, .10, .115)], M['alu'], f, 'skid', th=.004)
    for s in (-1, 1):
        surf([[(.255, s * .115, .40), (.22, s * .115, .245), (.12, s * .115, .205), (-.15, s * .115, .213)], [(.245, s * .122, .415), (.21, s * .125, .28), (.11, s * .127, .25), (-.13, s * .125, .245)]], M['alu'], f, 'skidside', th=.003)
        for x in (-.10, .02, .14): bolt((x, s * .128, .23), M['steel'], f, .006)
    # ---------------------------------------------------------------- engine
    P['engine'] = engine(M, B)
    # ---------------------------------------------------------------- swingarm, shock, chain
    sw = grp('swing')
    for s in (-1, 1):
        a = [(-.235, s * .095, .425), (-.33, s * .108, .415), (-.52, s * .125, .375), (-.70, s * .128, .328)]
        surf([ring(p[0], p[2], .013, .027 - i * .0035, .027 - i * .0035, 4, 16, yc=p[1]) for i, p in enumerate(a)], k, sw, 'arm', closed_u=True, sub=2, cap=True)
        plate([rrect(.10, .044, .012, c=(-.735, .326)), rrect(.045, .018, .008, c=(-.728, .325))], .014, M['alu'], sw, (0, s * .128, 0), bev=.002); lathe([(0, 0), (.018, 0), (.018, s * .013), (.013, s * .016), (0, s * .016)], M['steel'], sw, 'Y', (RA.x, s * .136, RA.z), seg=6); tube([(-.79, s * .128, .326), (-.765, s * .128, .326)], .004, M['steel'], sw, curve=False)
    tubes([[(-.33, -.10, .415), (-.33, .10, .415)]], .02, k, sw); lathe([(.0, -.13), (.014, -.13), (.014, .13), (0, .13)], M['steel'], sw, 'Y', (RA.x, 0, RA.z), seg=24)
    sh = grp('shock'); a, b = V((-.285, 0, .40)), V((-.17, 0, .735)); d = (b - a).normalized(); helix(a + d * .06, b - d * .07, .034, .0052, 7.5, mat('spring', '#c23a17', .35, coat=.6, dust=.2), sh); tubes([[a, b]], .011, M['chrome'], sh, res=6); tubes([[b - d * .16, b - d * .01]], .023, k, sh, res=8); tubes([[a + d * .045, a + d * .06], [b - d * .075, b - d * .06]], .038, k, sh, res=8)
    rs = tube([(-.21, -.12, .57), (-.21, -.13, .62), (-.22, -.13, .69)], .017, k, sh, curve=False)
    ch = grp('chain'); cy = .118; r1, r2 = .036, .09
    path = [(-.165 + r1 * math.cos(t), 0, .365 + r1 * math.sin(t)) for t in (1.2, .5, -.2, -.9, -1.5)] + [(-.35, 0, .28), (-.55, 0, .238)] + [(RA.x + r2 * math.cos(t), 0, RA.z + r2 * math.sin(t)) for t in (-1.4, -2.2, -3.0, -3.8, -4.6)] + [(-.55, 0, .412), (-.33, 0, .404)]
    chain(path, M, ch, y=cy)
    surf([[(-.30, y, .432), (-.45, y, .435), (-.62, y, .435), (-.76, y, .425)] for y in (cy - .018, cy + .016)] + [[(-.30, cy + .02, .40), (-.45, cy + .02, .405), (-.62, cy + .02, .405), (-.75, cy + .02, .395)]], M['plastic'], ch, 'guard', th=.003)
    # ---------------------------------------------------------------- wheels
    P['rw'] = wheel(.325, .125, .216, M, name + '_rw', .12, -1, sprocket=True); P['rw'].parent = B; P['rw'].location = RA
    st = grp('steer'); st.location = (0, 0, 0)
    P['fw'] = wheel(.348, .092, .267, M, name + '_fw', .15, 1); P['fw'].parent = st; P['fw'].location = FA
    # ---------------------------------------------------------------- forks, brakes, bars
    fk = grp('fork', st)
    def ax(z, y=0, dx=0): return V((fork_x(z) + dx, y, z))
    for s in (-1, 1):
        y = s * .098
        tubes([[ax(.60, y), ax(1.02, y)]], .0205, M['chrome'], fk, res=10); tubes([[ax(.36, y, -.012), ax(.70, y)]], .0275, k, fk, res=10); tubes([[ax(1.015, y), ax(1.03, y)]], .022, M['alu'], fk, res=10)
        # rubber gaiter
        n = 12; pr = []
        for i in range(n * 2 + 1): pr.append((.031 + (.007 if i % 2 else 0), i / (n * 2) * .14))
        gt = lathe(pr, M['rubber'], fk, 'Z', seg=40, sm=80); between(gt, ax(.675, y), ax(.82, y))
        box((.05, .032, .075), k, fk, tuple(FA + V((-.004, s * .098, .004))), (0, -RAKE, 0), bev=.012); lathe([(0, 0), (.015, 0), (.015, s * .012), (.01, s * .016), (0, s * .016)], M['steel'], fk, 'Y', tuple(FA + V((0, s * .112, 0))), seg=6)
    lathe([(0, -.11), (.0095, -.11), (.0095, .11), (0, .11)], M['steel'], fk, 'Y', tuple(FA), seg=24)
    for z, th in ((1.0, .026), (.835, .034)):
        pl = [(p.x, p.y) for p in catmull([(.045, .098, 0), (.0, .135, 0), (-.03, .11, 0), (-.045, .04, 0), (-.05, 0, 0), (-.045, -.04, 0), (-.03, -.11, 0), (0, -.135, 0), (.045, -.098, 0), (.018, -.05, 0), (.012, 0, 0), (.018, .05, 0)], 8, True)]
        plate([pl], th, k, fk, tuple(ax(z, 0, -.004)), 'Z', bev=.004, rot=(0, -RAKE, 0), name='clamp')
        for s in (-1, 1): bolt(tuple(ax(z, s * .128, -.03)), M['steel'], fk, .005, 'X')
    lathe([(0, 0), (.017, 0), (.017, .01), (.008, .013), (0, .013)], M['steel'], fk, 'Z', tuple(ax(1.012, 0, -.036)), seg=6, rot=(0, -RAKE, 0))
    # caliper + hose
    c0 = FA + V((-.118, .069, .075)); cal = grp('caliper', fk)
    plate([[(p.x, p.y) for p in catmull([(-.055, -.03, 0), (.045, -.04, 0), (.058, .0, 0), (.045, .038, 0), (-.045, .04, 0), (-.06, .008, 0)], 6, True)]], .052, M['brake'], cal, tuple(c0), bev=.007, rot=(0, .9, 0))
    for dx, dz in ((-.022, .004), (.022, -.004)): lathe([(0, 0), (.0165, 0), (.0165, .006), (.013, .009), (.006, .006), (0, .006)], M['steel'], cal, 'Y', tuple(c0 + V((dx * .62 + dz, .0265, -dx * .78))), seg=36)
    tube([c0 + V((-.02, .03, .03)), ax(.62, .135), ax(.80, .13, .01), ax(.93, .10, .045), ax(1.06, .10, .02), (.39, -.18, 1.13)], .0036, M['cable'], fk)
    # handlebar
    bz = 1.045; hb = grp('bar', st); ptsb = [(.325, -.43, 1.155), (.345, -.34, 1.165), (.372, -.22, 1.165), (.392, -.12, 1.095), (.394, -.05, 1.078), (.394, .05, 1.078), (.392, .12, 1.095), (.372, .22, 1.165), (.345, .34, 1.165), (.325, .43, 1.155)]
    tube(ptsb, .0125, k, hb, 'bar', res=8); tube([(.379, -.17, 1.14), (.379, .17, 1.14)], .0055, k, hb, curve=False)
    for s in (-1, 1):
        box((.034, .024, .045), k, hb, (.394, s * .05, 1.052), bev=.005)
        for sx in (-1, 1): bolt((.394 + sx * .012, s * .05, 1.096 - .0), M['steel'], hb, .0035, 'Z')
        g0, g1 = V((.342, s * .315, 1.165)), V((.3245, s * .435, 1.155)); L = (g1 - g0).length; pr = [(.013, 0), (.021, 0), (.021, .004), (.0165, .006)]
        for i in range(22): pr += [(.0165, .009 + i * (L - .016) / 22), (.0155, .0112 + i * (L - .016) / 22)]
        pr += [(.0165, L - .006), (.019, L - .004), (.019, L), (0, L)]
        between(lathe(pr, M['rubber'], hb, 'Z', seg=36, sm=30), g0, g1); between(lathe([(0, 0), (.0165, 0), (.0165, .018), (.012, .022), (0, .022)], M['alu'], hb, 'Z', seg=24), g1, g1 + (g1 - g0))
        sb = box((.034, .046, .042), M['plastic'], hb, (.352, s * .285, 1.166), bev=.008); box((.012, .010, .008), mat('btn', '#8b1d12', .5) if s < 0 else M['alu'], hb, (.335, s * .285, 1.176), bev=.002)
        lathe([(0, 0), (.0062, 0), (.0062, .004), (0, .004)], M['alu'], hb, 'X', (.333, s * .275, 1.158), seg=16)
        # lever
        lv = [(.378, s * .262, 1.158), (.398, s * .29, 1.155), (.405, s * .35, 1.150), (.392, s * .42, 1.146), (.386, s * .455, 1.145)]
        tube(lv, .0055, M['alu'], hb, radii=lambda t: 1.0 + .35 * math.sin(t * pi) + (.35 if t > .95 else 0)); box((.036, .04, .022), k, hb, (.366, s * .252, 1.162), bev=.006)
        # hand guard
        surf([[(.40, s * .24, 1.10 + dz), (.445, s * .30, 1.12 + dz), (.45, s * .38, 1.13 + dz), (.41, s * .455, 1.135 + dz), (.34, s * .475, 1.145 + dz)] for dz in (-.02, .02, .06, .085)], M['plastic'], hb, 'guard', th=.0035)
        # mirror
        tube([(.362, s * .245, 1.175), (.37, s * .265, 1.25), (.375, s * .33, 1.315)], .0045, k, hb)
        mr = grp('mirror%d' % s, hb); surf([[(.392 - (0 if e2 else .0), s * .365 + .073 * r * math.cos(t), 1.335 + .045 * r * math.sin(t)) if not e2 else (.392 + .024 * (1 - r ** 2), s * .365 + .075 * r * math.cos(t), 1.335 + .047 * r * math.sin(t)) for t in [i / 20 * 2 * pi for i in range(20)]] for e2, r in ((1, .02), (1, .5), (1, .85), (1, 1.0), (0, 1.0))], M['plastic'], mr, 'shell', closed_u=True)
        meshobj('glass', [(.3905, s * .365 + .069 * math.cos(i / 32 * 2 * pi), 1.335 + .041 * math.sin(i / 32 * 2 * pi)) for i in range(32)], [tuple(range(32))], mat('mirror', '#eef2f5', .02, 1., var=0), mr, 0)
    box((.05, .055, .034), k, hb, (.385, -.215, 1.19), bev=.008); tube([(.35, -.27, 1.15), (.38, -.12, 1.04), (.33, -.05, .95), (.2, -.03, .86)], .0034, M['cable'], hb); tube([(.375, .25, 1.15), (.43, .14, 1.03), (.40, .06, .92), (.28, .08, .74), (.13, .11, .50)], .0036, M['cable'], hb)
    # ---------------------------------------------------------------- cockpit: lamp, screen, dash
    ck = grp('cockpit', st); lx, lz = .535, .945
    plate([rrect(.225, .118, .052, 12)], .07, M['plastic'], ck, (lx - .078, 0, lz), 'X', bev=.018, rot=(0, .12, 0), name='lampbody'); plate([rrect(.208, .102, .046, 12), rrect(.196, .090, .042, 12)], .012, k, ck, (lx + .003, 0, lz), 'X', bev=.002, rot=(0, .12, 0))
    plate([rrect(.196, .090, .042, 12)], .002, M['reflector'], ck, (lx - .038, 0, lz), 'X', bev=.0003, rot=(0, .12, 0))
    for s in (-1, 1):
        lathe([(.030, 0), (.030, .004), (.024, -.012), (.012, -.024), (.004, -.026)], M['reflector'], ck, 'X', (lx - .004, s * .052, lz), seg=40, rot=(0, .12, 0)); lathe([(0, 0.012), (.010, .010), (.018, .004), (.021, 0), (0, 0)], M['lens'], ck, 'X', (lx - .01, s * .052, lz), seg=36, rot=(0, .12, 0))
        P['lamp%d' % s] = lathe([(0, 0), (.0115, 0), (.0115, .001), (0, .001)], M['led'], ck, 'X', (lx - .020, s * .052, lz), seg=24, rot=(0, .12, 0))
    P['drl'] = plate([rrect(.202, .096, .044, 12), rrect(.194, .088, .040, 12)], .003, M['led'], ck, (lx - .001, 0, lz), 'X', bev=.0005, rot=(0, .12, 0))
    plate([rrect(.206, .10, .045, 12)], .0025, M['lens'], ck, (lx + .008, 0, lz), 'X', bev=.0006, rot=(0, .12, 0))
    # cowl around the lamp and screen
    surf([[(lx - .02, y * .125, 1.012 - .02 * y * y), (lx - .05, y * .13, 1.045 - .025 * y * y), (lx - .085, y * .125, 1.075 - .02 * y * y)] for y in (-1, -.6, 0, .6, 1)], M['paint'], ck, 'cowl', th=.004)
    for s in (-1, 1): surf([[(lx - .015, s * .125, .99), (lx - .05, s * .13, 1.02), (lx - .085, s * .125, 1.055)], [(lx - .012, s * .128, .93), (lx - .06, s * .137, .94), (lx - .12, s * .13, .96)], [(lx - .03, s * .115, .885), (lx - .08, s * .125, .88), (lx - .14, s * .12, .89)]], M['paint'], ck, 'cheek', th=.004)
    surf([[(lx - .045 - .165 * v ** 1.15 - .02 * (y * y) * (1 - v * .3) * 2.2, y * (.118 - .012 * v + .02 * math.sin(v * pi)), 1.03 + .295 * v) for v in (0, .25, .5, .75, .93, 1.0)] for y in (-1, -.75, -.35, 0, .35, .75, 1)], M['screen'], ck, 'screen', th=.003)
    for s in (-1, 1):
        for v in (.12, .32): lathe([(0, 0), (.007, 0), (.006, .004), (0, .005)], k, ck, 'X', (lx - .062 - .165 * v ** 1.15, s * .085, 1.03 + .295 * v), seg=20)
        tube([(lx - .10, s * .07, .94), (lx - .11, s * .075, 1.06), (lx - .15, s * .075, 1.17)], .006, k, ck)
        # indicators
        tube([(lx - .07, s * .13, .925), (lx - .075, s * .175, .925)], .006, M['rubber'], ck, curve=False); surf([ring(lx - .10 + t * .06, .925, .012 + .026 * math.sin(min(1, .12 + t) * pi * .5), .013 + .006 * t, .013 + .006 * t, 2.2, 16, yc=s * .20) for t in (0, .3, .6, .85)], M['plastic'], ck, 'ind', closed_u=True, cap=True, sub=2); surf([ring(lx - .049 + t * .012, .925, .036 - t * .012, .018 - t * .005, .018 - t * .005, 2.2, 16, yc=s * .20) for t in (0, .5, 1)], M['amber'], ck, 'indl', closed_u=True, cap=True, sub=2)
    ds = grp('dash', ck); lathe([(0, 0), (.052, 0), (.056, .006), (.056, .03), (.05, .036), (.047, .034), (0, .034)], M['plastic'], ds, 'Z', (.43, .035, 1.075), seg=56, rot=(0, -.62, 0)); lathe([(0, 0), (.046, 0)], emis('dashface', '#0d1418', .4), ds, 'Z', (.4095, .035, 1.1035), seg=56, rot=(0, -.62, 0)); lathe([(.034, 0), (.037, 0)], emis('dashring', '#d8ecff', 1.6), ds, 'Z', (.409, .035, 1.1042), seg=56, rot=(0, -.62, 0)); lathe([(0, 0), (.0475, 0), (.0475, .0015), (0, .003)], M['lens'], ds, 'Z', (.4085, .035, 1.105), seg=56, rot=(0, -.62, 0))
    # ---------------------------------------------------------------- front fender (high) + hugger
    fe = grp('ffender', st)
    def fsec(x, z, w, dr): return [(x, y * w, z - dr * abs(y) ** 2.2) for y in (-1, -.92, -.6, -.25, 0, .25, .6, .92, 1)]
    surf([fsec(.44, .775, .045, .012), fsec(.52, .80, .062, .02), fsec(.66, .812, .07, .028), fsec(.80, .800, .066, .03), fsec(.90, .778, .054, .026), fsec(.965, .757, .036, .014), fsec(.985, .750, .014, .004)], M['paint'], fe, 'beak', th=.0045); surf([fsec(.46, .762, .038, .01), fsec(.62, .796, .055, .02), fsec(.80, .788, .05, .02), fsec(.90, .765, .035, .01)], M['plastic'], fe, 'beakin', th=.003)
    ang = [math.radians(a) for a in (48, 75, 100, 125, 150, 172)]
    surf([[(FA.x + (.372 + .0) * math.cos(a), y * .056, FA.z + (.374 - .014 * abs(y) ** 2) * math.sin(a)) for y in (-1, -.6, 0, .6, 1)] for a in ang], M['plastic'], fe, 'hugger', th=.003)
    for s in (-1, 1): tube([(FA.x - .10, s * .058, FA.z + .345), (fork_x(.60) , s * .074, .62)], .005, k, fe, curve=False)
    # ---------------------------------------------------------------- tank, side panels, seat, tail
    tk = grp('tank'); R = [(-.135, .815, .05, .022, .035), (-.12, .828, .085, .05, .065), (-.06, .845, .108, .086, .095), (.03, .872, .134, .118, .118), (.12, .893, .166, .137, .140), (.20, .902, .182, .138, .150), (.27, .896, .172, .122, .145), (.325, .884, .136, .090, .118), (.348, .876, .09, .052, .075)]
    def tsec(x, z, w, u, d):
        o = []
        for (X, y, Z) in ring(x, z, w, u, d, 2.7, 28):
            if Z < z: y *= 1 - .20 * ((z - Z) / d) ** 1.3
            kn = math.exp(-((x + .01) / .09) ** 2) * math.exp(-((Z - z + .03) / .05) ** 2); y *= 1 - .13 * kn      # knee recess
            o.append((X, y, Z))
        return o
    surf([tsec(*r) for r in R], M['paint'], tk, 'tank', closed_u=True, cap=True, sub=3)
    for s in (-1, 1):                                                # raised side shroud + accent blade
        def blade(du, off): return [[(x, s * (w + off), z + du * h) for x, w, z, h in ((.02, .140, .862, .024), (.12, .168, .872, .040), (.22, .186, .868, .050), (.32, .186, .845, .058), (.40, .176, .80, .052))]]
        surf(blade(1, .004)[0:1] + blade(.4, .012) + blade(-.4, .012) + blade(-1, .003), M['accent'], tk, 'blade', th=.004)
        surf([[(.08, s * .160, .835), (.20, s * .184, .812), (.32, s * .186, .775), (.40, s * .172, .735)], [(.115, s * .162, .775), (.21, s * .184, .735), (.30, s * .184, .69), (.36, s * .168, .66)], [(.17, s * .152, .715), (.225, s * .170, .665), (.285, s * .168, .615), (.325, s * .152, .59)]], M['paint'], tk, 'shroud', th=.004)
        for x, z in ((.36, .765), (.255, .70)): lathe([(0, 0), (.0075, 0), (.0068, s * .003), (0, s * .0035)], M['steel'], tk, 'Y', (x, s * .1865, z), seg=20)
    lathe([(0, 0), (.036, 0), (.038, .003), (.036, .010), (.030, .0125), (.0, .0135)], M['alu'], tk, 'Z', (.15, 0, 1.030), seg=56, rot=(0, .02, 0)); lathe([(0, 0), (.010, 0), (.010, .002), (0, .002)], M['black'], tk, 'Z', (.15, 0, 1.0432), seg=24)
    for i in range(6): a = i / 6 * 2 * pi; bolt((.15 + .031 * math.cos(a), .031 * math.sin(a), 1.0415), M['steel'], tk, .0028, 'Z', h=.003)
    se = grp('seat')
    def ssec(x, z, w, u, d): return [(X, y, Z) for (X, y, Z) in ring(x, z, w, u, d, 3.0, 24)]
    surf([ssec(-.09, .803, .055, .02, .025), ssec(-.105, .805, .078, .032, .03), ssec(-.17, .800, .098, .034, .032), ssec(-.28, .797, .128, .034, .032), ssec(-.40, .803, .140, .038, .034), ssec(-.455, .812, .136, .046, .036), ssec(-.475, .815, .115, .042, .034)], M['seat'], se, 'rider', closed_u=True, cap=True, sub=3)
    surf([ssec(-.455, .845, .098, .028, .035), ssec(-.475, .85, .120, .040, .04), ssec(-.56, .855, .125, .042, .038), ssec(-.70, .858, .112, .040, .034), ssec(-.755, .858, .098, .034, .03), ssec(-.768, .857, .078, .02, .02)], M['seat'], se, 'pillion', closed_u=True, cap=True, sub=3)
    th = mat('thread', '#8a857a', .8)
    for s in (-1, 1):
        pts = catmull([(-.13, s * .078, .832), (-.19, s * .092, .832), (-.29, s * .116, .829), (-.40, s * .127, .838)], 40); tubes([[pts[i], pts[i + 2]] for i in range(0, len(pts) - 3, 4)], .0011, th, se, res=2)
    tl = grp('tail')
    for s in (-1, 1):
        surf([[(-.12, s * .105, .76), (-.24, s * .132, .765), (-.36, s * .142, .77), (-.50, s * .135, .785)], [(-.13, s * .118, .70), (-.24, s * .145, .69), (-.35, s * .15, .70), (-.46, s * .14, .735)], [(-.16, s * .118, .60), (-.24, s * .142, .555), (-.33, s * .142, .585), (-.42, s * .134, .655)]], M['paint'], tl, 'sidepanel', th=.004); lathe([(0, 0), (.008, 0), (.007, s * .003), (0, s * .0035)], M['steel'], tl, 'Y', (-.26, s * .151, .68), seg=20)
        surf([[(-.48, s * .135, .795), (-.62, s * .128, .812), (-.80, s * .10, .835)], [(-.47, s * .138, .755), (-.62, s * .13, .775), (-.80, s * .098, .81)]], M['paint'], tl, 'tailpanel', th=.004)
        tube([(-.52, s * .118, .84), (-.62, s * .15, .862), (-.78, s * .15, .885), (-.92, s * .12, .89), (-.94, 0, .89)], .0095, k, tl); tube([(-.84, s * .10, .772), (-.845, s * .16, .772)], .0055, M['rubber'], tl, curve=False)
        surf([ring(-.835 - t * .055, .772, .012 + .022 * math.sin(min(1, .15 + t) * pi * .5), .012 + .006 * t, .012 + .006 * t, 2.2, 16, yc=s * .185) for t in (0, .3, .6, .9)], M['plastic'], tl, 'ind', closed_u=True, cap=True); surf([ring(-.886 - t * .01, .772, .032 - t * .01, .017 - t * .005, .017 - t * .005, 2.2, 16, yc=s * .185) for t in (0, .5, 1)], M['amber'], tl, 'indl', closed_u=True, cap=True)
    plate([rrect(.17, .22, .03, c=(0, 0)), rrect(.10, .05, .015, c=(0, .05)), rrect(.10, .05, .015, c=(0, -.04))], .006, k, tl, (-.86, 0, .902), 'Z', bev=.0015)
    surf([[(-.40, y * .075, .70 - .01 * y * y), (-.60, y * .085, .735 - .012 * y * y), (-.80, y * .085, .755 - .012 * y * y), (-.92, y * .08, .735 - .01 * y * y), (-1.0, y * .075, .64), (-1.03, y * .07, .56)] for y in (-1, -.7, 0, .7, 1)], M['plastic'], tl, 'rfender', th=.004)
    surf([ring(-.90 - t * .025, .795, .062 - t * .006, .019 - t * .004, .019 - t * .004, 3, 20) for t in (0, .5, 1)], M['red'], tl, 'taillight', closed_u=True, cap=True); box((.004, .17, .10), M['accent'], tl, (-1.032, 0, .60), (0, .25, 0), bev=.0015)
    # ---------------------------------------------------------------- exhaust (right side)
    ex = grp('exh'); tube([(.135, 0, .655), (.20, -.01, .655), (.268, -.045, .60), (.29, -.075, .48), (.26, -.098, .34), (.18, -.115, .255), (.0, -.135, .245), (-.16, -.14, .27), (-.28, -.15, .33), (-.38, -.155, .40)], .0195, M['exh'], ex, res=10); lathe([(.021, -.006), (.033, -.006), (.033, .006), (.021, .006)], M['steel'], ex, 'X', (.142, 0, .656), seg=32)
    mu = lathe([(.0, 0), (.022, 0), (.026, .02), (.048, .06), (.054, .075), (.055, .36), (.053, .372), (.044, .40), (.026, .405), (.022, .395), (.022, .34), (0, .34)], M['black'], ex, 'Z', seg=56, sm=30); between(mu, (-.37, -.158, .392), (-.76, -.178, .60))
    for t in (.20, .90): q = lathe([(.0555, 0), (.0575, .001), (.0575, .011), (.0555, .012)], M['alu'], ex, 'Z', seg=56); a, b = V((-.37, -.158, .392)), V((-.76, -.178, .60)); between(q, a.lerp(b, t), b + (b - a))
    a, b = V((-.37, -.158, .392)), V((-.76, -.178, .60)); d = (b - a).normalized(); n = V((0, -1, 0)); u = d.cross(n).normalized()
    surf([[a + d * (.10 + .24 * i / 5) + (n * math.cos(t) + u * math.sin(t)) * .0635 for t in (-.75, -.4, 0, .4, .75)] for i in range(6)], M['alu'], ex, 'shield', th=.002)
    for t in (.12, .32): p = a + d * t + n * .064; between(lathe([(0, 0), (.005, 0), (.0045, .003), (0, .0035)], M['steel'], ex, 'Z', seg=16), p, p + n)
    tube([(-.45, -.13, .66), (-.50, -.155, .52)], .007, k, ex, curve=False)
    # brake + shift pedals, side stand, rear caliper, battery box
    mi = grp('misc'); tube([(-.18, -.16, .30), (-.08, -.17, .285), (.0, -.175, .275)], .0062, M['steel'], mi); box((.035, .04, .008), M['steel'], mi, (.01, -.182, .275), bev=.002); tube([(-.15, .15, .315), (-.06, .165, .30), (.02, .165, .295)], .0055, M['steel'], mi); tubes([[(.02, .165, .295), (.02, .205, .295)]], .008, M['rubber'], mi, res=6)
    box((.21, .20, .17), M['plastic'], mi, (-.315, 0, .665), bev=.03); box((.10, .15, .10), M['plastic'], mi, (-.09, 0, .735), bev=.02); box((.055, .12, .09), M['cast'], mi, (-.165, .02, .50), bev=.012); box((.12, .016, .05), M['cast'], mi, (.272, 0, .545), (0, -1.15, 0), bev=.004)
    for i in range(9): box((.004, .13, .055), M['alu'], mi, (.262 + i * .0062, 0, .50 + i * .0115), (0, .42, 0), bev=.001)
    pass; rc = RA + V((.095, -.069, .055)); plate([rrect(.085, .055, .018)], .046, M['brake'], mi, tuple(rc), bev=.006, rot=(0, -.6, 0))
    stnd = grp('stand', mi); tube([(-.14, .125, .235), (-.20, .20, .11), (-.235, .262, .012)], .0105, k, stnd); box((.075, .05, .006), k, stnd, (-.24, .27, .008), bev=.002)
    B['parts'] = list(P); return B, P

if __name__ == '__main__':
    import sys, time
    s = reset(); B, P = build(); setup(720, 720, 48, mb=0)
    hdri('autoshop_01', '2k', 1.0, rot=1.0); fl = meshobj('floor', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], tex('concrete_floor_01', '2k', .5)); area((1.5, -3.5, 3.2), (0, 0, .6), 2.2, 160, (1, .95, .88)); area((-3, 2.5, 2.4), (0, 0, .7), 1.2, 160, (.8, .9, 1))
    c = camera(55, 5.6); t = time.time()
    views = {'a': ((2.6, -3.0, 1.15), (0, 0, .62)), 'b': ((3.4, 1.9, 1.0), (.1, 0, .62)), 'c': ((-2.6, 2.8, 1.3), (0, 0, .6)), 'd': ((.75, -1.35, .75), (.05, 0, .5)), 'e': ((0, -4.3, .75), (0, 0, .65))}
    for k in (sys.argv[1] if len(sys.argv) > 1 else 'abcde'):
        p, l = views[k]; aim(c, p, l); s.render.filepath = f'/tmp/bk_{k}.jpg'; bpy.ops.render.render(write_still=True); print(k, round(time.time() - t, 1), flush=True)
