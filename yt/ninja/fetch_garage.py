import json,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
H={'User-Agent':'sketchtoroad/1.0'}
g=lambda x:u.urlopen(u.Request(x,headers=H),timeout=180).read()
B='/home/claude/h2r/assets/models/'
L='''metal_tool_chest metal_toolbox tool_cart combination_wrench ratchet_wrench adjustable_wrench pipe_wrench pliers tongue_groove_pliers screwdriver screwdrivers_02 flathead_screwdriver cross_pein_hammer Drill_01 bench_vice_01 drill_press_01 steel_frame_shelves_01 steel_frame_shelves_03 worn_metal_rack metal_office_desk industrial_storage_cart portable_welding_cart old_military_compressor overhead_crane rollershutter_door hanging_industrial_lamp caged_hanging_light mounted_fluorescent_lights desk_lamp_arm_01 metal_stool_01 barrel_03 Barrel_01 metal_jerrycan small_oil_can_01 oil_tin lubricant_spray spray_paint_bottles korean_fire_extinguisher_01 old_tyre plastic_crate_01 cardboard_box_01 modular_airduct_circular_01 power_box_01 wall_clock standing_chalkboard_01 rusted_hacksaw brass_blowtorch retro_multimeter clipboard'''.split()
def one(a):
    try:
        f=json.loads(g('https://api.polyhaven.com/files/'+a))['gltf']
        r='1k' if '1k' in f else list(f)[-1]; x=f[r]['gltf']; d=B+a+'/'; os.makedirs(d,exist_ok=True)
        open(d+a+'.gltf','wb').write(g(x['url']))
        for p,i in x['include'].items():
            q=os.path.normpath(d+p)
            if not q.startswith(os.path.normpath(d)): continue
            os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(g(i['url']))
        return a,'ok'
    except Exception as e: return a,repr(e)[:80]
with T(8) as p:
    for r in p.map(one,L):
        if r[1]!='ok': print(r)
def tex(a,n,res='2k'):
    f=json.loads(g('https://api.polyhaven.com/files/'+a))
    for k,s in [('Diffuse','col'),('Rough','rough'),('nor_gl','nor')]: open(f'/home/claude/h2r/assets/{n}_{s}.jpg','wb').write(g(f[k][res]['jpg']['url']))
for a,n in [('concrete_floor_worn_001','gfloor'),('red_brick_03','gwall'),('factory_wall','gwall2'),('corrugated_iron_02','gmetal')]:
    try: tex(a,n); print(n,'ok')
    except Exception as e: print(a,repr(e)[:80])
P=json.load(__import__('gzip').open('/home/claude/obj/object-paths.json.gz'))
for k in ['7c4b35c5cf8f43aa89924008971b90cd','dd5bce9ea5ef408e96858fd0e5c93421','43e1596b7548478ab4a12ee433cedd5d']:
    open(f'/home/claude/obj/{k[:6]}.glb','wb').write(g('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+P[k]))
