# Downloads the free models and textures (never stored in this repo). See CREDITS.md
import json,os,time,gzip,urllib.request as u,re
H={'User-Agent':'sketchtoroad/1.0'}
def g(x):
    for i in range(6):
        try: return u.urlopen(u.Request(x,headers=H),timeout=180).read()
        except Exception as e: err=e; time.sleep(5*(i+1))
    raise err
A='/home/claude/h2r/assets/'; O='/home/claude/obj/'; os.makedirs(A+'models',exist_ok=True); os.makedirs(O,exist_ok=True)
F=lambda a: json.loads(g('https://api.polyhaven.com/files/'+a))
def save(p,url):
    if not os.path.exists(p): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(g(url))
save(A+'sky.hdr',F('qwantani_sunrise_puresky')['hdri']['2k']['hdr']['url'])
for a,n in [('asphalt_02','asphalt'),('concrete_wall_008','concrete'),('concrete_floor_worn_001','gfloor'),('factory_wall','gwall2'),('corrugated_iron_02','gmetal')]:
    f=F(a)
    for k,s in [('Diffuse','col'),('Rough','rough'),('nor_gl','nor')]: save(f'{A}{n}_{s}.jpg',f[k]['2k']['jpg']['url'])
used=sorted(set(re.findall(r"put\('(\w+)'",open(os.path.dirname(os.path.abspath(__file__))+'/garage.py').read()+open(os.path.dirname(os.path.abspath(__file__))+'/shotdefs.py').read()))|{'combination_wrench','flathead_screwdriver','screwdriver'})
for a in used:
    x=F(a)['gltf']; x=x['1k' if '1k' in x else list(x)[-1]]['gltf']; d=f'{A}models/{a}/'; save(d+a+'.gltf',x['url'])
    for p,i in x['include'].items():
        q=os.path.normpath(d+p)
        if q.startswith(os.path.normpath(d)): save(q,i['url'])
HF='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
P=json.loads(gzip.decompress(g(HF+'object-paths.json.gz')))
for k,n in [('cc5e33e96a6241afa88ec00cd6867b80','r1'),('43e1596b7548478ab4a12ee433cedd5d','43e159'),('349790f8fdbe4d82bbd04240d8c9a5fb','jet'),('cfdc150d16314406b2c21b172608d9e5','imp'),('414dd8615bb24b798807fd187cedfe73','turbo')]: save(f'{O}{n}.glb',HF+P[k])
print('ok',len(used))
