# every s_<id>() builds its set and returns pose(u 0..1, t seconds)
def ridecam(y0,co0,co1,lo0,lo1,l0,l1=None,V=105.5,fs=4.5,shake=.018,lean=0,pitch=0,focus=(0,.1,.8),yaw=0,ez=True):
    bike(True); ridelights(); l1=l1 or l0; A0,A1,Bq,B1=map(Vector,(co0,co1,lo0,lo1))
    def p(u,t):
        k=e(u) if ez else u; q=ride(t,y0,V,lean=lean,pitch=pitch(u) if callable(pitch) else pitch,yaw=yaw(u) if callable(yaw) else yaw)
        look(q+A0.lerp(A1,k),q+Bq.lerp(B1,k),lerp(l0,l1,k),q+Vector(focus),fs,shake,t)
    return p
# ---- bridge
def s_side(): return ridecam(P.get('y',0),(-3.0,2.9,.62),(-3.1,-.4,.72),(.12,.12,.72),(.12,.02,.70),39,fs=4.5)
def s_side2(): return ridecam(P.get('y',300),(-2.2,1.9,1.15),(-2.5,.5,.95),(0,.15,.85),(0,.1,.85),40)
def s_tyre(): return ridecam(P.get('y',500),(-1.15,-1.75,.26),(-1.05,-1.35,.30),(0,-.62,.34),(0,-.66,.32),42,fs=2.8,focus=(-.1,-.69,.3))
def s_ftyre(): return ridecam(P.get('y',350),(-.95,1.9,.22),(-1.05,1.55,.26),(0,.72,.34),(0,.70,.36),42,fs=2.8,focus=(-.05,.72,.3))
def s_chase(): return ridecam(P.get('y',742),(1.25,-4.1,.62),(.70,-3.35,.97),(-.1,2.6,.62),(-.1,2.6,.62),27)
def s_helmet(): return ridecam(P.get('y',250),(-1.25,1.55,1.12),(-1.35,1.05,1.15),(0,.34,1.16),(0,.34,1.16),62,fs=2.8,focus=(-.05,.45,1.2))
def s_lowfront(): return ridecam(P.get('y',300),(.75,4.6,.30),(.45,3.1,.42),(0,.2,.72),(0,.2,.72),46)
def s_over(): return ridecam(P.get('y',560),(.55,-1.55,1.62),(.15,-1.25,1.52),(0,2.5,.95),(0,2.5,.95),24,fs=8)
def s_lean(): return ridecam(200,(-2.4,3.6,.45),(-2.1,2.5,.55),(0,0,.62),(0,0,.60),38,V=42,lean=-38,yaw=lambda u:0 if u<.55 else 9*math.sin(seg(u,.55,1)*math.pi),shake=.012)
def s_launch():
    return ridecam(100,(-2.6,1.6,.5),(-3.4,-1.4,.6),(0,.1,.75),(0,.5,.75),36,V=70,pitch=lambda u:9*math.sin(seg(u,.18,.95)*math.pi)**1.0,shake=.02)
def s_away(): 
    bike(True); ridelights()
    def p(u,t): q=ride(t,613,26); look((-3.3,606,.9),q+Vector((0,0,.95)),lerp(38,95,e(u)),None,6,.004,t)
    return p
def s_dash():
    bike(True); ridelights()
    for o in RID: o.hide_render=True
    o,i,b=image_plane('d340.png',.19,.12,rough=.35); b.inputs['Emission Strength'].default_value=2.6; i2=i; b.id_data.links.new(i.outputs['Color'],b.inputs['Emission Color'])
    o.parent=root; o.location=(0,.50,1.0); o.rotation_euler=(rad(48),0,0); bz=box('bz',(.225,.145,.03),(0,0,-.018),M('bz',(.01,.01,.011),.1,.4),.012); bz.parent=o
    im={v:bpy.data.images.load(B+f'tex/d{v}.png',check_existing=True) for v in range(340,402)}; a,z=P.get('v',[340,400])
    def p(u,t):
        q=ride(t,P.get('y',420)); i.image=im[max(340,min(401,int(round(lerp(a,z,u)))))]; look(q+Vector((.03,-.10,1.30)),q+Vector((0,.72,1.0)),29,q+Vector((0,.50,1.0)),5,.006,t)
    return p
def s_hero():
    bike(False); root.rotation_euler=(0,0,rad(150)); root.location=(1.15,0,-.004); area((5.5,2,3.2),(.9,0,.6),(4,1.2),260,(1,.72,.45)); area((-4,-1,4),(.9,0,.6),(4,.6),110,(.75,.86,1))
    def p(u,t): look((.05+.25*u,-4.6+1.0*u,.42+.1*u),(.62,0,.72),38,(1.1,-.4,.6),3.5,.003,t)
    return p
def s_herolow():
    bike(False); root.rotation_euler=(0,0,rad(205)); root.location=(-1.6,0,-.004); area((4.5,1,3.2),(-1.6,0,.6),(4,1.2),260,(1,.72,.45)); area((-5,-1,4),(-1.6,0,.6),(4,.6),130,(.75,.86,1))
    def p(u,t): look((lerp(-3.9,-2.6,e(u)),-3.0,.36),(-1.45,0,.66),42,(-1.6,-.3,.6),3.5,.003,t)
    return p
def s_start():
    bike(True); ridelights(); rig.location=(-1.9,40,0); root.location=(-1.9,40,-.004)
    def p(u,t): look((-3.0+.35*u,42.9-.5*u,1.02),(-1.9,40.25,1.0),lerp(46,58,e(u)),(-1.9,40.4,1.2),3.2,.005,t)
    return p
