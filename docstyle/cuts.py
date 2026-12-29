import sys,os,time
sys.path.insert(0,'/home/claude/real440/render'); os.chdir('/home/claude/real440/render')
from scenes import *
OUT='/home/claude/pole/cut'
def start(w,h,samples=40,hd=1.,rot=.2,expo=.25):
    hdri('studio_small_09','2k',hd,rot=rot); s=setup(w,h,samples,0.,expo); s.render.film_transparent=True; s.cycles.film_transparent_glass=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; return s
def shoot(name):
    s=bpy.context.scene; s.render.filepath=f'{OUT}/{name}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('CUT',name,round(time.time()-t),flush=True)
def lights():
    area((2.5,-3.5,3.2),(0,0,.8),1.6,260,(1,.97,.93)); area((-3,-1.5,2.2),(0,0,.8),1.,120); area((1,3.6,2.8),(0,0,.8),1.6,260); area((-2.5,3,2.),(0,0,.8),.6,90)
def cam(pos,look,lens,shift=(0,0)):
    c=camera(lens,64.); c.data.dof.use_dof=False; aim(c,V(pos),V(look)); return c
def only(objs):
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE'): o.hide_render=o not in objs
def rider():
    start(1300,1500); lights(); B,P=build(); add_rider(B)
    for m in bpy.data.materials:
        if 'screen' in m.name or 'fly' in m.name or m.name.startswith('glass'):
            t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); a=t.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(.8,.86,.9,1); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.05; x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.13; t.links.new(a.outputs[0],x.inputs[1]); t.links.new(g.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); print('GL',m.name)
 
    for n,p,l,le in (('riderA',(5.2,-3.3,.95),(.05,0,.93),92),('riderB',(5.6,2.9,.85),(.05,0,.93),94),('riderF',(7.2,-.9,.8),(.1,0,.93),108),('riderR',(-5.2,-3.0,1.5),(-.05,0,.92),90)): cam(p,l,le); shoot(n)
def side():
    start(1700,1200); lights(); B,P=build(); cam((0,-9,.72),(-.02,0,.66),205); shoot('side')
    sub=lambda *g:{o for k in g for o in P[k].children_recursive}
    al=set(bpy.data.objects); 
    fr=sub('frame','swing')-sub('peg1','peg-1'); only(fr); shoot('side_frame')
    ge=[k for k in P if k.startswith('eng')]; print('eng',ge,[o.name for o in B.children]); 
def brake():
    start(1200,1400); lights(); area((1.6,2.2,.9),(.7,0,.4),.5,60); B,P=build(); fw=[k for k in P if k in('fw','wf','front')]; print('w',fw,[o.name for o in bpy.data.objects if o.type=='EMPTY'])
    keep={o for o in P['fork'].children_recursive}|{o for e in bpy.data.objects if e.type=='EMPTY' and 'fw' in e.name for o in e.children_recursive}; only(keep); x=.735
    cam((x+1.0,3.6,.62),(x-.03,0,.42),150); shoot('brake')
def eng():
    start(1300,1500); M=mats(.02); e=engine(M,bare=True); area((.9,-1.6,1.3),(0,0,.5),.7,60,(1,.96,.9)); area((-1.1,.9,1.2),(0,0,.5),.8,70); area((-.9,-1.4,.6),(0,0,.4),.4,25); cam((-1.35,-2.6,1.0),(.0,0,.52),150); shoot('engine')
