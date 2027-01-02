exec(open('/home/claude/h2r/garage.py').read())
a=sys.argv[sys.argv.index('--')+1:]
root,fw,rw=load_bike(); strip(STRIP)
lift(.1,0,118); root.location=(.1,0,.462); root.rotation_euler=(0,0,math.radians(118))
# paddock stands
red=flat('standred',(.55,.03,.02),.35)
for yy in(-.70,.72):
    pass
V={'wide':((1.75,-3.55,1.25),(-.28,1.1,1.16),27),'bike':((.9,-2.5,.75),(0,.1,.6),45),'tools':((-1.3,1.6,1.75),(-2.1,4.4,1.7),32)}
p,t,l=V[a[4]]; aim(p,t); cam.lens=l; cam.dof.use_dof=True; cam.dof.focus_distance=(Vector(p)-Vector((0,0,1.0) if a[4]!='tools' else (-2,4.4,1.8))).length; cam.dof.aperture_fstop=3.5
sc.render.resolution_x,sc.render.resolution_y=int(a[0]),int(a[1]); cy.samples=int(a[2]); sc.render.filepath=a[3]
t0=time.time(); bpy.ops.render.render(write_still=True); print('SECS',time.time()-t0)