def s_small():
    bike(True); ridelights(); rig.location=(0,60,0); root.location=(0,60,-.004)
    def p(u,t): look((0,40+2.5*u,1.5),(0,70,5.2),24,(0,60,1),8,.004,t)
    return p
def s_aerial():
    def p(u,t): look((lerp(95,70,u),lerp(-120,-40,u),lerp(62,40,u)),(0,330,38),30,(0,200,40),16,0,t)
    return p
def s_tower():
    def p(u,t): look((-5.2,lerp(178,196,u),1.5),(0,236,lerp(26,58,e(u))),22,None,16,.004,t)
    return p
def s_sx():
    bike(False); tourbits(); root.rotation_euler=(0,0,rad(P.get('rot',150))); root.location=(1.15,0,-.004); area((5.5,2,3.2),(.9,0,.6),(4,1.2),260,(1,.72,.45)); area((-4,-1,4),(.9,0,.6),(4,.6),170,(.75,.86,1))
    a,b=(Vector((-.9,-3.7,.8)),Vector((-.2,-3.9,.7))) if P.get('rot',150)!=35 else (Vector((-1.6,-3.1,1.0)),Vector((-.6,-3.5,.9)))
    def p(u,t): look(a.lerp(b,e(u)),(.95,0,.66),38,(1.1,-.2,.6),4,.003,t)
    return p
def tourbits():
    m=M('case',(.035,.045,.042),.3,.34,.5); tr=M('trim',(.55,.56,.57),1,.25)
    for s in(-1,1):
        o=box('pan',(.19,.46,.34),(s*.33,-.60,.66),m,.05); o.parent=root; q=box('trim',(.012,.40,.02),(s*.428,-.60,.69),tr,.004); q.parent=root; r=curve([(s*.20,-.45,.80),(s*.20,-.78,.80)],.012,tr); r.parent=root
    o=box('top',(.40,.34,.25),(0,-.72,1.10),m,.06); o.parent=root; l=M('hl',(1,1,1),0,.2); b=l.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.95,.85,1); b.inputs['Emission Strength'].default_value=12
    for o in bpy.data.objects:
        if oid(o) in(48,52): 
            for i in range(len(o.data.materials)): o.data.materials[i]=l
# ---- garage
GB=(.1,0,.462)
def gcam(p0,p1,t0,t1,l0,l1=None,fs=4,focus=None):
    a,b,f,g=map(Vector,(p0,p1,t0,t1)); return lambda u,t: look(a.lerp(b,e(u)),f.lerp(g,e(u)),lerp(l0,l1 or l0,e(u)),focus,fs,.003,t)
def s_gopen():
    lift(.1,0,118); cm=gcam((2.5,-4.4,1.5),(1.9,-3.5,1.3),(-.3,1.1,1.15),(-.3,1.1,1.15),25,fs=6,focus=(0,0,.8)); L=[l for l in bpy.data.lights if l.type=='SPOT']; E=[l.energy for l in L]
    def p(u,t):
        cm(u,t)
        for i,l in enumerate(L): on=t>.25+.35*i; fl=1 if t>.55+.35*i else (1 if int(t*24)%3 else .2); l.energy=E[i]*(fl if on else 0.)
    return p
def s_tools(): return gcam((-3.3,2.3,1.75),(-1.1,2.5,1.7),(-3.3,4.4,1.85),(-1.1,4.4,1.75),35,fs=3.5)
def s_bench():
    for o in list(bpy.data.objects):
        if o.name.startswith(('clipboard','spray','lubricant')): bpy.data.objects.remove(o)
    o,_,_=image_plane(P['tex'],.36,.255); o.location=(-2.1,3.98,.962); o.rotation_euler=(0,0,rad(-8)); put('ratchet_wrench',(-1.82,3.92,.968),0,1,ry=90); put('screwdriver',(-2.4,3.9,.968),0,1,ry=90)
    area((-1.5,3.6,1.9),(-2.1,4,.96),(.3,.3),14,(1,.74,.46)); cm=gcam((-1.95,3.25,1.62),(-2.02,3.42,1.42),(-2.1,3.99,.97),(-2.1,3.99,.97),45,50,fs=3); return cm
def s_silh():
    lift(.1,0,118); bike(False); bikepose(); 
    for l in bpy.data.lights:
        if l.type=='SPOT': l.energy*=.05
    area((.3,3.9,1.7),(.1,0,1.0),(4.2,1.3),420,(.60,.76,1)); return gcam((1.35,-3.1,.95),(.75,-3.2,1.0),(0,0,1.0),(0,0,1.0),42,fs=4,focus=(0,-.1,1))
def s_frame():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame'}); area((1.6,-1.6,2.3),(.1,0,1.1),(1,.5),70,(1,.75,.5)); cm=gcam((1.25,-2.0,1.25),(.6,-2.15,1.2),(.05,0,1.12),(.05,0,1.1),44,50,fs=3.5,focus=(0,-.1,1.1))
    def p(u,t): z=eo(seg(t,0,1.1)); G['frame'].location=(0,0,lerp(1.1,0,z)); G['frame'].rotation_euler=(0,0,rad(lerp(70,0,z))); cm(u,t)
    return p
