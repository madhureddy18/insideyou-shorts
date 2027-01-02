import bpy, math, sys, random
from mathutils import Vector
random.seed(3)
A='/home/claude/h2r/assets/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

def pbr(name,tex,scale,tint=(1,1,1),bump=1.0,rmul=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links
    b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
    L.new(tc.outputs['Position'],mp.inputs['Vector'])
    def img(s,nc=False):
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(A+f'{tex}_{s}.jpg'); n.projection='BOX'; n.projection_blend=.2
        if nc: n.image.colorspace_settings.name='Non-Color'
        L.new(mp.outputs['Vector'],n.inputs['Vector']); return n
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1
    L.new(img('col').outputs['Color'],mix.inputs[6]); mix.inputs[7].default_value=(*tint,1); L.new(mix.outputs[2],b.inputs['Base Color'])
    mr=nt.nodes.new('ShaderNodeMath'); mr.operation='MULTIPLY'; mr.inputs[1].default_value=rmul
    L.new(img('rough',True).outputs['Color'],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=bump
    L.new(img('nor',True).outputs['Color'],nm.inputs['Color']); L.new(nm.outputs['Normal'],b.inputs['Normal'])
    return m
def flat(name,col,rough=.5,metal=0,emit=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    else:
        no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=7
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough*.7; mr.inputs['To Max'].default_value=min(1,rough*1.35)
        nt.links.new(no.outputs['Fac'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],b.inputs['Roughness'])
    return m

asph=pbr('asph','asphalt',.25,(.55,.55,.58),.8)
conc=pbr('conc','concrete',.35,(.9,.88,.85),.6)
paint=flat('paint',(.72,.72,.70),.55)
yellow=flat('yellow',(.75,.48,.04),.55)
steel=flat('steel',(.30,.32,.34),.38,1)
white=flat('towerwhite',(.55,.55,.56),.45,.2)
lamp=flat('lamp',(1,.6,.25),emit=(1,.55,.2),es=25)

def box(name,size,loc,mat,bevel=0):
    x,y,z=[s/2 for s in size]
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat)
    o=bpy.data.objects.new(name,me); o.location=loc; sc.collection.objects.link(o)
    if bevel:
        md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=2
    return o
def curve(pts,r,mat):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    cu.materials.append(mat); o=bpy.data.objects.new('c',cu); sc.collection.objects.link(o); return o

# deck runs along +Y
box('deck',(20,1500,1.2),(0,600,-.6),asph)
for sx in (-1,1):
    box('edge',(.18,1500,.006),(sx*7.6,600,.004),paint)
    box('median_side',(.5,1500,.35),(sx*10.25,600,.17),conc,.05)
for sx in (-3.8,0,3.8):
    for i in range(0,125):
        box('dash',(.15,4,.006),(sx,-140+i*12,.004),paint)
# guard barrier and rail
for sx in (-1,1):
    for i in range(0,250):
        y=-140+i*6
        box('barrier',(.38,5.94,.62),(sx*8.9,y,.31),conc,.07)
        box('post',(.09,.09,.75),(sx*10.25,y,.72),steel,.01)
    for h in (.72,1.08):
        curve([(sx*10.25,-145,h),(sx*10.25,1360,h)],.05,steel)
# lamp posts
for i in range(0,26):
    y=-100+i*45
    for sx in (-1,1):
        curve([(sx*10.4,y,0),(sx*10.4,y,9.2),(sx*10.0,y,9.9),(sx*8.9,y,10.1)],.11,steel)
        box('head',(.75,.34,.16),(sx*8.7,y,10.08),steel,.05)
        box('glow',(.45,.22,.03),(sx*8.7,y,9.98),lamp)
# suspension towers, main cables, hangers
T=[230,830]; H=115
for ty in T:
    for sx in (-1,1):
        box('leg',(3.2,4.2,H+40),(sx*13.2,ty,(H-40)/2),white,.5)
    for z in (H-3,H*.62,-6):
        box('beam',(26,2.6,3.6),(0,ty,z),white,.3)
def cz(y):
    a,b=T
    if a<=y<=b:
        t=(y-(a+b)/2)/((b-a)/2); return 7+(H-7)*t*t
    d=(a-y) if y<a else (y-b); t=max(0,1-d/330); return 2+(H-2)*t**1.6
for sx in (-1,1):
    ys=[-100+i*8 for i in range(0,171)]
    curve([(sx*12.2,y,cz(y)) for y in ys],.42,steel)
    for y in range(-96,1260,16):
        if cz(y)>2.5: curve([(sx*12.2,y,0),(sx*12.2,y,cz(y))],.05,steel)
    box('girder',(1.2,1500,2.6),(sx*11.4,600,-1.6),white,.2)
# water
water=flat('water',(.012,.025,.032),.08)
nt=water.node_tree; b=nt.nodes['Principled BSDF']
for l in list(b.inputs['Roughness'].links): nt.links.remove(l)
b.inputs['Roughness'].default_value=.09
g=nt.nodes.new('ShaderNodeNewGeometry'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.09; n.inputs['Detail'].default_value=5
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=2
nt.links.new(g.outputs['Position'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
box('sea',(9000,9000,1),(0,800,-64.5),water)
# hazy far hills
hill=flat('hill',(.055,.07,.09),1,emit=(.23,.20,.23),es=.75)
def ridge(y,base,amp,x0,x1):
    n=320; xs=[x0+(x1-x0)*i/n for i in range(n+1)]
    v=[]; h=[]
    for i,x in enumerate(xs):
        e=math.sin(math.pi*i/n)**.5
        h.append(e*(base+amp*(.7*math.sin(x*.0032)+.24*math.sin(x*.0085+2)+.06*math.sin(x*.027+1))))
    for x,z in zip(xs,h): v+= [(x,y,-70),(x,y,-64+max(0,z))]
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]
    me=bpy.data.meshes.new('ridge'); me.from_pydata(v,[],f); me.materials.append(hill)
    sc.collection.objects.link(bpy.data.objects.new('ridge',me))
ridge(2600,90,45,-3600,-100); ridge(3000,115,55,-900,3800); ridge(2300,55,28,350,3000)

w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
bg=nt.nodes['Background']; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(A+'sky.hdr')
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
ROT=float(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 0
mp.inputs['Rotation'].default_value=(0,0,math.radians(ROT))
nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],e.inputs['Vector']); nt.links.new(e.outputs['Color'],bg.inputs['Color'])
bg.inputs['Strength'].default_value=1.0

cam=bpy.data.cameras.new('cam'); cam.lens=32; cam.dof.use_dof=False; cam.clip_end=20000
c=bpy.data.objects.new('cam',cam); sc.collection.objects.link(c); sc.camera=c
def aim(pos,tgt): c.location=pos; c.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
aim((-2.4,-14,1.15),(0.6,30,3.6))
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_denoising=True; cy.max_bounces=5; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
sc.view_settings.exposure=-.55
