import bpy, math, sys, random, time
from mathutils import Vector, Matrix
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
src=open('/home/claude/h2r/bridge.py').read()
A='/home/claude/h2r/assets/'
exec(src[src.index('def pbr('):src.index("asph=pbr(")])      # pbr(), flat()
exec(src[src.index('def box('):src.index('# deck runs')])      # box(), curve()
MD=A+'models/'; _c={}
def put(a,loc,rot=0,s=1,only=None,rx=0,ry=0,skip=(),sx=1):
    """place a Poly Haven model; repeats share mesh data"""
    if a not in _c:
        b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MD}{a}/{a}.gltf'); bpy.context.view_layer.update()
        n=[o for o in bpy.data.objects if o not in b]; _c[a]=[(o.name,o.data,o.matrix_world.copy()) for o in n if o.type=='MESH' and not o.name.startswith('Icosphere')]
        for o in n: bpy.data.objects.remove(o)
    T=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X')@Matrix.Scale(s,4)@Matrix.Diagonal((sx,1,1,1))
    for nm,d,m in _c[a]:
        if only and not any(k in nm for k in only): continue
        if any(k in nm for k in skip): continue
        o=bpy.data.objects.new(nm,d); sc.collection.objects.link(o); o.matrix_world=T@m
floor=pbr('floor','gfloor',.45,(.85,.85,.9),1.3,.5); wall=pbr('wall','gwall2',.3,(.55,.57,.62),.9)
metal=pbr('metal','gmetal',.5,(.35,.37,.42),.8)
steel=flat('steel',(.30,.31,.33),.34,1); dsteel=flat('dsteel',(.06,.065,.075),.42,.8); board=flat('board',(.035,.045,.065),.5,.3)
orange=flat('orange',(.75,.16,.015),.4); wood=flat('wood',(.20,.105,.05),.55); black=flat('blk',(.012,.012,.013),.5); bulb=flat('bulb',(1,.7,.4),emit=(1,.62,.3),es=30)
H=3.7
box('floor',(12,12,.1),(0,0,-.05),floor); box('back',(12,.2,H),(0,4.6,H/2),wall)
for sx in(-1,1): box('side',(.2,12,H),(sx*4.9,0,H/2),wall)
box('ceil',(12,12,.1),(0,0,H+.3),metal)
for y in(-2.5,0,2.5): box('beam',(10,.16,.26),(0,y,H+.1),dsteel,.01)
for x in(-4.7,4.7,.35): box('col',(.18,.18,H),(x,4.42,H/2),dsteel,.01)
# roller door, lifted a little, dawn light under it
put('rollershutter_door',(2.45,4.5,.24),0,1.12,only=['rollershutter_door'],skip=['graffiti'],sx=2.5)
box('sill',(2.8,.1,.05),(2.45,4.5,.02),dsteel)
# workbench and tool board
box('top',(3.5,.72,.07),(-2.05,4.08,.92),wood,.008); box('shelf',(3.4,.6,.03),(-2.05,4.1,.28),dsteel)
for x in(-3.72,-2.05,-.38):
    for y in(3.78,4.38): box('leg',(.07,.07,.89),(x,y,.445),dsteel,.006)
box('board',(3.5,.04,1.35),(-2.05,4.47,1.95),board,.006)
for x in(-3.8,-.3): box('bf',(.05,.07,1.42),(x,4.45,1.95),orange,.006)
for z in(1.25,2.65): box('bf',(3.55,.07,.05),(-2.05,4.45,z),orange,.006)
Y=4.43
for i in range(9): put('combination_wrench',(-3.58+i*.105,Y,2.28-.16*(.62+i*.055)),0,.62+i*.055,rx=90)
for i in range(4): put('ratchet_wrench',(-2.5+i*.11,Y,2.25),0,1.15-.1*i)
for i in range(3): put('adjustable_wrench',(-1.95+i*.13,Y,2.15),0,1.25-.18*i)
for i in range(2): put('cross_pein_hammer',(-1.46+i*.17,Y,2.2),0,1.3-.15*i)
for i in range(3): put('pliers',(-1.08+i*.14,Y,2.28),0,1.25-.1*i)
put('pipe_wrench',(-.55,Y,2.2),0,1.25)
for i in range(8): put('screwdriver' if i%2 else 'flathead_screwdriver',(-3.55+i*.1,Y,1.66),0,1.1-.03*(i%3),rx=180)
put('rusted_hacksaw',(-2.3,Y,1.72),0,1.1); put('tongue_groove_pliers',(-1.72,Y,1.72),0,1.1,rx=90)
for i in range(5): put('combination_wrench',(-1.42+i*.1,Y,1.66),0,.55+.04*i,rx=90)
put('Drill_01',(-.72,Y-.02,1.58),0,1.35); 
for i in range(40):   # pegs
    x=-3.62+ (i%20)*.165; z=2.47 if i<20 else 1.86
    curve([(x,4.45,z),(x,4.40,z)],.004,steel)