def s_weld():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame'}); m=emit('sp',(1,.55,.2),60); bpy.context.view_layer.update(); pt=root.matrix_world@Vector((.205,.02,.80)); sp=sparks(70,pt,(1.1,1.1,1.5),m)
    L=bpy.data.lights.new('w','POINT'); L.color=(.6,.78,1); L.shadow_soft_size=.02; lo=bpy.data.objects.new('w',L); lo.location=pt+Vector((.02,-.05,.03)); sc.collection.objects.link(lo); core=ball(.011,emit('core',(.8,.9,1),400),pt+Vector((.0,-.012,.008))); an(core)
    def p(u,t): f=.6+.4*abs(nz(t,3,13)); on=1 if (t*1.1)%1<.8 else 0; L.energy=38*f*on; core.scale=(max(1e-4,on*f),)*3; sp(t,on); look(pt+Vector((.34-.10*u,-.62,.20)),pt+Vector((-.02,0,-.02)),50,pt,3.2,.003,t)
    return p
def s_frameheat():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame','engine'}); m=emit('ht',(1,.14,.01),1.8); 
    L=bpy.data.lights.new('hp','POINT'); L.color=(1,.35,.08); L.shadow_soft_size=.1; o=bpy.data.objects.new('hp',L); sc.collection.objects.link(o); bpy.context.view_layer.update(); ctr=root.matrix_world@Vector((0,.12,.58)); o.location=ctr
    D=[(an(ball(.010,m)),random.uniform(-.16,.16),random.uniform(-.1,.35),random.random()) for _ in range(60)]
    def p(u,t):
        L.energy=60+20*nz(t,2,4)
        for q,x,y,k in D: a=(k+t*.45)%1; q.location=root.matrix_world@Vector((x*(1+a*1.1),y+.05*nz(t,k*40,1.2),.45+a*.75)); s=math.sin(a*math.pi); q.scale=(max(1e-4,s),)*3
        look((1.1-.3*u,-1.75,1.25),(.05,0,1.12),48,(0,-.15,1.1),3.5,.003,t)
    return p
def s_engine():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame','engine'}); ch=curve([(0,0,0),(0,0,2.5)],.012,steel); ch.parent=G['engine']; ch.location=(0,.1,.80); area((1.6,-1.6,2.3),(.1,0,1.1),(1,.5),80,(1,.75,.5)); cm=gcam((1.5,-2.3,1.35),(.85,-2.3,1.2),(.05,0,1.25),(.05,0,1.08),40,46,fs=4,focus=(0,-.1,1.05))
    def p(u,t): z=e(seg(t,0,1.7)); G['engine'].location=(0,0,lerp(.85,0,z)+.006*nz(t,2,.8)*(1-z)); G['engine'].rotation_euler=(0,0,rad(5*nz(t,4,.35)*(1-z))); ch.hide_render=u>.9; cm(u,t)
    return p
def s_engclose():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame','engine','exhaust'}); g=P.get('glow'); bpy.context.view_layer.update(); ctr=root.matrix_world@Vector((.20,.1,.55)); area((1.3,-1.7,1.7),ctr,(.9,.4),60,(1,.75,.5))
    L=bpy.data.lights.new('w','POINT'); L.color=(1,.20,.03); L.shadow_soft_size=.1; lo=bpy.data.objects.new('w',L); lo.location=ctr+Vector((0,0,.02)); sc.collection.objects.link(lo); L.energy=0
    def p(u,t): 
        if g: L.energy=90*e(u)*(1 if int(t*12)%3 else .5)
        look(ctr+Vector((.75-.5*u,-1.15,.28-.1*u)),ctr+Vector((0,0,-.02)),50,ctr,3.,.02*(g or 0)*e(u)+.003,t)
    return p
def s_noroom():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame','engine','exhaust','front','rearw','tank','tail','rest'}); ic=an(intercooler()); ic.scale=(.55,)*3; area((1.6,-1.8,2.2),(0,0,1.1),(1,.5),80,(1,.75,.5)); cm=gcam((1.1,-3.0,1.3),(.7,-2.8,1.2),(-.05,0,1.0),(-.05,0,1.0),40,fs=5,focus=(-.1,-.35,1))
    def p(u,t):
        a=u*3; i=min(2,int(a)); k=a-i; tr=[(-.25,-.42,.92,0),(.35,-.42,1.0,25),(-.05,-.38,1.38,0)][i]; d=e(seg(k,0,.45)); bk=e(seg(k,.55,1)); bump=.05*math.sin(seg(k,.43,.62)*9)*(1-seg(k,.43,.62))
        ic.location=(tr[0]+bk*.3,tr[1]-.95*(1-d)-bk*.8+bump,tr[2]+.15*(1-d)); ic.rotation_euler=(0,rad(tr[3]),rad(28+10*bk)); cm(u,t)
    return p
def s_partial():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame','engine','exhaust','front','rearw','tank','tail','rest'}); cm=gcam((2.2,-2.6,1.6),(-.9,-3.1,1.2),(.05,0,1.05),(.05,0,1.05),36,fs=5); return cm
def s_wings():
    lift(.1,0,118); bike(False); bikepose(rot=150); G=parts(); area((1.2,-2.6,2.0),(0,0,1.3),(1.2,.4),90,(1,.75,.5)); cm=gcam((.9,-2.35,1.75),(.35,-2.25,1.6),(-.05,-.35,1.42),(-.15,-.35,1.42),46,fs=3.5,focus=(-.2,-.55,1.42)); W_=[o for o in G['wings'].children]; [an(o) for o in W_]; base=[o.location.copy() for o in W_]
    def p(u,t):
        k=eo(seg(t,.25,.95))
        for o,b in zip(W_,base): s=1 if (sum(v.co.x for v in o.data.vertices)>0) else -1; o.location=b+Vector((s*.9*(1-k),.25*(1-k),.15*(1-k)))
        cm(u,t)
    return p
