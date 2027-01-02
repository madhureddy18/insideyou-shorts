# python ride.py <frame0> <frame1> <outdir> <width> <height> <samples>
import sys,time,bpy,math
A0=sys.argv[1:]; sys.argv=['x','--','285']
exec(open('/home/claude/h2r/bridge.py').read()); exec(open('/home/claude/h2r/bike.py').read()); exec(open('/home/claude/h2r/rider.py').read())
f0,f1,out,W,Hh,S=int(A0[0]),int(A0[1]),A0[2],int(A0[3]),int(A0[4]),int(A0[5])
FPS=24; V=105.5      # m/s, about 380 km/h
root,fw,rw=load_bike(); load_rider(root)
def n(t,s,f): return math.sin(t*f*6.283+s*1.7)*.5+math.sin(t*f*2.37*6.283+s*4.1)*.3+math.sin(t*f*5.1*6.283+s*9.2)*.2
def e(x): x=max(0,min(1,x)); return x*x*(3-2*x)
# shots: first frame, last frame, start y, function of 0..1 -> (camera offset, look offset, lens)
def shotA(u): u=e(u); return Vector((-3.0-.25*math.sin(u*3.1),2.9-3.3*u,.62+.12*u)),Vector((.12,.12-.1*u,.70)),39
def shotB(u): u=e(u); return Vector((1.25-.55*u,-4.1+.75*u,.62+.35*u)),Vector((-.1,2.6,.62)),27
SH=[(1,72,0.,shotA),(73,120,742.,shotB)]
soft_=[]
def soft(loc,tgt,size,en,col):
    L=bpy.data.lights.new('s','AREA'); L.shape='RECTANGLE'; L.size,L.size_y=size; L.energy=en; L.color=col
    o=bpy.data.objects.new('s',L); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); o.visible_camera=False; o.parent=rig
rig=bpy.data.objects.new('rig',None); sc.collection.objects.link(rig)
soft((4.6,.8,3.0),(0,0,.6),(4,1.2),230,(1,.70,.42)); soft((-4.2,.6,3.8),(0,0,.7),(4.5,.7),150,(.72,.84,1))
c.parent=None; cam.dof.use_dof=True; cam.dof.aperture_fstop=4.5; cam.clip_start=.05
X0=-1.9
def pose(f):
    for a,b,y0,fn in SH:
        if f<=b+.99 or b==SH[-1][1]:
            t=(f-a)/FPS; y=y0+V*t; u=(f-a)/(b-a); co,lo,l=fn(u); tt=f/FPS
            P=Vector((X0+.05*n(tt,1,.5),y,.004*n(tt,2,6)))
            root.location=P; root.rotation_euler=(.004*n(tt,3,5),math.radians(1.2)*n(tt,4,.6),0); rig.location=(P.x,y,0)
            fw.rotation_euler=rw.rotation_euler=(-2.45*f,0,0)
            sh=Vector((n(tt,5,3.1),0,n(tt,6,3.7)))*.018; lk=Vector((n(tt,7,2.3),0,n(tt,8,2.9)))*.022
            C=Vector((X0,y,0))+co+sh; G=Vector((X0,y,0))+lo+lk; c.location=C
            q=(G-C).to_track_quat('-Z','Y'); c.rotation_mode='QUATERNION'; c.rotation_quaternion=q; cam.lens=l; cam.dof.focus_distance=(Vector((P.x,y+.1,.8))-C).length
            return
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.fps=FPS
for o in bpy.data.objects:
    if o.parent in(fw,rw) and o.type=='MESH': o.cycles.use_motion_blur=True; o.cycles.motion_steps=3
ob=[root,rig,fw,rw]
def key(f):
    for g in(f-1,f,f+1):
        # keep neighbours inside the same shot so cuts stay clean
        a,b=[(a,b) for a,b,_,_ in SH if a<=f<=b][0]; gg=g
        for a_,b_,y0,fn in SH:
            if a_==a: cur=(a_,b_,y0,fn)
        global SH_; SHs=SH[:]; SH[:]=[cur]; pose(gg); SH[:]=SHs
        for o in ob: o.keyframe_insert('location',frame=g); o.keyframe_insert('rotation_euler',frame=g)
        c.keyframe_insert('location',frame=g); c.keyframe_insert('rotation_quaternion',frame=g); cam.keyframe_insert('lens',frame=g); cam.dof.keyframe_insert('focus_distance',frame=g)
def clear():
    for d in ob+[c,cam]: d.animation_data_clear()
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
sc.render.resolution_x,sc.render.resolution_y=W,Hh; cy=sc.cycles; cy.samples=S; cy.sample_clamp_indirect=4; sc.render.use_persistent_data=True
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
import os; os.makedirs(out,exist_ok=True)
step=int(A0[6]) if len(A0)>6 else 1
for f in range(f0,f1+1,step):
    t0=time.time(); clear(); key(f); sc.frame_set(f); sc.render.filepath=f'{out}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t0,1),flush=True)
