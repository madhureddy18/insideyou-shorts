# needs bpy, math, Vector, sc in scope. Loads the bike, returns root empty (front = +Y, wheels on z=0)
from mathutils import Matrix
def M(name,col,metal,rough,coat=0,bump=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.03
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=6
    r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough*.75; r.inputs['To Max'].default_value=rough*1.3
    nt.links.new(n.outputs['Fac'],r.inputs['Value']); nt.links.new(r.outputs['Result'],b.inputs['Roughness'])
    return m
def load_bike():
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath='/home/claude/obj/r1.glb')
    new=[o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.name.startswith('Icosphere'): new.remove(o); bpy.data.objects.remove(o)
    drop={98,99,100,101,56,57,58,59,150,165,166,148,111}-set(globals().get('KEEP',()))
    chrome=M('blackchrome',globals().get('BODY',(.045,.048,.052)),1,.13,1); carbon=M('carbon',(.012,.012,.013),0,.32,.6)
    rim=M('rim',(.02,.02,.021),.6,.3,.3); rubber=M('rubber',(.014,.014,.014),0,.62); plastic=M('plastic',(.018,.018,.019),0,.45)
    steelm=M('bsteel',(.45,.45,.46),1,.25); engine=M('engine',(.10,.10,.105),.9,.38); titan=M('titan',(.34,.28,.24),1,.27)
    gold=M('fork',(.42,.26,.07),1,.28); green=M('green',(.03,.42,.03),.1,.28,.8); dark=M('lens',(.006,.006,.007),0,.06,1)
    glass=bpy.data.materials.new('screen'); glass.use_nodes=True; g=glass.node_tree.nodes['Principled BSDF']
    g.inputs['Base Color'].default_value=(.10,.10,.11,1); g.inputs['Transmission Weight'].default_value=.85; g.inputs['Roughness'].default_value=.03; g.inputs['IOR'].default_value=1.1
    mp={'Material':steelm,'Material.001':chrome,'Material.002':glass,'Material.003':plastic,'Material.004':dark,'Material.005':dark,'Material.006':steelm,
        'Material.007':gold,'Material.009':engine,'Material.010':titan,'Material.011':plastic,'Material.012':carbon,'Material.013':dark,'Material.014':dark,'Material.015':dark,'Material.008':dark}
    root=bpy.data.objects.new('bike',None); sc.collection.objects.link(root)
    fw=bpy.data.objects.new('fw',None); rw=bpy.data.objects.new('rw',None)
    S=.72; X=Matrix.Translation((0,0,.797*S))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Scale(S,4)
    fc=X@Vector((1.007,0,-.387)); rc=X@Vector((-.965,0,-.365))
    for e,c in((fw,fc),(rw,rc)): e.location=c; sc.collection.objects.link(e); e.parent=root
    bpy.context.view_layer.update()
    F={7,23,25,26,27,28,29,31,33,35,37,39}; R={63,65,66,67,68,69,71,73,75,77,79,81,91,92}
    for o in new:
        if o.type!='MESH': continue
        n=int(o.name.split('_')[1]); mw=o.matrix_world.copy()
        if n in drop: bpy.data.objects.remove(o); continue
        for i,s in enumerate(o.data.materials):
            k=mp[s.name.split('#')[0]] if s.name in mp else plastic
            if n in(25,26,27,28,29,65,66,67,68,69): k=rubber
            if n in(23,63,31,33,35,37,39,71,73,75,77,79): k=rim
            if n in(87,): k=titan
            if n==48: k=dark
            if n in(113,): k=chrome
            if n==51: k=carbon
            o.data.materials[i]=k
        p=fw if n in F else rw if n in R else root
        o.parent=p; o.matrix_parent_inverse=Matrix(); o.matrix_basis=p.matrix_world.inverted()@X@mw
    for o in new:
        try:
            if o.type!='MESH': bpy.data.objects.remove(o)
        except ReferenceError: pass
    global GREEN; GREEN=green
    N={'H1':(.045,.44,.90),'H2':(.05,.47,.76),'A1':(.165,.22,.865),'A2':(.20,.20,.70),'B1':(.205,.02,.80),'B2':(.222,.0,.62),'C1':(.19,-.16,.72),'C2':(.205,-.17,.50),'D':(.17,-.19,.36)}
    TR=['H1 A1','H2 A2','H1 A2','A1 B1','A2 B1','A2 B2','B1 C1','B2 C1','B2 C2','C1 C2','C2 D','A1 A2','B1 B2','H1 H2']
    def tube(a,b,r=.0135):
        cu=bpy.data.curves.new('trel','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co=(*a,1); sp.points[1].co=(*b,1); cu.materials.append(green)
        o=bpy.data.objects.new('trel',cu); sc.collection.objects.link(o); o.parent=root
    for s_ in(-1,1):
        q=lambda k:(N[k][0]*s_,N[k][1],N[k][2])
        for e_ in TR: a_,b_=e_.split(); tube(q(a_),q(b_))
        for k in N:
            me=bpy.data.meshes.new('trel'); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.0165); bm.to_mesh(me); me.materials.append(green); [setattr(f_,'use_smooth',True) for f_ in me.polygons]
            o=bpy.data.objects.new('trel',me); o.location=q(k); sc.collection.objects.link(o); o.parent=root
    for k in('A1','C1','D','H1','H2'): tube((-N[k][0],N[k][1],N[k][2]),N[k])
    if globals().get('NOWINGS'): return root,fw,rw
    # carbon wings: upper pair beside the screen, lower pair on the fairing
    def wing(y,z,x0,x1,ch0,ch1,drop_,plate):
        for s in(-1,1):
            prof=[(0,0),(.18,.055),(.5,.06),(1,.012),(.5,.012),(.18,-.012)]
            vs=[];n=len(prof)
            for x,c,dz,dy in((x0,ch0,0,0),((x0+x1)/2,(ch0+ch1)/2,-drop_*.3,-.03),(x1,ch1,-drop_,-.07)):
                for a,b in prof: vs.append((s*x,y+dy-a*c,z+dz+b*c-a*c*.10))
            fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(2*n,3*n))]
            me=bpy.data.meshes.new('wing'); me.from_pydata(vs,[],fs); me.materials.append(carbon); me.update()
            o=bpy.data.objects.new('wing',me); sc.collection.objects.link(o); o.parent=root
            bv=o.modifiers.new('b','BEVEL'); bv.width=.002; bv.segments=2
            ye=y-.07; ze=z-drop_
            prof=[(.0,.004),(-.035,.020),(-.085,.020),(-.125,.006),(-.115,-.022),(-.05,-.026),(-.01,-.014)]; n=len(prof)
            pv=[(s*(x1-.002+d),ye+a_,ze+b_) for d in(0,.005) for a_,b_ in prof]
            fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
            me=bpy.data.meshes.new('ep'); me.from_pydata(pv,[],fs); me.materials.append(carbon)
            e=bpy.data.objects.new('ep',me); sc.collection.objects.link(e); e.parent=root
            bv=e.modifiers.new('b','BEVEL'); bv.width=.0015; bv.segments=2
    wing(.70,.985,.12,.335,.17,.12,.045,1)
    return root,fw,rw