def s_tyres():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); hide(G,{'frame','engine','exhaust','front','rearw','tank','tail','rest','wings','body'}); area((1.0,-2.2,1.5),(.4,0,.8),(1,.4),70,(1,.75,.5)); b=G['rw0']; an(rw)
    L=bpy.data.lights.new('w','POINT'); L.color=(1,.28,.05); L.shadow_soft_size=.25; lo=bpy.data.objects.new('w',L); bpy.context.view_layer.update(); lo.location=root.matrix_world@Vector((.45,-.69,.10)); sc.collection.objects.link(lo)
    def p(u,t):
        k=eo(seg(t,0,.9)); rw.location=b+Vector((.0,-1.3*(1-k),0)); rw.rotation_euler=(-5*k-6*seg(t,1.2,4),0,0); L.energy=26*e(seg(t,1.0,2.2)); w_=root.matrix_world@Vector((0,-.69,.3)); look((1.55-.25*u,-1.75,.95),w_+Vector((-.15,0,.02)),44,w_,3.5,.003,t)
    return p
def s_build():
    lift(.1,0,118); bike(False); bikepose(); G=parts(); area((1.6,-2.2,2.4),(0,0,1.1),(1.4,.5),110,(1,.75,.5)); cm=gcam((2.3,-3.0,1.5),(.5,-3.4,1.15),(0,0,1.1),(0,0,1.05),36,40,fs=5,focus=(0,-.2,1))
    off=dict(engine=(0,0,1.0),exhaust=(.9,-.2,-.1),tank=(0,0,.9),tail=(0,-1.0,.4),body=(0,.9,.35),wings=(0,1.2,.6),front=(0,.8,0),rest=(0,-.4,.5),rearw=(0,0,0)); od=['engine','exhaust','front','rest','tank','tail','body','wings']
    def p(u,t):
        for k,o in off.items():
            i=od.index(k) if k in od else 3; q=eo(seg(u,.03+i*.085,.22+i*.085)); G[k].location=Vector(o)*(1-q); s=1 if q>0.001 else 1e-4; G[k].scale=(s,)*3
        q=eo(seg(u,.20,.42)); fw.location=G['fw0']+Vector((0,1.1*(1-q),0)); rw.location=G['rw0']+Vector((0,-1.1*(1-q),0)); fw.rotation_euler=rw.rotation_euler=(6*q,0,0); [setattr(w_,'scale',(1 if q>0.001 else 1e-4,)*3) for w_ in(fw,rw)]; cm(u,t)
    return p
def s_done():
    lift(.1,0,118); bike(False); bikepose(); area((1.8,-2.2,2.5),(0,0,1.1),(1.6,.5),120,(1,.75,.5)); return gcam((-1.5,-3.0,1.05),(-.2,-3.3,1.2),(0,0,1.02),(.0,0,1.02),38,fs=4,focus=(0,-.2,1))
def s_exhaust():
    lift(.1,0,62); bike(False); bikepose(rot=62); m=emit('ht',(1,.35,.06),14); bpy.context.view_layer.update(); tip=root.matrix_world@Vector((.235,-.80,.40)); area(tip+Vector((1.0,-1.0,.9)),tip,(.8,.4),45,(1,.75,.5)); D=[(an(ball(.012,m,sub=1)),random.random(),random.gauss(0,.05),random.gauss(0,.05)) for _ in range(50)]; dr=(root.matrix_world.to_3x3()@Vector((.10,-1,.30))).normalized(); L=bpy.data.lights.new('w','POINT'); L.color=(1,.35,.08); L.shadow_soft_size=.05; lo=bpy.data.objects.new('w',L); lo.location=tip+dr*.12; sc.collection.objects.link(lo)
    def p(u,t):
        b=max(0,nz(t,3,3)+.35); L.energy=22*b
        for o,k,x,y in D: a=(k+t*3.2)%1; o.location=tip+dr*a*.7+Vector((x,y,x))*a*2.2; o.scale=(max(1e-4,(1-a)*b*1.3),)*3
        look(tip+dr*(1.25-.15*u)+Vector((.42,-.25,.22)),tip+Vector((0,0,.05)),48,tip,3,.012,t)
    return p
def s_inspect():
    lift(.1,0,118); bike(False); bikepose(); bpy.context.view_layer.update(); pt=root.matrix_world@Vector((.335,.03,.50)); n=(root.matrix_world.to_3x3()@Vector((1,0,0))).normalized(); pv=an(em('pv')); pv.location=pt+n*.03; put('ratchet_wrench',(0,0,0),0,1.5)
    for o in [o for o in bpy.data.objects if o.name.startswith('ratchet') and o.parent is None and o.matrix_world.translation.length<.3]: m=o.matrix_world.copy(); o.parent=pv; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix.Translation((0,0,-.15))@m
    area(pt+n*1.4+Vector((.3,0,.7)),pt,(.8,.4),45,(1,.75,.5)); ax=math.atan2(n.y,n.x)
    def p(u,t): k=(t*1.05)%1; a=lerp(-35,35,e(k/.6)) if k<.6 else lerp(35,-35,e((k-.6)/.4)); pv.rotation_mode='XYZ'; pv.rotation_euler=(0,0,0); pv.matrix_basis=Matrix.Translation(pt+n*.03)@Matrix.Rotation(rad(a),4,n)@Matrix.Rotation(ax+rad(90),4,'Z'); look(pt+n*(.95-.1*u)+Vector((.28,-.15,.25)),pt+Vector((0,0,-.03)),48,pt,3,.003,t)
    return p
