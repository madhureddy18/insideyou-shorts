# python film.py <shot> <f0> <f1> <outdir> <W> <H> <samples>     frames are 24 fps, counted from 0 inside the shot
import sys,time,json,os,math,random
ID,F0,F1,OUT,W,HH,SMP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7])
B='/home/claude/h2r/'; SH=json.load(open(B+'shots.json'))[ID]; N=max(2,SH['n']); STEP=SH.get('step',1); SET=SH['set']; P=SH.get('p',{}); FPS=24
import bpy; from mathutils import Vector,Matrix
TOUR=P.get('tour')
if TOUR: KEEP={98,99,100,101}; BODY=(.20,.26,.24); NOWINGS=1
if SET=='bridge': sys.argv=['x','--','285']; exec(open(B+'bridge.py').read())
elif SET=='garage': exec(open(B+'garage.py').read()); B='/home/claude/h2r/'
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; _s=open(B+'bridge.py').read(); A=B+'assets/'
    exec(_s[_s.index('def pbr('):_s.index("asph=pbr(")]); exec(_s[_s.index('def box('):_s.index('# deck runs')])
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.10
    cam=bpy.data.cameras.new('cam'); c=bpy.data.objects.new('cam',cam); sc.collection.objects.link(c); sc.camera=c
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.max_bounces=6
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
if SET!='bridge': exec(open(B+'bike.py').read()) if SET!='garage' else None
else: exec(open(B+'bike.py').read()); B='/home/claude/h2r/'
exec(open(B+'rider.py').read())
random.seed(5); cy=sc.cycles
ORANGE=(1,.145,.01); rad=math.radians
def e(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def lerp(a,b,x): return a+(b-a)*x
def seg(t,a,b): return max(0,min(1,(t-a)/(b-a)))
def nz(t,s,f): return math.sin(t*f*6.283+s*1.7)*.5+math.sin(t*f*2.37*6.283+s*4.1)*.3+math.sin(t*f*5.1*6.283+s*9.2)*.2
K=[c]
def em(name='e',parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); sc.collection.objects.link(o); o.location=loc; o.parent=parent; return o
def an(*o): K.extend(x for x in o if x not in K); return o[0]
def emit(name,col,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*[x*.3 for x in col],1); b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=s; return m
def setem(m,col,s): b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=s
def area(loc,tgt,size,en,col,parent=None):
    L=bpy.data.lights.new('s','AREA'); L.shape='RECTANGLE'; L.size,L.size_y=size; L.energy=en; L.color=col
    o=bpy.data.objects.new('s',L); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); o.visible_camera=False; o.parent=parent; return L
def mesh(name,v,f,mat,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def lathe(name,prof,mat,n=64,a0=0,a1=360,smooth=True):
    full=abs(a1-a0)>=360; m=n if full else n+1; v=[];f=[]
    for i in range(m):
        t=rad(a0+(a1-a0)*i/n); v+=[(r*math.cos(t),r*math.sin(t),z) for r,z in prof]
    k=len(prof)
    for i in range(n):
        j=(i+1)%m
        for q in range(k-1): f.append((i*k+q,j*k+q,j*k+q+1,i*k+q+1))
    o=mesh(name,v,f,mat,smooth); 
    if smooth: o.modifiers.new('es','EDGE_SPLIT').split_angle=rad(35)
    return o
def gear(r,teeth,th,mat,bore=.0):
    v=[];f=[];h=1.9*r/teeth*1.1; prof=[]
    for i in range(teeth):
        for fr,rr in((-.25,r-h),(-.13,r+h*.7),(.13,r+h*.7),(.25,r-h)): a=2*math.pi*(i+fr)/teeth; prof.append((rr*math.cos(a),rr*math.sin(a)))
    n=len(prof); b=bore or r*.28
    for z in(-th/2,th/2): v+=[(x,y,z) for x,y in prof]+[(b*math.cos(math.atan2(y,x)),b*math.sin(math.atan2(y,x)),z) for x,y in prof]
    for i in range(n):
        j=(i+1)%n; f+=[(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),(j,i,n+i,n+j),(2*n+i,2*n+j,3*n+j,3*n+i)]
    o=mesh('gear',v,f,mat); bv=o.modifiers.new('b','BEVEL'); bv.width=th*.05; bv.limit_method='ANGLE'; return o
def ball(r,mat,loc=(0,0,0),sub=2):
    k=('b',round(r,4),mat.name,sub)
    if k not in _bm:
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); me=bpy.data.meshes.new('ball'); bm.to_mesh(me); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); _bm[k]=me
    o=bpy.data.objects.new('ball',_bm[k]); o.location=loc; sc.collection.objects.link(o); return o
