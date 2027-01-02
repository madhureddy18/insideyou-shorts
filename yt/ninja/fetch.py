# Downloads the free models and textures (never stored in this repo). See CREDITS.md
import json,os,time,urllib.request as u
H={'User-Agent':'sketchtoroad/1.0'}
def g(x):
    for i in range(5):
        try: return u.urlopen(u.Request(x,headers=H),timeout=180).read()
        except Exception as e: err=e; time.sleep(5*(i+1))
    raise err
A='/home/claude/h2r/assets/'; O='/home/claude/obj/'; os.makedirs(A,exist_ok=True); os.makedirs(O,exist_ok=True)
F=lambda a: json.loads(g('https://api.polyhaven.com/files/'+a))
open(A+'sky.hdr','wb').write(g(F('qwantani_sunrise_puresky')['hdri']['2k']['hdr']['url']))
for a,n in [('asphalt_02','asphalt'),('concrete_wall_008','concrete')]:
    f=F(a)
    for k,s in [('Diffuse','col'),('Rough','rough'),('nor_gl','nor')]: open(f'{A}{n}_{s}.jpg','wb').write(g(f[k]['2k']['jpg']['url']))
HF='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
import gzip; P=json.loads(gzip.decompress(g(HF+'object-paths.json.gz')))
for k,n in [('cc5e33e96a6241afa88ec00cd6867b80','r1'),('43e1596b7548478ab4a12ee433cedd5d','43e159')]: open(f'{O}{n}.glb','wb').write(g(HF+P[k]))
print('ok')