def s_dark():
    lift(.1,0,118); bike(False); bikepose(); cm=gcam((.4,-3.5,1.15),(.3,-4.1,1.3),(-.1,0,1.0),(-.1,.5,1.15),36,28,fs=5,focus=(0,-.2,1)); L=[l for l in bpy.data.lights]; E=[l.energy for l in L]; d=P.get('off',1e9)
    def p(u,t):
        cm(u,t)
        for l,x in zip(L,E): l.energy=x*(1 if t<d else .05 if l.type=='SPOT' else .30)
    return p
def s_sxgarage():
    bike(False); tourbits(); root.location=(.1,.2,0); area((2.2,-2.6,2.4),(0,0,.7),(1.8,.6),150,(1,.78,.55)); area((-2.6,-1.8,1.6),(0,0,.7),(.6,1.6),90,(.6,.76,1)); cm=gcam((1.9,-3.4,1.1),(.6,-3.5,.9),(0,.1,.7),(0,.1,.7),36,fs=4,focus=(0,-.2,.7))
    def p(u,t): k=e(seg(t,0,2.4)); root.rotation_euler=(0,0,rad(lerp(138,118,k))); root.location=(.1+1.3*(1-k),.2+.9*(1-k),0); fw.rotation_euler=rw.rotation_euler=(-5*k,0,0); cm(u,t)
    return p
# ---- studio close-ups
def s_imp():
    studio(key=.7 if P.get('dark') else 1); I,_=impeller(); S=an(em('s',loc=(0,0,.34))); I.parent=S; I.location=(0,0,-.13); S.rotation_euler=(rad(P.get('tilt',62)),0,rad(P.get('yaw',-20))); I.rotation_mode='XYZ'; an(I); v0,v1=P.get('spin',[.4,.4]); dd=P.get('cam',[0,-2.1,.50,0,-1.5,.42]); hot=P.get('hot')
    if hot: m=[x for x in bpy.data.materials if x.name.startswith('alu')][0]
    if P.get('ball'): b=ball(.335,flat('tennis',(.55,.72,.05),.9),(.78,.12,.335),4); q=lathe('seam',[(.333,-.012),(.342,0),(.333,.012)],flat('sm',(.85,.88,.8),.7),64); q.location=b.location; q.rotation_euler=(rad(60),rad(25),0)
    def p(u,t):
        a=(v0*t+(v1-v0)*t*t/(2*(N/24)))*6.283; I.rotation_euler=(0,0,a); k=e(u)
        if hot: setem(m,(1,.055,.003),1.5*e(seg(u,.1,.9)))
        tg=Vector((.34 if P.get('ball') else 0,0,.34)); look((lerp(dd[0],dd[3],k),lerp(dd[1],dd[4],k),lerp(dd[2],dd[5],k)),tg+Vector(P.get('tg',[0,0,0])),P.get('lens',55),None,P.get('fs',5),.003,t)
    return p
def s_cylin():
    studio(False,1.1); box('bk',(20,.1,20),(0,6,0),flat('bk',(.012,.014,.02),.6)); up=cylinder_set(); md=P.get('mode','breathe')
    def p(u,t):
        ph=(t*P.get('hz',.55))%1
        if md=='breathe': d=ph<.5; k=e(ph*2) if d else e(2-ph*2); up(lerp(1.35,.55,k),k*.55 if d else .55*k,0,0,t,1 if d else 0)
        elif md=='boost': k=e(seg(u,0,.6)); up(.55,.25+.9*k,.12*k,0,t,1)
        elif md=='knock':
            d=(t*P.get('hz',.8))%1; k=e(seg(d,0,.62)); fl=max(0,1-abs(d-.66)*9); up(lerp(.55,1.18,k),1 if d<.72 else 0,.35+.65*k,fl,t,0); 
        j=.03*max(0,1-abs(((t*P.get('hz',.8))%1)-.68)*8) if md=='knock' else 0
        look((lerp(-.35,.30,e(u)),-3.5+.35*e(u),1.35),(0,0,1.08),48,(0,.05,1.1),6,.003+j,t)
    return p
def s_squeeze():
    studio(False,1.); box('bk',(20,.1,20),(0,6,0),flat('bk',(.012,.014,.02),.6)); up=cylinder_set(190)
    def p(u,t): k=e(seg(u,.05,.85)); up(lerp(.45,1.30,k),1,k,0,t,0); look((lerp(.5,-.2,u),-3.3,1.45),(0,0,1.15),50,(0,.05,1.2),6,.003,t)
    return p
def s_pump():
    studio(); mt=M('tb',(.62,.05,.03),.2,.28,.6); st=ALU(); bk=M('b',(.02,.02,.022),0,.4); tube=curve([(0,0,.08),(0,0,1.15)],.11,mt); gl=emit('gl',(1,.16,.02),0); hot=lathe('hot',[(.118,.10),(.118,.52)],gl,48); box('base',(.5,.26,.05),(0,0,.025),bk,.02); h=an(em('h')); q=curve([(0,0,0),(0,0,1.1)],.022,st); q.parent=h; q=curve([(-.32,0,1.1),(.32,0,1.1)],.05,bk); q.parent=h; lathe('cap',[(.03,1.18),(.13,1.18),(.13,1.10)],st,48); curve([(.10,0,.14),(.45,-.1,.10),(.85,.1,.06),(1.5,.5,.05)],.028,bk)
    def p(u,t): a=abs(math.sin(t*3.6)); h.location=(0,0,lerp(.18,.95,a)); setem(gl,(1,.055,.003),1.5*e(u)); look((1.0-.4*u,-3.3,1.25),(.05,0,.98),34,(0,-.1,.5),5,.003,t)
    return p
