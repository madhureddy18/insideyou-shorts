"""Pencil side-view of our bike: edges from normals/depth + hatching from light → sketch.png (dark lines on white)"""
import sys; from bike import *; import numpy as np, cv2
s = reset(); B, P = build(M=mats(0.)); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('bike_stand')]
for o in bpy.data.objects['bike_stand'].children: o.hide_render = True
W, H = 3000, 2100; setup(W, H, 24, mb=0, look='None'); s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True
c = camera(50); c.data.type = 'ORTHO'; c.data.ortho_scale = 2.56; c.data.sensor_fit = 'HORIZONTAL'; c.data.dof.use_dof = False; aim(c, (0, -6, .66), (0, 0, .66)); vl = s.view_layers[0]; area((-1.5, -3, 3.5), (0, 0, .5), 1.5, 300); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1)
clay = mat('white', '#c8c8c8', .7, var=0); vl.material_override = clay

def em(kind):
    k = N('e_' + kind); e = k.add('ShaderNodeEmission'); g = k.add('ShaderNodeNewGeometry')
    if kind == 'n': a = k.add('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = a.inputs[2].default_value = (.5,) * 3; k.ln(g.outputs['Normal'], a.inputs[0]); k.ln(a.outputs[0], e.inputs[0])
    else:
        oi = k.add('ShaderNodeObjectInfo'); sp = k.add('ShaderNodeSeparateXYZ'); k.ln(g.outputs['Position'], sp.inputs[0]); m = k.add('ShaderNodeMapRange'); m.inputs[1].default_value = -.5; m.inputs[2].default_value = .5; k.ln(sp.outputs[1], m.inputs[0]); cb = k.add('ShaderNodeCombineColor'); k.ln(m.outputs[0], cb.inputs[0]); k.ln(oi.outputs['Random'], cb.inputs[1]); k.ln(cb.outputs[0], e.inputs[0])
    k.ln(e.outputs[0], k.out.inputs[0]); return k.m
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGBA'; s.cycles.use_denoising = False
for n, mm, sp in (('light', clay, 24), ('n', em('n'), 8), ('d', em('d'), 8)):
    vl.material_override = mm; s.cycles.samples = sp; s.view_settings.view_transform = 'Standard' if n == 'light' else 'Raw'; s.render.filepath = f'/tmp/sk_{n}.png'; bpy.ops.render.render(write_still=True)
R = lambda n: cv2.imread(f'/tmp/sk_{n}.png', -1).astype(np.float32) / 65535
L, Nn, D = R('light'), R('n'), R('d'); A = L[..., 3]; g = cv2.GaussianBlur
def grad(x, k=1.0): x = g(x, (0, 0), k); return np.hypot(cv2.Sobel(x, -1, 1, 0), cv2.Sobel(x, -1, 0, 1))
e1 = np.clip((sum(grad(Nn[..., i], 1.3) for i in range(3)) - .55) / 1.4, 0, 1); e2 = np.clip((grad(D[..., 2], 1.2) - .05) / .16, 0, 1); e3 = np.clip((grad(A, 1.2) - .5) / 2, 0, 1)
rng = np.random.default_rng(1); nz = lambda s_, a=1: g(rng.random((H, W)).astype(np.float32), (0, 0), s_); norm = lambda x: (x - x.min()) / (x.max() - x.min())
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def warp(e, amp, sc): dx, dy = (norm(nz(sc)) - .5) * 2 * amp, (norm(nz(sc)) - .5) * 2 * amp; return cv2.remap(e, xx + dx, yy + dy, cv2.INTER_LINEAR)
line = np.maximum.reduce([warp(np.maximum(e1 * .62, e2 * .75), 4, 55), warp(np.maximum(e3, e2 * .5), 5, 70), warp(e3 * .8, 11, 90), warp(e2 * .35, 9, 80)])
lum = g(L[..., 1], (0, 0), 6); tone = np.clip((.52 - lum) / .42, 0, 1) * (g(A, (0, 0), 5) > .9)
def hatch(ang, p, w): u = xx * math.cos(ang) + yy * math.sin(ang) + (norm(nz(60)) - .5) * 16; return np.clip(w - np.abs((u % p) - p / 2), 0, 1)
h = hatch(.82, 11, 1.7) * np.clip(tone * 1.5, 0, 1) * .55 + hatch(-.55, 13, 1.7) * np.clip(tone * 2.2 - .95, 0, 1) * .5
gr = norm(nz(.8)); grain = np.clip(.42 + 1.1 * gr, 0, 1); ink = np.clip(line * .92 + h, 0, 1) * grain
# construction lines: ground, axles, ellipses
C = np.zeros((H, W), np.float32); px = W / 2.56; X = lambda x: W / 2 + x * px; Y = lambda z: H / 2 - (z - .66) * px
def ln_(a, b, v=.30): cv2.line(C, (int(X(a[0])), int(Y(a[1]))), (int(X(b[0])), int(Y(b[1]))), v, 2, cv2.LINE_AA)
ln_((-1.27, .0), (1.27, .0), .5)
for x in (-.725, .735): ln_((x, -.13), (x, 1.12))
ln_((-1.2, .335), (1.2, .345)); ln_((.16, 1.52), (.86, .09)); ln_((-1.1, .80), (.55, 1.02)); ln_((-.725, -.10), (.735, -.10), .45)
for x, r in ((.735, .348), (-.725, .325)):
    for k in (1.03, 1.0, .97): cv2.ellipse(C, (int(X(x) + rng.normal(0, 3)), int(Y(r) + rng.normal(0, 3))), (int(r * px * k), int(r * px * k)), 0, rng.integers(0, 90), rng.integers(250, 350), .30, 2, cv2.LINE_AA)
for x in (-.725, .735): cv2.line(C, (int(X(x) - 10), int(Y(-.10) + 12)), (int(X(x) + 10), int(Y(-.10) - 12)), .5, 3, cv2.LINE_AA)
T8 = np.zeros((H, W), np.uint8); cv2.putText(T8, '1460', (int(X(-.07)), int(Y(-.10)) - 14), cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 1.9, 140, 3, cv2.LINE_AA); C = np.maximum(C, T8.astype(np.float32) / 255)
ink = np.clip(np.maximum(ink, warp(C, 3, 60) * grain), 0, 1); cv2.imwrite('sketch.png', (255 * (1 - ink)).astype(np.uint8)); cv2.imwrite('/tmp/skp.jpg', cv2.resize((255 * (1 - ink * .9)).astype(np.uint8), (1200, 840), interpolation=cv2.INTER_AREA))