B=.955
put('metal_toolbox',(-3.35,4.08,B),18,1); put('bench_vice_01',(-.75,3.95,B),180,1); put('small_oil_can_01',(-2.85,3.95,B),40)
put('oil_tin',(-2.62,4.2,B),-20); put('lubricant_spray',(-2.45,4.1,B)); put('spray_paint_bottles',(-2.2,4.22,B),10,only=['dirty'])
put('clipboard',(-1.95,3.95,B),25); put('retro_multimeter',(-1.45,4.15,B),15); put('desk_lamp_arm_01',(-1.2,4.15,B+.09),120)
put('plastic_crate_01',(-3.2,4.1,.3),5); put('cardboard_box_01',(-2.5,4.1,.3),80); put('metal_jerrycan',(-1.7,4.1,.295),10); put('plastic_crate_01',(-1.0,4.1,.3),-4)
# around the room
put('tool_cart',(-2.55,1.1,0),65,1); put('metal_tool_chest',(-2.5,1.1,.96),65,.85) 
put('portable_welding_cart',(3.9,3.2,0),-35); put('drill_press_01',(-4.2,2.6,.8),90,1.1); box('dpst',(.55,.6,.8),(-4.25,2.6,.4),dsteel,.01)
put('steel_frame_shelves_03',(4.45,.6,0),-90,.95); put('barrel_03',(4.25,2.1,0),30); put('Barrel_01',(3.75,1.75,0),100); put('korean_fire_extinguisher_01',(.3,4.2,0),0)
for i,(x,y,z,r) in enumerate([(2.95,3.9,.1,0),(2.97,3.88,.27,0),(2.93,3.92,.44,0)]): put('old_tyre',(x-2.6+.0,y-.0,z),r,1,rx=90) if False else None
for z in(.09,.26,.43): put('old_tyre',(-3.9,.1,z),z*300,1.05,rx=90)
put('metal_stool_01',(-1.35,2.55,0),20,.62); put('cardboard_box_01',(4.45,.3,2.2),80); put('power_box_01',(4.72,2.9,1.6),-90)
# floor clutter in front
put('metal_toolbox',(1.55,-1.05,0),-28,1.1); put('combination_wrench',(1.15,-1.35,.012),70,1); put('ratchet_wrench',(1.28,-1.2,.02),0,1,rx=90)
put('combination_wrench',(1.0,-1.22,.012),35,.8); put('small_oil_can_01',(1.92,-1.35,0),200,1); put('metal_stool_01',(-1.55,-.9,0),0,.55)
put('cross_pein_hammer',(-1.5,-.92,.505),60,1,rx=90); put('metal_jerrycan',(2.1,.2,0),50); put('old_tyre',(-1.95,-.35,.09),10,1.08,rx=90)
put('wall_clock',(-4.3,4.47,2.6),0,1.5)
# lift table: platform, chock, scissor legs, base
def lift(cx,cy,rot,h=.46):
    R=bpy.data.objects.new('lift',None); sc.collection.objects.link(R); ob=[]
    ob+=[box('plat',(.62,2.35,.05),(0,0,h-.025),dsteel,.008), box('tread',(.54,2.25,.006),(0,0,h+.001),steel,.002)]
    for s_ in(-1,1):
        ob+=[box('rail',(.035,2.35,.075),(s_*.32,0,h-.03),orange,.008), box('base',(.06,1.9,.05),(s_*.27,0,.03),dsteel,.008)]
        for d in(-1,1):
            b=box('leg',(.035,1.62,.06),(s_*(.25 if d>0 else .2),0,h/2),orange,.008); b.rotation_euler=(d*math.atan2(h-.12,1.56),0,0); ob.append(b)
        ob.append(box('chock',(.03,.34,.20),(s_*.09,.84,h+.10),dsteel,.01))
    ob.append(curve([(0,-.5,.09),(0,.25,h-.1)],.03,steel))
    for o in ob: o.parent=R
    R.location=(cx,cy,0); R.rotation_euler=(0,0,math.radians(rot)); return R
# lamps
def lamp(x,y,z,e,ang=75):
    put('hanging_industrial_lamp',(x,y,z+1.34),0,1)
    L=bpy.data.lights.new('spot','SPOT'); L.energy=e; L.color=(1,.74,.46); L.spot_size=math.radians(ang*2); L.spot_blend=.7; L.shadow_soft_size=.16
    o=bpy.data.objects.new('spot',L); o.location=(x,y,z+.03); sc.collection.objects.link(o)
lamp(.1,0,2.35,900); lamp(-2.05,3.3,2.75,620); lamp(2.6,2.6,2.8,330) 
def soft(loc,tgt,size,e,col):
    L=bpy.data.lights.new('s','AREA'); L.shape='RECTANGLE'; L.size,L.size_y=size; L.energy=e; L.color=col
    o=bpy.data.objects.new('s',L); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); o.visible_camera=False
soft((2.9,5.4,.35),(1.6,0,.1),(3,.5),1500,(.55,.72,1)); soft((4.3,-3.2,2.9),(.2,.4,.7),(2.5,.7),230,(.55,.7,1)); soft((-4.2,-2.4,2.2),(0,0,.6),(1.6,.7),150,(1,.55,.25))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
# half built bike on a paddock stand
exec(open('/home/claude/h2r/bike.py').read())
STRIP={46,47,49,48,50,52,54,61,96,120,122,123,124,125,126,168,21}
def strip(ids):
    for o in list(bpy.data.objects):
        if o.name.startswith('Object_') and int(o.name.split('_')[1].split('.')[0]) in ids: bpy.data.objects.remove(o)
        elif o.name.startswith(('wing','ep')): bpy.data.objects.remove(o)
cam=bpy.data.cameras.new('cam'); c=bpy.data.objects.new('cam',cam); sc.collection.objects.link(c); sc.camera=c
def aim(pos,tgt): c.location=pos; c.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; cy=sc.cycles; cy.use_denoising=True; cy.max_bounces=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.sample_clamp_indirect=4
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'