def s_turbo():
    studio(key=1.3); area((2.6,-.5,.9),(.3,0,.69),(.5,.5),25,(.8,.9,1)); R,o=glb('turbo',M('ti',(.40,.41,.43),1,.32)); R.scale=(.085,)*3; R.location=(0,0,0); hotm=M('hot',(.30,.22,.18),1,.4); C=an(em('C',R,(0,0,8.1))); spin=[x for x in o if 'Turbine' in x.name]; 
    for x in spin: m=x.matrix_basis.copy(); x.parent=C; x.matrix_basis=Matrix.Translation((0,0,-8.1))@m; x.data.materials[0]=ALU()
    for x in o:
        if 'Exhaust_Housing' in x.name or 'Dump' in x.name: x.data.materials[0]=hotm
    wake=P.get('wake',0)
    def p(u,t): w=(t*3.0 if not wake else 3.5*max(0,t-.9)**2); C.rotation_euler=(w*6.283/2,0,0); setem(hotm,(1,.05,.003),lerp(.15,1.2,e(u))); look((2.35-.25*u,-1.9+.3*u,1.15),(.02,0,.66),40,(.5,-.1,.7),6,.003,t)
    return p
def s_drive():
    studio(key=1.8); al=ALU(); ds=DSTEEL(); gd=M('gd',(.55,.38,.14),1,.28); X=em('x',loc=(0,0,.75)); X.rotation_euler=(rad(90),0,0); big=an(em('b',X,(-.66,-.18,0))); g=gear(.62,46,.14,ds); g.parent=big; sm=an(em('sm',X,(.10,-.18,0))); g=gear(.145,11,.14,gd); g.parent=sm; I,_=impeller(al,.0085); I.parent=sm; I.location=(0,0,.16); 
    q=curve([(0,0,-.5),(0,0,.25)],.035,al); q.parent=sm; q=curve([(0,0,-.5),(0,0,.2)],.08,al); q.parent=big
    def p(u,t): a=.10*t*6.283*(1+1.2*u); big.rotation_euler=(0,0,a); sm.rotation_euler=(0,0,-a*46/11+.14); look((lerp(.95,.35,e(u)),-2.9,1.25),(-.2,0,.60),48,(-.1,-.2,.6),6,.003,t)
    return p
def s_ic():
    studio(); ic=intercooler(); ic.rotation_euler=(0,0,rad(12)); ic.location=(0,0,.05); ms=[emit(f'a{i}',heat(.6*(1-i/9)),2) for i in range(10)]; D=[(an(ball(.018,ms[0])),random.random(),random.uniform(-.07,.07),random.uniform(.06,.5)) for _ in range(110)]
    def p(u,t):
        for o,k,y,z in D:
            a=(k+t*.33)%1; x=lerp(-1.5,1.5,a); ins=seg(abs(x),.95,.62); o.location=ic.matrix_world@Vector((x,lerp(-.25,y-.13 if abs(x)<.55 else y,ins),lerp(.58,z,ins))); o.data=_icb(ms[min(9,int(a*10))])
        look((lerp(.7,-.5,e(u)),-3.0,1.25),(0,0,.34),44,(0,-.1,.35),6,.003,t)
    def _icb(m):
        k=('ic',m.name)
        if k not in _bm: q=ball(.018,m); _bm[k]=q.data; bpy.data.objects.remove(q)
        return _bm[k]
    return p
def s_flow():
    studio(); I,_=impeller(); an(I); I.location=(0,0,.30); casing(DSTEEL(),20,200).location=(0,0,.30); air=emit('air',AIRB,2.2); D=[(an(ball(.011,air)),random.random(),random.random()*6.283,random.random()) for _ in range(230)]
    def p(u,t):
        I.rotation_euler=(0,0,t*6.283*2.3)
        for o,k,a0,r in D:
            a=(k+t*.9)%1
            if a<.45: q=a/.45; R=lerp(.42,.12,q)*(.4+.6*r); z=lerp(1.35,.52,q); th=a0
            else: q=(a-.45)/.55; R=lerp(.13,.80,q**1.3); z=lerp(.50,.36,min(1,q*2)); th=a0+5.5*q
            o.location=(R*math.cos(th),R*math.sin(th),z+.02*r); s=min(1,a*8,(1-a)*6); o.scale=(max(1e-4,s),)*3
        look((lerp(.5,-.3,e(u)),-2.3,1.55),(0,0,.52),46,(0,0,.5),7,.003,t)
    return p
def s_drop():
    studio(); top=box('tb',(2.2,1.2,.08),(-.4,0,.9),M('tb',(.05,.055,.06),.6,.4),.01); ic=an(intercooler()); ic.scale=(.7,)*3; I,_=impeller(); I.location=(-.75,0,.94); an(I)
    def p(u,t): k=seg(t,.7,1.4); f=max(0,t-1.4); ic.location=(lerp(.25,1.05,k*k)+f*.9,0,.94-4.9*f*f*.8); ic.rotation_euler=(0,rad(160*f*f+6*seg(t,1.2,1.4)),rad(10)); I.rotation_euler=(0,0,t*12); look((.1,-3.6,1.35),(.0,0,.88),42,(-.3,0,1),7,.003,t)
    return p
