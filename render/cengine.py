"""Museum-style cutaway of a 443 cc single: bore 81 mm, stroke 86 mm, plus a 6-speed gearbox. Real scale. Crank axis = Y, centre at the origin."""
from lib import *
import lib
R_, L_ = .043, .150; BORE = .0405; CROWN = .031
def piston_z(th): return R_ * math.cos(th) + math.sqrt(L_ * L_ - (R_ * math.sin(th)) ** 2)
TDC = piston_z(0) + CROWN; DECK = TDC + .0006
def cut(o, sec, y=0., keep=1):
    """slice a solid at the plane y and paint the cut face"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); mi = o.matrix_local.inverted(); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=mi @ V((0, y, 0)), plane_no=mi.to_3x3() @ V((0, -keep, 0)), clear_outer=True, dist=1e-7)
    ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]; 
    if ed:
        o.data.materials.append(sec); f = bmesh.ops.triangle_fill(bm, edges=ed, use_beauty=True, use_dissolve=False)
        for x in f['geom']:
            if isinstance(x, bmesh.types.BMFace): x.material_index = len(o.data.materials) - 1; x.smooth = False
    bm.to_mesh(o.data); bm.free(); return o
def build(M):
    G = empty('ceng'); P = {'root': G}; sec = mat('section', '#7d0803', .5, coat=.25, var=.05); secw = mat('section2', '#c9c5ba', .4, coat=.4, var=.04); cast = mat('ccast', '#a3a7ab', .40, 1., bump=.12, bscale=900, var=.1); fin = mat('cfin', '#5c6064', .4, 1., bump=.25, bscale=900); mc = mat('machined', '#d5d8da', .16, 1., aniso=.6, var=.04, rvar=.4); dk = mat('forged', '#8a8c8e', .34, 1., bump=.10, bscale=700); br = mat('bronze', '#b98238', .25, 1.); sp = mat('sprg', '#3c4a5c', .25, 1.); oil = mat('oilsteel', '#a9abad', .12, 1., var=.08, coat=.5)
    # barrel + fins + liner
    b0 = DECK - .128
    bar = lathe([(BORE + .003, b0), (BORE + .012, b0), (BORE + .012, DECK), (BORE + .003, DECK), (BORE + .003, b0)], cast, G, 'Z', seg=96, name='barrel'); cut(bar, sec)
    ln = lathe([(BORE, b0 - .012), (BORE + .003, b0 - .012), (BORE + .003, DECK), (BORE, DECK), (BORE, b0 - .012)], mc, G, 'Z', seg=96, name='liner'); cut(ln, secw)
    for i in range(9): cut(plate([rrect(.158, .162, .03), circ(BORE + .0118, 64)], .0038, fin, G, (0, 0, b0 + .018 + i * .0128), 'Z', bev=.001, name='fin'), sec)
    cut(plate([rrect(.128, .134, .02), circ(BORE + .0118, 64)], .012, cast, G, (0, 0, b0 + .004), 'Z', bev=.002), sec); cut(plate([rrect(.128, .134, .02), circ(BORE + .0118, 64)], .010, cast, G, (0, 0, DECK - .005), 'Z', bev=.0015), sec)
    # head: chamber dome, ports, fins, cover
    hd = [(BORE + .0005, DECK)] + [(BORE * math.cos(a), DECK + .020 * math.sin(a)) for a in [i / 10 * pi / 2 for i in range(1, 10)]] + [(0, DECK + .020)]
    dome = lathe([(.064, DECK + .001)] + hd + [(0, DECK + .034), (.052, DECK + .034), (.064, DECK + .028), (.064, DECK + .001)], cast, G, 'Z', seg=96, name='head'); cut(dome, sec)
    for i in range(5): cut(plate([rrect(.166 - i * .004, .160, .03), circ(.05, 48)], .0042, fin, G, (0, 0, DECK + .012 + i * .0135), 'Z', bev=.0012), sec)
    for s, a, m in ((-1, 'in', M['cast']), (1, 'ex', M['exh'])):                                       # port runners
        pts = [(s * .020, 0, DECK + .024), (s * .030, 0, DECK + .045), (s * .052, 0, DECK + .058), (s * .085, 0, DECK + .062)] + ([(s * .15, 0, DECK + .064)] if s < 0 else [(s * .13, 0, DECK + .05), (s * .16, 0, DECK + .01), (s * .168, 0, DECK - .06)]); c = catmull(pts, 12); vs = []; n = 28
        for rr in (.0165, .0200):
            for i, p in enumerate(c):
                d = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); u = V((0, 1, 0)); w = d.cross(u)
                for k in range(n // 2 + 1): t = k / (n // 2) * pi; vs.append(p + (w * math.cos(t) + u * math.sin(t)) * rr)
        q = n // 2 + 1; N_ = len(c); fs = []
        for l in (0, 1):
            for i in range(N_ - 1):
                for k in range(q - 1): b = l * N_ * q; fs.append((b + i * q + k, b + i * q + k + 1, b + (i + 1) * q + k + 1, b + (i + 1) * q + k))
        for i in range(N_ - 1):
            for k in (0, q - 1): fs.append((i * q + k, (i + 1) * q + k, N_ * q + (i + 1) * q + k, N_ * q + i * q + k))
        o = meshobj('port_' + a, vs, fs, m, G, 40); o.data.materials.append(sec)
        for f in o.data.polygons[-2 * (N_ - 1):]: f.material_index = 1; f.use_smooth = False
        P['port_' + a] = c
        # valve, guide, spring, retainer (leaning out)
        v = empty('valve_' + a, (s * .0195, .0, DECK + .0145), G); v.rotation_euler = (0, s * .36, 0); P['v_' + a] = v; vm = mc if s < 0 else mat('exv', '#7d6f66', .3, 1.)
        lathe([(0, -.0012), (.0168, -.0008), (.0175, .0006), (.0168, .0024), (.010, .0062), (.0042, .013), (.0028, .020), (.0028, .096), (.0022, .098), (0, .098)], vm, v, 'Z', seg=40)
        lathe([(0.0028, .088), (.0125, .088), (.0130, .0905), (.0085, .0935), (.0028, .0935)], dk, v, 'Z', seg=32); gd = empty('g', (s * .0195, .0, DECK + .0145), G); gd.rotation_euler = (0, s * .36, 0); lathe([(.0031, .030), (.0062, .030), (.0062, .060), (.0031, .060), (.0031, .030)], br, gd, 'Z', seg=28); lathe([(.0062, .052), (.0155, .052), (.0155, .0555), (.0062, .0555)], mc, gd, 'Z', seg=32); P['s_' + a] = helix((0, 0, .0555), (0, 0, .088), .0105, .00155, 5.5, sp, gd)
    # cam + rockers
    cam = empty('cam', (0, 0, DECK + .098), G); P['cam'] = cam; lathe([(0, -.05), (.0095, -.05), (.0095, .055), (0, .055)], oil, cam, 'Y', seg=40); gear(34, .034, .007, dk, cam, (0, .058, 0), bore=.0095, holes=5, mod=.0021)
    for y, a0 in ((.018, 2.0), (.034, .35)):
        L = [];
        for i in range(60): t = i / 60 * 2 * pi; d = abs((t - a0 + pi) % (2 * pi) - pi); r = .0145 + .0078 * max(0, math.cos(min(d * 1.45, pi / 2))) ** 1.3; L.append((r * math.cos(t), r * math.sin(t)))
        plate([L], .011, oil, cam, (0, y, 0), bev=.0006)
    for s, a in ((-1, 'in'), (1, 'ex')):
        k = empty('rk_' + a, (s * .021, .012, DECK + .118), G); P['r_' + a] = k; o = [(p.x, p.y) for p in catmull([(-s * .021, -.004, 0), (-s * .012, -.012, 0), (0, -.010, 0), (s * .022, -.010, 0), (s * .035, -.014, 0), (s * .038, -.005, 0), (s * .022, .003, 0), (0, .010, 0), (-s * .014, .003, 0)], 6, True)]; plate([o, circ(.0055, 20)], .011, dk, k, bev=.0018); lathe([(0, -.03), (.0055, -.03), (.0055, .04), (0, .04)], mc, k, 'Y', seg=24)
    cv = plate([[(p.x, p.y) for p in catmull([(-.066, DECK + .078, 0), (-.062, DECK + .125, 0), (-.03, DECK + .146, 0), (.03, DECK + .146, 0), (.062, DECK + .125, 0), (.066, DECK + .078, 0), (.060, DECK + .078, 0), (.057, DECK + .121, 0), (.028, DECK + .140, 0), (-.028, DECK + .140, 0), (-.057, DECK + .121, 0), (-.060, DECK + .078, 0)], 8, True)]], .066, M['engine'], G, (0, .033, 0), bev=.002); box((.13, .004, .066), M['engine'], G, (0, .068, DECK + .108), bev=.001)
    # plug
    pg = empty('plug', (0, .010, DECK + .012), G); pg.rotation_euler = (-.42, 0, 0); P['plug'] = pg; lathe([(0, 0), (.0012, 0), (.0012, .004), (.0052, .004), (.0052, .020), (.0095, .021), (.0095, .028), (.0065, .029), (.0062, .055), (.0032, .057), (.0032, .063), (0, .063)], mat('ceramic', '#e9e6dd', .2, coat=.6), pg, 'Z', seg=24); lathe([(.0045, .003), (.0053, .003), (.0053, .021), (.0098, .021), (.0098, .028), (.0045, .028)], mc, pg, 'Z', seg=6 * 4); tube([(.0046, 0, .004), (.0046, 0, -.0022), (.0005, 0, -.0026)], .0009, mc, pg, curve=False)
    # piston
    ps = empty('piston', parent=G); P['piston'] = ps; r = BORE - .00025
    pr = [(0, CROWN), (r - .0012, CROWN), (r, CROWN - .0012)]
    for z in (.0045, .0095, .0148): pr += [(r, CROWN - z + .001), (r - .003, CROWN - z + .001), (r - .003, CROWN - z - .0012), (r, CROWN - z - .0012)]
    pr += [(r, -.024), (r - .003, -.024), (r - .0035, CROWN - .0215), (r - .009, CROWN - .0085), (0, CROWN - .0075)]
    cut(lathe(pr, mc, ps, 'Z', seg=96, sm=30, name='pistonbody'), secw, y=-.012)
    for z in (.0045, .0095, .0148): lathe([(r - .0022, CROWN - z - .0009), (r + .0002, CROWN - z - .0009), (r + .0002, CROWN - z + .0007), (r - .0022, CROWN - z + .0007), (r - .0022, CROWN - z - .0009)], M['engine'], ps, 'Z', seg=96, name='ring') if z < 0 else cut(lathe([(r - .0022, CROWN - z - .0009), (r + .0002, CROWN - z - .0009), (r + .0002, CROWN - z + .0007), (r - .0022, CROWN - z + .0007), (r - .0022, CROWN - z - .0009)], dk, ps, 'Z', seg=96, name='ring'), dk, y=-.012)
    lathe([(.006, -.012), (.0098, -.012), (.0098, .032), (.006, .032), (.006, -.012)], oil, ps, 'Y', seg=36, name='pin')
    # rod
    rod = empty('rod', parent=G); P['rod'] = rod; o = []
    out = [(.0145 * math.cos(a), L_ + .0145 * math.sin(a)) for a in [i / 14 * (pi + .9) - .45 for i in range(15)]] + [(-.0085, L_ - .035), (-.0115, .045)] + [(.0285 * math.cos(a), .0285 * math.sin(a)) for a in [i / 24 * (2 * pi - 1.1) + pi / 2 + .55 for i in range(25)]] + [(.0115, .045), (.0085, L_ - .035)]
    plate([out, circ(.0098, 28, (0, L_)), circ(.0195, 40)], .016, dk, rod, bev=.0022, name='rodbody'); lathe([(.0098, -.0085), (.0118, -.0085), (.0118, .0085), (.0098, .0085)], br, rod, 'Y', (0, 0, L_), seg=36); lathe([(.0180, -.0085), (.0205, -.0085), (.0205, .0085), (.0180, .0085)], br, rod, 'Y', seg=40)
    for s in (-1, 1): plate([[(s * .0025 - .0022, .040), (s * .0025 + .0022, .040), (s * .0025 + .0022, L_ - .024), (s * .0025 - .0022, L_ - .024)]], .0168, dk, rod, bev=.0008) if False else None
    plate([[(-.0052, .038), (.0052, .038), (.0036, L_ - .024), (-.0036, L_ - .024)]], .0168, M['engine'], rod, bev=.0006)
    # crank
    ck = empty('crank', parent=G); P['crank'] = ck
    web = [(.070 * math.cos(a), .070 * math.sin(a)) for a in [pi + .15 + i / 24 * (pi - .30) for i in range(25)]] + [(.050, .008), (.026, .046), (.017, .062), (0, .067), (-.017, .062), (-.026, .046), (-.050, .008)]
    for y in (-.0205, .0205): plate([web, circ(.011, 24, (0, -.045))], .020, dk, ck, (0, y, 0), bev=.003, name='web'); lathe([(.0, 0), (.0215, 0), (.0215, .0012), (0, .0012)], oil, ck, 'Y', (0, y + (.0100 if y > 0 else -.0112), 0), seg=40)
    lathe([(.004, -.034), (.0178, -.034), (.0178, .034), (.004, .034)], oil, ck, 'Y', (0, 0, R_), seg=48, name='crankpin'); lathe([(0, .030), (.0165, .030), (.0165, .072), (.0135, .075), (.0135, .125), (0, .125)], oil, ck, 'Y', seg=48); lathe([(0, -.075), (.0145, -.075), (.0165, -.070), (.0165, -.030), (0, -.030)], oil, ck, 'Y', seg=48)
    gear(30, .036, .014, oil, ck, (0, .094, 0), bore=.0135, mod=.0024, name='primary'); lathe([(.017, .046), (.036, .046), (.036, .062), (.017, .062)], mc, G, 'Y', seg=64, name='bearing')
    for i in range(11): a = i / 11 * 2 * pi; lathe([(0, -.0068), (.0058, -.0052), (.0068, 0), (.0058, .0052), (0, .0068)], oil, G, 'Y', (.0265 * math.cos(a), .0455, .0265 * math.sin(a)), seg=20)
    # case half behind
    c = [(p.x, p.y) for p in catmull([(-.33, .015, 0), (-.30, -.075, 0), (-.18, -.102, 0), (0, -.104, 0), (.075, -.085, 0), (.100, 0, 0), (.080, .072, 0), (.0, .092, 0), (-.10, .088, 0), (-.24, .075, 0), (-.32, .06, 0)], 8, True)]; inn = [(x * .955 - .006, z * .92 + .000) for x, z in c]
    plate([c, inn], .07, M['engine'], G, (0, .070, 0), bev=.003, name='case'); o = plate([c, inn], .0012, sec, G, (0, .0345, 0), bev=.0002, name='caseface'); plate([c], .006, cast, G, (0, .137, 0), bev=.001, name='caseback')
    # gearbox: primary → clutch basket, main shaft, counter shaft, 6 pairs, output sprocket
    ax1, ax2 = V((-.118, 0, .012)), V((-.205, 0, -.022)); C = (ax2 - ax1).length; ms, cs = empty('main', ax1, G), empty('counter', ax2, G); P['main'], P['counter'] = ms, cs
    lathe([(0, -.075), (.0105, -.075), (.0105, .125), (0, .125)], oil, ms, 'Y', seg=36); lathe([(0, -.085), (.0105, -.085), (.0105, .125), (0, .125)], oil, cs, 'Y', seg=36)
    big = (ax1 - V((0, 0, 0))).length - .036; gear(68, big, .012, dk, ms, (0, .094, 0), bore=.03, mod=2 * big / 68, name='clutchgear'); lathe([(.028, .101), (.066, .101), (.068, .104), (.068, .128), (.062, .131), (.028, .131)], mc, ms, 'Y', seg=64, name='basket')
    T = [(12, 34), (16, 30), (19, 27), (21, 24), (23, 22), (25, 21)]; mats_ = (br, oil, mc)
    for i, (a, b) in enumerate(T):
        y = -.066 + i * .0215; ra = C * a / (a + b); rb = C - ra; md = 2 * C / (a + b); m = mats_[i % 3] if i % 3 else mc; gear(a, ra, .0125, oil if i % 2 else mc, ms, (0, y, 0), bore=.0105, mod=md, name='g'); g = gear(b, rb, .0125, mc if i % 2 else oil, cs, (0, y, 0), bore=.0105, holes=6 if rb > .04 else 0, mod=md, name='g')
    P['ratio'] = (.036 / big, 23 / 22.); P['ax2'] = ax2
    gear(15, .0345, .006, dk, cs, (0, -.092, 0), bore=.0105, mod=.0046, name='sprocket')
    for x in (ax1, ax2):
        for y in (-.082 if x is ax2 else -.078, .104 if False else -.076): pass
    return P
def pose(P, th, f, four=None):
    """crank angle th (0 = piston at the top); four = 720° cycle angle for the valves"""
    zp = piston_z(th); P['crank'].rotation_euler = (0, th, 0); P['piston'].location = (0, 0, zp); px, pz = R_ * math.sin(th), R_ * math.cos(th); P['rod'].location = (px, 0, pz); P['rod'].rotation_euler = (0, -math.asin(px / L_), 0)
    r1, r2 = P['ratio']; P['main'].rotation_euler = (0, -th * r1, 0); P['counter'].rotation_euler = (0, th * r1 * r2, 0); c = (four if four is not None else th) % (4 * pi); P['cam'].rotation_euler = (0, c / 2, 0)
    # intake opens on the down stroke 0→π, compression π→2π, power 2π→3π, exhaust 3π→4π
    li = max(0, math.sin(min(max((c + .15) / (pi + .55), 0), 1) * pi)) if c < pi + .4 else 0; le = max(0, math.sin(min(max((c - 3 * pi + .45) / (pi + .55), 0), 1) * pi)) if c > 3 * pi - .45 else 0
    for a, s, l in (('in', -1, li), ('ex', 1, le)):
        d = .0085 * l; P['v_' + a].location = (s * .0195 - s * d * math.sin(.36) * 1, 0, DECK + .0145 - d * math.cos(.36)); P['s_' + a].scale = (1, 1, 1 - d / .0325); P['s_' + a].location = (0, 0, .0555 * (d / .0325)); P['r_' + a].rotation_euler = (0, s * l * .24, 0)
    if f is not None:
        for k in ('crank', 'rod', 'main', 'counter', 'cam', 'r_in', 'r_ex'): P[k].keyframe_insert('rotation_euler', frame=f)
        for k in ('piston', 'rod', 'v_in', 'v_ex', 's_in', 's_ex'): P[k].keyframe_insert('location', frame=f)
        for k in ('s_in', 's_ex'): P[k].keyframe_insert('scale', frame=f)
    return zp + CROWN
if __name__ == '__main__':
    import bike; s = reset(); M = bike.mats(.05); P = build(M); pose(P, 1.0, None, 1.0); setup(720, 900, 40, mb=0); hdri('studio_small_09', '2k', .5); area((-.5, -1.0, .9), (0, 0, .1), .5, 14); area((.8, -.4, .5), (0, 0, .12), .2, 7, (1, .8, .6)); area((-.2, .8, .7), (0, 0, .1), .5, 9, (.6, .8, 1)); c = camera(70, 11)
    for k, (p, l) in enumerate((((.18, -1.05, .30), (-.05, 0, .10)), ((.05, -.62, .26), (0, 0, .2)))): aim(c, p, l); s.render.filepath = f'/tmp/ce_{k}.jpg'; bpy.ops.render.render(write_still=True)