_bm={}
def glb(n,mat=None):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'/home/claude/obj/{n}.glb'); bpy.context.view_layer.update(); R=em(n); out=[]
    for o in [o for o in bpy.data.objects if o not in b and o is not R]:
        if o.type=='MESH' and not o.name.startswith('Ico'):
            m=o.matrix_world.copy(); o.parent=R; o.matrix_parent_inverse=Matrix(); o.matrix_basis=m; out.append(o)
            if mat: o.data.materials.clear(); o.data.materials.append(mat)
    for o in [o for o in bpy.data.objects if o not in b and o is not R and o not in out]: bpy.data.objects.remove(o)
    return R,out
def image_plane(tex,w,h,alpha=False,rough=.6):
    m=bpy.data.materials.new('img'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(B+'tex/'+tex); nt.links.new(i.outputs['Color'],b.inputs['Base Color'])
    if alpha: nt.links.new(i.outputs['Alpha'],b.inputs['Alpha'])
    me=bpy.data.meshes.new('pl'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for k,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[k].uv=q
    me.materials.append(m); o=bpy.data.objects.new('pl',me); sc.collection.objects.link(o); return o,i,b
cam.dof.use_dof=True
def look(pos,tgt,lens,focus=None,fs=4.,shake=0,t=0,roll=0):
    pos=Vector(pos)+Vector((nz(t,5,3.1),nz(t,9,2.6),nz(t,6,3.7)))*shake; tgt=Vector(tgt)+Vector((nz(t,7,2.3),0,nz(t,8,2.9)))*shake*1.2
    c.location=pos; c.rotation_mode='QUATERNION'; q=(tgt-pos).to_track_quat('-Z','Y')
    if roll: from mathutils import Quaternion; q=q@Quaternion((0,0,1),rad(roll))
    c.rotation_quaternion=q; cam.lens=lens; cam.dof.focus_distance=(Vector(focus if focus is not None else tgt)-pos).length; cam.dof.aperture_fstop=fs; cam.clip_start=.01
# ---------- bike ----------
GR=dict(engine={115,116,117,118,143,144,145,128,152,154},exhaust={87,89},front={7,9,11,13,15,17,18,19,21,23,25,26,27,28,29,31,33,35,37,39,10,103,105,107,109},
 tail={61,96,137,157,156},tank={120,122,123,124,125,126,168},body={46,47,49,48,50,52,54,147,113,51},rearw={63,65,66,67,68,69,71,73,75,77,79,81,91,92})
def oid(o):
    try: return int(o.name.split('_')[1].split('.')[0]) if o.name.startswith('Object_') else -1
    except Exception: return -1
def bike(rider=False):
    global root,fw,rw,RID; root,fw,rw=load_bike(); RID=load_rider(root) if rider else []; an(root,fw,rw)
def parts():
    """regroup the bike under movable empties"""
    G={k:an(em('g_'+k,root)) for k in list(GR)+['frame','rest','wings']}
    for o in list(bpy.data.objects):
        if o.parent is not root or o.type=='EMPTY' or o in RID: continue
        k='frame' if o.name.startswith('trel') else 'wings' if o.name.startswith(('wing','ep')) else next((g for g,s in GR.items() if oid(o) in s),'rest'); o.parent=G[k]
    G['fw'],G['rw']=fw,rw; G['fw0'],G['rw0']=fw.location.copy(),rw.location.copy(); return G
def hide(G,keep):
    def rec(o,h):
        o.hide_render=h
        for q in o.children: rec(q,h)
    for k in list(GR)+['frame','rest','wings']: rec(G[k],k not in keep)
    rec(fw,'front' not in keep); rec(rw,'rearw' not in keep)
# ---------- bridge ride ----------
def ride(t,y0,V=105.5,x=-1.9,lean=0,pitch=0,yaw=0,amp=1):
    y=y0+V*t; root.location=(x+.05*nz(t,1,.5)*amp,y,.004*nz(t,2,6)*amp); root.rotation_euler=(.004*nz(t,3,5)*amp+rad(pitch),rad(1.2)*nz(t,4,.6)*amp+rad(lean),rad(yaw)); fw.rotation_euler=rw.rotation_euler=(-min(2.45*24,V/.29)*t,0,0); rig.location=(x,y,0); return Vector((x,y,0))
def ridelights():
    global rig; rig=an(em('rig')); area((4.6,.8,3.0),(0,0,.6),(4,1.2),230,(1,.70,.42),rig); area((-4.2,.6,3.8),(0,0,.7),(4.5,.7),150,(.72,.84,1),rig)
# ---------- studio ----------
def studio(floor=True,key=1.,tint=(1,.72,.46)):
    if floor: box('floor',(40,40,.1),(0,0,-.05),flat('fl',(.018,.02,.025),.32,.2))
    area((2.6,-1.2,2.8),(0,0,.5),(1.6,.5),90*key,tint); area((-2.8,1.0,2.0),(0,0,.4),(.5,2.2),110*key,(.45,.66,1)); area((0,2.6,2.6),(0,0,.4),(3,.3),90*key,(.9,.95,1)); area((.3,-3.2,1.0),(0,0,.4),(2.4,.8),14*key,(1,1,1))
ALU=lambda: M('alu',(.72,.73,.75),1,.20); DSTEEL=lambda: M('dst',(.16,.165,.18),1,.30)
def impeller(mat=None,s=.0103):
    R,o=glb('imp',mat or ALU()); R.scale=(s,)*3; 
    for q in o: q.modifiers.new('es','EDGE_SPLIT').split_angle=rad(40); q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
    return R,o
AIRB=(.03,.26,1)
def heat(x):  # 0 blue, .6 orange, 1 white-hot
    a,b,cx=Vector(AIRB),Vector((1,.16,.01)),Vector((1,.34,.05)); return tuple(a.lerp(b,min(1,x/.6)) if x<.6 else b.lerp(cx,(x-.6)/.4))
def intercooler():
    R=em('ic'); m1=M('fin',(.55,.56,.58),1,.35); m2=M('tank',(.42,.43,.45),1,.28); o=[]
    for i in range(46): o.append(box('f',(.010,.20,.52),(-.52+i*.0232,0,.30),m1))
    for z in range(9): o.append(box('t',(1.08,.15,.022),(0,0,.07+z*.058),m2,.004))
    for s in(-1,1): o+=[box('end',(.16,.24,.58),(s*.62,0,.30),m2,.04),curve([(s*.62,0,.5),(s*.80,-.06,.56),(s*.92,-.25,.58)],.065,m2)]
    for q in o: q.parent=R
    return R
def cylinder_set(nd=150):
    """cutaway cylinder; returns update(phase 0..1, fill 0..1, hot 0..1, flash)"""
    liner=M('liner',(.50,.51,.53),1,.33); dk=M('dk',(.10,.105,.115),1,.35); pis=M('pis',(.72,.72,.73),1,.25)
    lathe('lin',[(.50,0),(.50,1.62),(.66,1.62),(.66,0),(.50,0)],liner,64,20,160); 
    for s in(0,1): q=box('cut',(.16,.006,1.62),(0,0,0),dk); a=rad(20 if s else 160); q.location=(.58*math.cos(a),.58*math.sin(a),.81); q.rotation_euler=(0,0,a)
    for i in range(7): lathe('fin',[(.66,.18+i*.2),(.80,.18+i*.2),(.80,.21+i*.2),(.66,.21+i*.2)],dk,48,20,160)
    lathe('head',[(0,1.64),(.66,1.64),(.66,1.95),(0,1.95)],dk,64,8,172)
    pz=an(em('p')); q=lathe('pst',[(0,.02),(.30,.02),(.34,-.0),(.49,0),(.49,-.05),(.47,-.055),(.47,-.075),(.49,-.08),(.49,-.12),(.47,-.125),(.47,-.145),(.49,-.15),(.49,-.36),(0,-.36)],pis,64); q.parent=pz
    rod=box('rod',(.13,.09,1.2),(0,0,-.85),liner,.02); rod.parent=pz
    V=[]
    for s in(-1,1):
        v=an(em('v')); q=lathe('val',[(0,0),(.17,0),(.18,.02),(.05,.09),(.026,.16),(.026,.75),(0,.75)],pis,32); q.parent=v; v.location=(s*.23,.05,1.60); V.append(v)
    plug=curve([(0,.05,1.95),(0,.05,1.60)],.035,M('plug',(.8,.8,.78),0,.4))
    air=emit('air',AIRB,1.5); D=[]
    for i in range(nd):
        r=.43*math.sqrt(random.random()); a=random.random()*6.283; o=an(ball(.021,air,sub=2)); D.append((o,r*math.cos(a),r*math.sin(a),random.random(),random.random()))
    fl=bpy.data.lights.new('fl','POINT'); fl.color=(1,.5,.18); fl.energy=0; fl.shadow_soft_size=.15; lo=bpy.data.objects.new('fl',fl); lo.location=(0,-.1,1.35); sc.collection.objects.link(lo)
    fb=emit('fire',(1,.35,.06),0); fo=an(ball(.2,fb,(0,0,1.35),3)); 
    def up(top,fill,hot,flash,t,openv=0):
        pz.location=(0,0,top); V[0].location.z=1.60-.16*openv; V[1].location.z=1.60
        for o,x,y,z,k in D:
            vis=1 if k<fill else 0; o.scale=(vis or 1e-4,)*3; j=.012*(1+3*hot); zz=top+.05+z*(1.56-top-.05); g=seg(fill,k-.0,k+.10) if openv else 1
            o.location=(lerp(-.23,x,g)+j*nz(t,k*50,6),lerp(.05,y,g)+j*nz(t,k*90,7),lerp(1.60,zz,g)+j*nz(t,k*70,6.5))
        setem(air,heat(hot),1.5+1.3*hot); fl.energy=900*flash; setem(fb,(1,.4,.08),40*flash); fo.scale=(max(1e-4,1.7*flash),max(1e-4,1.7*flash),max(1e-4,flash*.55)); fo.location=(0,0,1.45)
    return up
def shards(mat,n=9):
    R,o=impeller(mat); src=o[0]; bpy.context.view_layer.update(); mw=src.matrix_world.copy(); me=src.data; vs=[mw@v.co for v in me.vertices]; S=[([],[],{}) for _ in range(n)]
    for p in me.polygons:
        q=sum((vs[i] for i in p.vertices),Vector())/len(p.vertices); k=int(((math.atan2(q.y,q.x)+.18*math.sin(q.z*30))/6.2832+1)%1*n)%n; v,f,d=S[k]; idx=[]
        for i in p.vertices:
            if i not in d: d[i]=len(v); v.append(vs[i])
            idx.append(d[i])
        f.append(idx)
    out=[]
    for v,f,_ in S:
        cc=sum(v,Vector())/len(v); o_=an(mesh('sh',[x-cc for x in v],f,mat,True)); o_.location=cc; o_.modifiers.new('es','EDGE_SPLIT').split_angle=rad(35); out.append((o_,cc))
    bpy.data.objects.remove(src); return out
def casing(mat,a0=0,a1=360,out=False):
    o=lathe('case',[(.50,-.02),(.62,.03),(.70,.15),(.66,.28),(.52,.34),(.36,.36),(.30,.44),(.26,.44),(.26,.33),(.44,.29),(.54,.24),(.58,.15),(.53,.07),(.44,.03),(.44,-.02),(.50,-.02)],mat,72,a0,a1)
    st=ALU()
    for i in range(16):
        a=a0+12+i*(a1-a0-24)/15 if a1-a0<360 else i*22.5; q=lathe('bolt',[(0,.05),(.022,.05),(.022,0)],st,6,smooth=False); q.parent=o; q.location=(.60*math.cos(rad(a)),.60*math.sin(rad(a)),.283)
    if out: q=curve([(.0,.60,.15),(.35,.60,.15),(.62,.60,.17),(.80,.60,.22)],.115,mat); q.parent=o; q=curve([(.80,.60,.22),(.86,.60,.24)],.145,st); q.parent=o
    return o
def sparks(n,org,spread,mat):
    L=[]
    for i in range(n): o=an(ball(.006,mat,sub=1)); d=Vector((random.gauss(0,1)*spread[0],random.gauss(0,1)*spread[1],abs(random.gauss(0,1))*spread[2])); L.append((o,d,random.random()))
    def up(t,on=1,life=.55):
        for o,d,k in L:
            a=((t+k*life)%life); o.location=Vector(org)+d*a+Vector((0,0,-4.0*a*a)); s=(1-a/life)*on; o.scale=(max(s,1e-4),)*3
    return up
def bikepose(loc=(.1,0,.462),rot=118): root.location=loc; root.rotation_euler=(0,0,rad(rot))
exec(open(B+'shotdefs.py').read())
pose=globals()['s_'+SH.get('fn',ID)]()
# ---------- render ----------
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.fps=24
for o in bpy.data.objects:
    if o.type=='MESH' and o.parent and o.parent in globals().get('SPIN',[globals().get('fw'),globals().get('rw')]): o.cycles.use_motion_blur=True; o.cycles.motion_steps=3
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
sc.render.resolution_x,sc.render.resolution_y=W,HH; cy.samples=SMP; cy.sample_clamp_indirect=4; sc.render.use_persistent_data=True; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
os.makedirs(OUT,exist_ok=True); ALLK=[o for o in K if o is not None]
frames=[f for f in range(F0,F1+1) if f%STEP==0]
if P.get('still'): frames=[int(P['still'])]
for f in frames:
    fn=f'{OUT}/{ID}_{f:04d}.jpg'
    if os.path.exists(fn): continue
    t0=time.time()
    for o in ALLK: o.animation_data_clear()
    cam.animation_data_clear()
    for g in(f-1,f+1,f):
        pose(g/(N-1),g/FPS)
        for o in ALLK:
            o.keyframe_insert('location',frame=g+10); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=g+10); o.keyframe_insert('scale',frame=g+10)
        cam.keyframe_insert('lens',frame=g+10); cam.dof.keyframe_insert('focus_distance',frame=g+10)
    sc.frame_set(f+10); sc.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',ID,f,round(time.time()-t0,1),flush=True)