def s_xray():
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.0; bike(True); root.location=(0,0,0); root.rotation_euler=(0,0,rad(112))
    def ghost(n,col,s):
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); em_=nt.nodes.new('ShaderNodeEmission'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.22; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='MULTIPLY'; pw.inputs[1].default_value=.42; em_.inputs['Color'].default_value=(*col,1); em_.inputs['Strength'].default_value=s
        nt.links.new(lw.outputs['Facing'],pw.inputs[0]); nt.links.new(pw.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em_.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); return m
    gb=ghost('gb',(.16,.42,1),.9); gr=ghost('gr',(.45,.62,.9),.55)
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE'):
            m=gr if o in RID else gb; o.data.materials.clear(); o.data.materials.append(m)
    cy.transparent_max_bounces=40; im=emit('im',(1,.10,.004),3); I,_=impeller(im,.0030); I.parent=root; I.location=(0,-.03,.70); I.rotation_euler=(0,0,0); an(I)
    def p(u,t): I.rotation_euler=(0,0,t*9); I.scale=(.0030*(1+.10*math.sin(t*7)),)*3; k=e(u); q=root.matrix_basis@Vector((0,-.03,.72)); look(Vector((.5,-3.9,1.1)).lerp(Vector((.35,-1.9,1.0)),k),Vector((0,0,.72)).lerp(q+Vector((0,0,.06)),k),42,None,8,.002,t)
    return p
def s_burst():
    wire=P.get('wire'); studio(not wire,0. if wire else .9); m=emit('wf',(.10,.55,1),3.2) if wire else ALU(); S=shards(m); cs=casing(emit('wc',(.05,.25,.7),1.1) if wire else DSTEEL(),15,215); cs.location=(0,0,.30); cs.scale=(1.25,1.25,1)
    if wire:
        for o in [s for s,_ in S]+[cs]: q=o.modifiers.new('d','DECIMATE'); q.ratio=.06 if o is not cs else .5; q=o.modifiers.new('w','WIREFRAME'); q.thickness=.0035; q.use_even_offset=False
    sp=None if wire else sparks(120,(0,0,.42),(1.5,1.5,1.3),emit('sp',(1,.5,.15),55)); ax=[Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized() for _ in S]; t0=P.get('at',1.0); sl=P.get('slow',.16)
    fl=bpy.data.lights.new('fl','POINT'); fl.color=(1,.55,.25); fl.shadow_soft_size=.1; fl.energy=0; lo=bpy.data.objects.new('fl',fl); lo.location=(0,-.15,.75); sc.collection.objects.link(lo)
    def p(u,t):
        pre=min(t,t0); spin=pre*6.283*1.6; d=max(0,t-t0)*sl*6
        for i,((o,cc),a) in enumerate(zip(S,ax)):
            th=math.atan2(cc.y,cc.x)+spin; r0=math.hypot(cc.x,cc.y); R=min(.42,r0+d*.55); th+=d*.9*(1-.5*seg(R,.3,.42)); hit=max(0,r0+d*.55-.42); o.rotation_mode='QUATERNION'; from mathutils import Quaternion
            o.rotation_quaternion=Quaternion(a,d*2.6)@Quaternion((0,0,1),spin); o.location=(R*math.cos(th),R*math.sin(th),.30+cc.z+.10*math.sin(min(1,d)*3.1)*a.z-hit*.25)
        if sp: sp(max(0,t-t0)*.55,1 if t>t0 else 0,.9); fl.energy=260*max(0,1-abs(t-t0)*2.2)*(t>=t0)
        look((lerp(.55,.2,u),-2.5+.25*u,1.65),(0,0,.42),46,(0,-.1,.42),7,.003+.03*max(0,1-abs(t-t0-.08)*7),t)
    return p
def s_case():
    studio(); I,_=impeller(); I.location=(0,0,.30); an(I); a=an(em('a')); b=an(em('b')); d=DSTEEL(); q=casing(d,0,180,True); q.parent=a; q=casing(d,180,360); q.parent=b; bt=[an(ball(.035,ALU(),sub=2)) for _ in range(0)]
    def p(u,t): k=eo(seg(t,.35,1.25)); I.rotation_euler=(0,0,t*5); a.location=(0,1.5*(1-k),.30); b.location=(0,-1.5*(1-k),.30); look((lerp(1.5,.9,e(u)),-2.6,1.7),(0,0,.42),42,(0,0,.45),7,.003+.02*max(0,1-abs(t-1.2)*8),t)
    return p
def s_valves():
    studio(); st=ALU(); ho=M('inc',(.30,.26,.24),1,.35); V=[]
    for i in range(4):
        v=an(em('v')); x=-.63+i*.42; q=lathe('val',[(0,0),(.155,0),(.165,.025),(.07,.10),(.032,.20),(.030,.50)],ho,48); q.parent=v; q=lathe('stem',[(.030,.50),(.030,1.05),(.05,1.06),(.05,1.11),(0,1.11)],st,48); q.parent=v; V.append((v,x)); lathe('seat',[(.17,.16),(.24,.16),(.24,.24),(.15,.24),(.17,.16)],DSTEEL(),64).location=(x,0,0)
    f=emit('f',(1,.22,.02),4); D=[(an(ball(.014,f,sub=1)),random.random(),random.randrange(4),random.random()*6.28) for _ in range(90)]; L=area((0,-.2,.02),(0,0,.5),(1.6,.2),30,(1,.3,.05))
    def p(u,t):
        setem(ho,(1,.06,.004),1.5*e(seg(u,0,.5)))
        for i,(v,x) in enumerate(V): v.location=(x,0,.13-.10*max(0,math.sin(t*9-(i//2)*1.6)))
        for o,k,i,a in D: q=(k+t*1.3)%1; r=.05+.10*q; o.location=(V[i][1]+r*math.cos(a),r*math.sin(a)-.05,.02+q*.16); o.scale=(max(1e-4,1-q),)*3
        look((lerp(-.7,.5,e(u)),-2.5,.85),(0,0,.52),46,(0,-.1,.35),5,.003,t)
    return p
def s_gears():
    studio(key=1.7); ds=DSTEEL(); al=ALU(); gd=M('gd',(.62,.30,.06),1,.25); X=em('x',loc=(0,0,.72)); X.rotation_euler=(0,rad(90),0); s1=an(em('1',X,(0,-.36,0))); s2=an(em('2',X,(0,.36,0))); T=[(20,28),(23,25),(26,22),(28,20)]; 
    for s in(s1,s2): q=curve([(0,0,-1.3),(0,0,1.3)],.07,al); q.parent=s
    for i,(a,b) in enumerate(T): z=-.84+i*.56; g=gear(.72*a/(a+b),a,.16,ds,.09); g.parent=s1; g.location=(0,0,z); g=gear(.72*b/(a+b),b,.16,ds,.09); g.parent=s2; g.location=(0,0,z); g.rotation_euler=(0,0,math.pi/b)
    R=[]
    for z in(-.56,.56): r=an(em('r',s2)); q=lathe('dog',[(.09,-.06),(.21,-.06),(.21,-.025),(.17,-.025),(.17,.025),(.21,.025),(.21,.06),(.09,.06),(.09,-.06)],gd,64); q.parent=r; R.append((r,z)); [setattr(x,'parent',r) for x in [box('dg',(.05,.05,.17),(.15*math.cos(k*1.5708),.15*math.sin(k*1.5708),0),gd,.006) for k in range(4)]]
    hz=P.get('hz',1.2)
    def p(u,t):
        s1.rotation_euler=(0,0,t*1.3); s2.rotation_euler=(0,0,-t*1.3)
        for i,(r,z) in enumerate(R): k=(t*hz+i*.5)%2; d=1 if k<1 else -1; f=min(1,(k%1)*11); r.location=(0,0,z+.13*lerp(-d,d,f))
        look((lerp(1.1,-.5,e(u)),-2.5,1.75),(0,0,.66),40,(0,-.2,.7),7,.003,t)
    return p
# ---- paper
def s_paper():
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.25; wd=flat('wd',(.085,.045,.022),.45); box('desk',(8,8,.1),(0,0,-.05),wd); o,_,_=image_plane(P.get('tex','paper.png'),1.24,1.6,rough=.75); o.location=(0,0,.004); o.rotation_euler=(0,0,rad(-4))
    area((1.4,.9,1.9),(0,0,0),(.6,.6),46,(1,.72,.44)); area((-1.8,-1.0,1.6),(0,0,0),(.5,1.5),22,(.45,.62,1)); T=[]
    for tx,asp,at,x,y,r,wid in P['stamps']: q,_,_=image_plane(tx,wid,wid/asp,True,.7); an(q); T.append((q,at,x,y,r))
    cs=P.get('cams',[[0,[.25,-1.35,1.55],[.1,.1,0],42]])
    def p(u,t):
        j=0
        for q,at,x,y,r in T:
            k=seg(t,at-.13,at); q.location=(x,y,lerp(.9,.008+.001*r/10,k**2)); s=lerp(1.6,1,k) if t>at-.13 else 1e-4; q.scale=(s,)*3; q.rotation_euler=(0,0,rad(r)); j+=max(0,1-abs(t-at-.04)*12)
        a=[x for x in cs if x[0]<=t+1e-4 or x is cs[0]][-1]; d=(t-a[0])*.02; look(Vector(a[1])*(1-d),a[2],a[3],None,5,.002+.02*j,t)
    return p
# ---- jet hall
def s_jet():
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.25; fl=pbr('floor','gfloor',.25,(.7,.72,.78),.7,.45); wl=pbr('wl','gmetal',.25,(.30,.34,.42),.7); box('fl',(40,40,.1),(0,0,-.05),fl); box('w1',(40,.3,9),(0,9,4.5),wl); box('w2',(.3,40,9),(-9,0,4.5),wl); st=flat('st',(.05,.055,.065),.4,.7); yl=flat('yl',(.75,.38,.02),.45); tube=emit('tube',(.85,.93,1),14)
    for x in range(-8,9,4): box('cl',(.3,.4,9),(x,8.7,4.5),st,.02)
    for x in(-5,-1.5,2,5.5): box('lt',(.14,9,.06),(x,1,6.2),tube); area((x,1,6.1),(x,1,0),(.3,9),190,(.85,.93,1))
    R,o=glb('jet'); R.scale=(.52,)*3; R.location=(0,0,1.75); R.rotation_euler=(0,0,rad(-125)); F=an(em('F',R)); 
    for x in o:
        if x.name.startswith('blades'): m=x.matrix_basis.copy(); x.parent=F; x.matrix_basis=m
    for s in(-1,1):
        for y in(-1.0,1.3): q=box('leg',(.14,.14,1.5),(s*1.2,y*1.9,-1.9),yl,.01); q.parent=R; q.scale=(1.6,)*3; q.location=(s*1.9,y*1.4,-2.2)
        q=box('rail',(.2,6.6,.2),(s*1.9,.2,-3.2),yl,.02); q.parent=R
    for y in(-1.0,1.3): q=box('cr',(4.2,.25,.25),(0,y*1.4,-1.75),yl,.02); q.parent=R
    area((3.5,-4,4.0),(0,0,1.7),(2.5,.8),260,(1,.78,.52)); area((-3,-5,2),(0,0,1.7),(.8,2.5),160,(.5,.7,1)); A_=P.get('cam',[7,-5.5,2.0,4.6,-4.4,1.9]); T_=P.get('tg',[.2,-.3,1.7]); hz=P.get('hz',.5)
    def p(u,t): F.rotation_euler=(0,t*6.283*hz,0); k=e(u); look((lerp(A_[0],A_[3],k),lerp(A_[1],A_[4],k),lerp(A_[2],A_[5],k)),T_,P.get('lens',30),None,6,.004,t)
    return p