def parts():
    start(1200,1200); M=mats(.05); al=mat('cal','#b9bcbf',.38,.85,bump=.15); st=M['steel']; bk=mat('blk','#17181a',.42,0.); br=mat('brass','#b98a3a',.3,1.); ylw=mat('org','#d8881c',.5)
    area((.5,-.8,.7),(0,0,0),.4,14); area((-.6,-.4,.3),(0,0,0),.3,7); area((.2,.6,.5),(0,0,0),.4,10)
    R=empty('carb'); 
    lathe([(.0,-.055),(.021,-.055),(.021,-.05),(.030,-.05),(.032,-.045),(.028,-.04),(.028,.03),(.034,.035),(.038,.05),(.040,.058),(.034,.058),(.026,.03),(.021,-.05)],al,R,'X',seg=64)
    box((.062,.058,.050),al,R,(0,0,.018),bev=.008); lathe([(0,0),(.031,0),(.033,.004),(.033,.012),(.029,.017),(.012,.021),(.012,.030),(0,.030)],bk,R,'Z',(0,0,.043)); [bolt((s*.024,t*.024,.058),st,R,r=.0035,axis='Z') for s in(-1,1) for t in(-1,1)]
    box((.070,.060,.040),al,R,(0,0,-.048),bev=.007); box((.076,.066,.006),al,R,(0,0,-.027),bev=.002); [bolt((s*.032,-.031,-.024),st,R,r=.0035,axis='Z') for s in(-1,1)]; lathe([(0,0),(.010,0),(.010,-.008),(.006,-.012),(0,-.012)],br,R,'Z',(0,0,-.068),seg=6)
    lathe([(.006,-.034),(.021,-.034),(.023,-.036),(.023,-.043),(.021,-.045),(.006,-.045)],st,R,'Y',(.0,0,.005)); tube([(0,-.04,.028),(-.03,-.05,.055),(-.06,-.07,.10),(-.10,-.08,.12)],.0032,bk,R); tube([(-.035,-.02,-.04),(-.06,-.05,-.045),(-.09,-.07,-.03),(-.12,-.08,-.035)],.005,bk,R); lathe([(0,-.030),(.004,-.030),(.004,-.044),(.0055,-.044),(.0055,-.050),(0,-.050)],br,R,'Y',(.024,0,-.008))
    cam((.42,-1.1,.32),(-.012,0,.005),150); shoot('carb'); only(set())
    S=empty('sens'); k=box((.058,.030,.020),bk,S,(0,0,0),bev=.004); box((.050,.024,.003),mat('lbl','#cfd2d4',.5),S,(0,0,.0105),bev=.0008); plate([rrect(.026,.018,.004)],.030,bk,S,(.040,0,.002),axis='X'); box((.020,.021,.014),mat('hol','#050505',.7),S,(.0475,0,.002),bev=.002)
    [box((.006,.0016,.0016),br,S,(.056,y,.002),bev=.0003) for y in(-.006,-.002,.002,.006)]; lathe([(0,0),(.0085,0),(.0085,-.008),(.0070,-.009),(.0070,-.012),(.0092,-.013),(.0092,-.017),(.0070,-.018),(.0065,-.030),(.003,-.030),(.003,-.02),(0,-.02)],bk,S,'Z',(-.012,0,-.010)); lathe([(.0072,-.013),(.0096,-.0132),(.0100,-.015),(.0096,-.0168),(.0072,-.017)],ylw,S,'Z',(-.012,0,-.010))
    box((.024,.026,.007),bk,S,(-.038,0,-.004),bev=.003); lathe([(.0034,-.005),(.0062,-.005),(.0062,.005),(.0034,.005)],st,S,'Z',(-.041,0,-.004)); 
    cam((.30,-.62,.34),(.002,0,-.005),190); shoot('sensor'); only(set())
    E=empty('ecu'); box((.12,.09,.022),al,E,(0,0,0),bev=.004); [box((.10,.0025,.008),al,E,(0,-.034+i*.0085,.014),bev=.0006) for i in range(9)]; box((.075,.022,.018),bk,E,(0,-.055,0),bev=.003); box((.066,.004,.012),mat('hol2','#050505',.7),E,(0,-.0655,0),bev=.001); [box((.0014,.004,.0014),br,E,(-.029+i*.0053,-.068,z),bev=.0002) for i in range(12) for z in(-.003,.003)]; [lathe([(.004,-.003),(.008,-.003),(.008,.003),(.004,.003)],al,E,'Z',(s*.066,t*.03,-.006)) for s in(-1,1) for t in(-1,1)]
    cam((.35,-.85,.55),(0,-.005,0),165); shoot('ecu')
def pole():
    s=start(700,1700,48); s2=N('stripe'); tc=s2.add('ShaderNodeTexCoord'); w=s2.add('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=3.2; r=s2.add('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; r.color_ramp.elements[0].color=(.55,.015,.012,1); r.color_ramp.elements[1].position=.5; r.color_ramp.elements[1].color=(.85,.85,.85,1); s2.ln(tc.outputs['Object'],w.inputs['Vector']); s2.ln(w.outputs[0],r.inputs[0]); s2.ln(r.outputs[0],s2.b.inputs['Base Color'])
    lathe([(0,0),(.055,0),(.055,1.05),(.045,1.07),(0,1.07)],s2.m,None,'Z',seg=64); lathe([(max(0,.13*math.sin(i/40*pi)),1.19-.13*math.cos(i/40*pi)) for i in range(41)],mat('mir','#ffffff',.02,1.,var=0.,rvar=0.),None,'Z',seg=96)
    area((1.5,-2,2),(0,0,.8),.8,60); cam((.0,-5.5,.95),(0,0,.66),130); shoot('pole')
def snow():
    import numpy as np
    from mathutils import noise as nz
    hdri('kloofendal_48d_partly_cloudy_puresky','4k',.38,rot=3.6); s=setup(1500,2300,40,0.,-.1); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'
    n=420; g=[]
    for i in range(n):
        y=.55*(1.0168**i)-2.0; row=[]
        for j in range(n):
            x=(j/(n-1)-.5)*(8+max(0,y)*1.5); p=V((x*.55+y*.16,y*.20-x*.06,0)); z=.30*nz.fractal(p*1.3,1.,2.,5)+.12*abs(nz.noise(V((x*2.2+y*.7,y*.7,3))))**.7+.012*nz.noise(V((x*9,y*4,7))); row.append((x,y,z*min(1.6,.35+y*.05)))
        g.append(row)
    sm=N('snow'); sm.b.inputs['Base Color'].default_value=(.86,.90,.96,1); sm.b.inputs['Roughness'].default_value=.55; t=sm.add('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; b=sm.add('ShaderNodeBump',i_Strength=.35,i_Distance=.01); sm.ln(t.outputs[0],b.inputs['Height']); sm.ln(b.outputs[0],sm.b.inputs['Normal'])
    surf(g,sm.m); l=bpy.data.lights.new('sun','SUN'); l.energy=4.6; l.angle=.01; l.color=(1,.90,.76); o=link(bpy.data.objects.new('sun',l)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V((-.80,-.55,-.155)).to_track_quat('-Z','Y')
    c=camera(24,16.); c.data.dof.use_dof=False; aim(c,V((0,-1.6,1.15)),V((0,6,1.75))); shoot('snow')
for a in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); import lib; lib._M.clear(); globals()[a]()
