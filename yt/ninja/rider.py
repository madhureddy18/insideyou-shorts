# load_rider(root): builds a tucked rider parented to the bike root (front=+Y)
def _caps(name,segs,mat,vox=.011,smooth=14):
    vs=[];fs=[]
    for a,b,ra,rb in segs:
        a=Vector(a);b=Vector(b);d=b-a;L=max(d.length,1e-4);q=d.to_track_quat('Z','Y') if d.length>1e-4 else Vector((0,0,1)).to_track_quat('Z','Y')
        n=20;rings=[]
        prof=[(-math.cos(t*math.pi/2/6)*ra,math.sin(t*math.pi/2/6)*ra) for t in range(0,7)]+[(L+math.sin(t*math.pi/2/6)*rb,math.cos(t*math.pi/2/6)*rb) for t in range(0,7)]
        o=len(vs)
        for z,r in prof:
            for i in range(n):
                t=2*math.pi*i/n; vs.append(a+q@Vector((math.cos(t)*max(r,.0005),math.sin(t)*max(r,.0005),z)))
        m=len(prof)
        for j in range(m-1):
            for i in range(n): fs.append((o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i))
        fs.append(tuple(o+i for i in range(n))[::-1]); fs.append(tuple(o+(m-1)*n+i for i in range(n)))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.materials.append(mat)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    return o
def leather(name,col,acc,panels):
    m=M(name,col,0,.42,.25); nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links
    tc=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=16; no.inputs['Detail'].default_value=3; no.inputs['Distortion'].default_value=1.2
    n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=260
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,2.2,1)
    L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],no.inputs['Vector']); L.new(tc.outputs['Object'],n2.inputs['Vector'])
    b1=nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.55; b1.inputs['Distance'].default_value=.02; L.new(no.outputs['Fac'],b1.inputs['Height'])
    b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.25; b2.inputs['Distance'].default_value=.001; L.new(n2.outputs['Fac'],b2.inputs['Height']); L.new(b1.outputs['Normal'],b2.inputs['Normal']); L.new(b2.outputs['Normal'],b.inputs['Normal'])
    if panels:   # accent stripe down the outer arm and thigh, and across the back
        sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs['Vector'])
        def mth(op,a,v=None):
            n=nt.nodes.new('ShaderNodeMath'); n.operation=op
            for i,x in enumerate((a,v)):
                if x is None: continue
                if isinstance(x,(int,float)): n.inputs[i].default_value=x
                else: L.new(x,n.inputs[i])
            return n.outputs[0]
        ax=mth('ABSOLUTE',sp.outputs['X']); ramp=mth('ADD',mth('MULTIPLY',sp.outputs['Y'],.55),sp.outputs['Z'])
        st1=mth('MULTIPLY',mth('GREATER_THAN',ramp,1.085),mth('LESS_THAN',ramp,1.135)); st2=mth('MULTIPLY',mth('GREATER_THAN',ax,.262),mth('LESS_THAN',sp.outputs['Z'],.80)); 
        f=mth('MINIMUM',mth('ADD',mth('MULTIPLY',st1,mth('GREATER_THAN',ax,.10)),st2),1)
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(f,mx.inputs[0]); mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(*acc,1); L.new(mx.outputs[2],b.inputs['Base Color'])
    return m
def load_rider(root):
    suit=leather('suit',(.016,.017,.02),(.80,.17,.015),True); glove=leather('glove',(.012,.012,.013),None,False); hard=M('hard',(.02,.02,.022),.2,.25,.6)
    seg=[]
    for s in(-1,1):
        seg+=[((s*.075,-.33,.93),(s*.085,-.08,1.045),.115,.118),((s*.085,-.08,1.045),(s*.10,.16,1.09),.118,.105),   # pelvis, back, chest
              ((s*.10,.14,1.11),(s*.205,.19,1.075),.085,.068),                                      # shoulder
              ((s*.205,.19,1.075),(s*.335,.13,.895),.066,.052),((s*.335,.13,.895),(s*.305,.345,.880),.052,.037), # arm
              ((s*.10,-.31,.91),(s*.235,.045,.735),.108,.070),((s*.235,.045,.735),(s*.215,-.285,.455),.066,.048)] # leg
    seg+=[((0,-.20,.98),(0,.16,1.10),.12,.10),((0,.02,1.165),(0,.20,1.19),.055,.075),((0,.16,1.13),(0,.30,1.15),.078,.07)]    # core, aero hump, neck
    body=_caps('suit',seg,suit); parts=[body]
    g=[];bt=[];kn=[]
    for s in(-1,1):
        g+=[((s*.308,.325,.882),(s*.300,.405,.885),.043,.047),((s*.262,.43,.868),(s*.335,.425,.868),.026,.026),((s*.27,.395,.845),(s*.335,.39,.845),.02,.02)]
        bt+=[((s*.214,-.265,.47),(s*.213,-.30,.385),.056,.05),((s*.213,-.305,.375),(s*.222,-.13,.352),.046,.036)]
        kn+=[((s*.275,.05,.735),(s*.285,.01,.70),.038,.032),((s*.352,.125,.90),(s*.352,.15,.895),.03,.026)]
    parts+=[_caps('gloves',g,glove,.006,6),_caps('boots',bt,hard,.007,6),_caps('sliders',kn,hard,.006,6)]
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/claude/obj/43e159.glb'); bpy.context.view_layer.update()
    vis=M('visor',(.004,.005,.007),.3,.05,1); shell=M('shell',(.018,.019,.022),.1,.2,1); acc=M('hacc',(.80,.17,.015),0,.25,1)
    T=Matrix.Translation((0,.392,1.195))@Matrix.Rotation(math.radians(4),4,'X')@Matrix.Scale(.335,4)
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.type=='MESH' and not o.name.startswith('Icosphere'):
            n=o.name; mm=vis if n.startswith('Glass') else acc if 'tripe' in n or n.startswith(('SideL','Light')) else shell
            o.data.materials.clear(); o.data.materials.append(mm); mw=T@o.matrix_world; o.parent=None; o.matrix_world=mw; parts.append(o)
    for o in [o for o in bpy.data.objects if o not in b and o.type!='MESH']: bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
    for o in parts: m=o.matrix_world.copy(); o.parent=root; o.matrix_parent_inverse=Matrix(); o.matrix_basis=m
    return parts
