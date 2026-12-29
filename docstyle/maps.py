import json,math,os,urllib.request,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
P='/home/claude/pole'; os.makedirs(P+'/tiles',exist_ok=True); os.makedirs(P+'/map',exist_ok=True); F=P+'/fonts/'
def topo(f):
    T=json.load(open(f'{P}/node_modules/world-atlas/{f}.json')); s,tr=T['transform']['scale'],T['transform']['translate']; A=[]
    for a in T['arcs']:
        x=y=0; q=[]
        for dx,dy in a: x+=dx; y+=dy; q.append((x*s[0]+tr[0],y*s[1]+tr[1]))
        A.append(q)
    return T,A
def rings(g,A):
    def r(ix):
        o=[]
        for i in ix: q=A[i] if i>=0 else A[~i][::-1]; o+=q[1:] if o else q
        return o
    if g['type']=='Polygon': return [[r(x) for x in g['arcs']]]
    if g['type']=='MultiPolygon': return [[r(x) for x in p] for p in g['arcs']]
    if g['type']=='GeometryCollection': return [y for x in g['geometries'] for y in rings(x,A)]
    return []
def tile(z,x,y):
    p=f'{P}/tiles/{z}_{x}_{y}.png'
    if not os.path.exists(p):
        for k in range(4):
            try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=40).read(); open(p,'wb').write(d); break
            except Exception as e:
                if k==3: return None
    a=cv2.imread(p); return a
def dem(z,lo0,la1,lo1,la0):
    n=256*2**z; X=lambda lo:(lo+180)/360*n; Y=lambda la:(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n
    x0,x1,y0,y1=int(X(lo0)),int(X(lo1)),int(Y(la1)),int(Y(la0)); tx=range(x0//256,x1//256+1); ty=range(y0//256,y1//256+1); J=[(z,a,b) for a in tx for b in ty]
    with ThreadPoolExecutor(12) as e: R=list(e.map(lambda j:tile(*j),J))
    H=np.zeros((len(ty)*256,len(tx)*256),np.float32); miss=0
    for (q,a,b),t in zip(J,R):
        if t is None: miss+=1; continue
        t=t.astype(np.float32); H[(b-ty[0])*256:(b-ty[0]+1)*256,(a-tx[0])*256:(a-tx[0]+1)*256]=t[...,2]*256+t[...,1]+t[...,0]/256-32768
    print('tiles',len(J),'missing',miss); return H[y0-ty[0]*256:y1-ty[0]*256,x0-tx[0]*256:x1-tx[0]*256],(lambda lo,la:(X(lo)-x0,Y(la)-y0))
def font(n,s): return ImageFont.truetype(F+n+'.ttf',s)
def dark(name,z,box,ex,cities,out_w,big=()):
    H,pr=dem(z,*box); h,w=H.shape; k=out_w/w; H=cv2.resize(H,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); h,w=H.shape; q=lambda lo,la:(pr(lo,la)[0]*k,pr(lo,la)[1]*k)
    Hs=cv2.GaussianBlur(H,(0,0),1.1); gx=cv2.Sobel(Hs,cv2.CV_32F,1,0)*ex; gy=cv2.Sobel(Hs,cv2.CV_32F,0,1)*ex; nz=1/np.sqrt(gx*gx+gy*gy+1); sh=(-gx*.5-gy*.6+.62)*nz
    T,A=topo('land-10m' if z>6 else 'land-50m'); m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m)
    for g in T['objects']['land']['geometries']:
        for p in rings(g,A):
            for i,r in enumerate(p):
                r=[q(a,max(-84,min(84,b))) for a,b in r]
                if len(r)>2: d.polygon(r,fill=0 if i else 255)
    L=cv2.GaussianBlur(np.asarray(m).astype(np.float32)/255,(0,0),.8); land=np.clip(44+(sh-.62)*95,18,150); sea=np.full((h,w),19.,np.float32)
    dist=cv2.distanceTransform((np.asarray(m)<128).astype(np.uint8),cv2.DIST_L2,5); sea+=13*np.exp(-dist/26)
    I=land*L+sea*(1-L); T,A=topo('countries-10m' if z>6 else 'countries-50m'); b=np.zeros((h,w),np.uint8)
    for g in T['objects']['countries']['geometries']:
        for p in rings(g,A):
            for r in p:
                r=np.array([q(a,max(-84,min(84,b_))) for a,b_ in r]); 
                if r[:,0].max()<-50 or r[:,0].min()>w+50: continue
                cv2.polylines(b,[(r*8).astype(np.int32)],True,255,2,cv2.LINE_AA,3)
    I=I+0*b/255.; I=np.repeat(I[...,None],3,2)*np.array([1.03,1.,.985]); im=Image.fromarray(np.clip(I,0,255).astype(np.uint8)[...,::-1]); d=ImageDraw.Draw(im); f=font('courier',int(17*(1.5 if z>6 else 1.25)))
    for n,lo,la in cities:
        x,y=q(lo,la); d.ellipse((x-3,y-3,x+3,y+3),fill=(170,170,168)); d.text((x+8,y-10),n,font=f,fill=(168,168,166))
    for n,lo,la,s in big:
        x,y=q(lo,la); ff=font('courier',s); t=' '.join(n); d.text((x-d.textlength(t,font=ff)/2,y),t,font=ff,fill=(112,112,110))
    im.save(f'{P}/map/{name}.png'); json.dump({'z':z,'box':box,'k':k,'size':[w,h],'pts':{n:q(a,b_) for n,a,b_ in PTS}},open(f'{P}/map/{name}.json','w')); print(name,w,h)
PTS=[('hertford',-.08,51.8),('bergamo',9.67,45.65),('pune',73.86,18.75),('chennai',80.2,13.1)]
C=[('London',-.12,51.5),('Paris',2.35,48.86),('Madrid',-3.7,40.4),('Rome',12.5,41.9),('Berlin',13.4,52.5),('Vienna',16.4,48.2),('Warsaw',21,52.2),('Kyiv',30.5,50.4),('Athens',23.7,38),('Istanbul',29,41),('Cairo',31.2,30),('Baghdad',44.4,33.3),('Tehran',51.4,35.7),('Riyadh',46.7,24.7),('Dubai',55.3,25.2),('Kabul',69.2,34.5),('Karachi',67,24.9),('Delhi',77.2,28.6),('Mumbai',72.9,19),('Kolkata',88.4,22.6),('Colombo',79.9,6.9),('Tashkent',69.2,41.3),('Milan',9.2,45.2),('Dublin',-6.3,53.3)]
if __name__=='__main__':
    dark('world',6,(-22,64,100,-4),.012,C,5600,[('INDIA',79,21.5,46),('ITALY',13.2,42.6,24),('ENGLAND',-1.6,52.8,20)])
    dark('india',8,(69,23.5,88,6.5),.010,[('Mumbai',72.88,19.07),('Hyderabad',78.48,17.38),('Bengaluru',77.59,12.97),('Goa',73.95,15.4),('Kochi',76.27,9.93),('Visakhapatnam',83.2,17.7),('Vijayawada',80.65,16.5),('Madurai',78.1,9.9),('Coimbatore',76.96,11.0),('Nagpur',79.1,21.15),('Colombo',79.86,6.93),('Mysuru',76.65,12.3),('Tirupati',79.42,13.63),('Puducherry',79.83,11.94)],3400)
    # Antarctica: polar stereographic from the NASA image, dark print look
    src=cv2.imread('/home/claude/real440/cache/earth/day21k.jpg',cv2.IMREAD_REDUCED_COLOR_2); sh,sw=src.shape[:2]; N=3000; R=1.42; yy,xx=np.mgrid[0:N,0:N].astype(np.float32); u=(xx/N*2-1)*R; v=(yy/N*2-1)*R; r=np.hypot(u,v); sc=1/math.tan(math.radians(60+90)/2+0) if 0 else 1/math.tan(math.radians(45+30)); 
    lat=-(90-2*np.degrees(np.arctan(r*math.tan(math.radians(15))))); lon=np.degrees(np.arctan2(u,-v)); im=cv2.remap(src,((lon+180)/360*sw).astype(np.float32)%sw,((90-lat)/180*sh).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); hp=g-cv2.GaussianBlur(g,(0,0),28); T,A=topo('land-50m'); m=Image.new('L',(N,N),0); d=ImageDraw.Draw(m)
    def q(lo,la): rr=math.tan(math.radians((90+la)/2))/math.tan(math.radians(15)); return ((rr*math.sin(math.radians(lo))/R+1)/2*N,(-rr*math.cos(math.radians(lo))/R+1)/2*N)
    for gg in T['objects']['land']['geometries']:
        for p in rings(gg,A):
            r0=p[0]
            if max(b for a,b in r0)>-55: continue
            d.polygon([q(a,b) for a,b in r0 if b>-89.5],fill=255)
    cv2.circle; L=np.asarray(m).copy(); cv2.circle(L,(N//2,N//2),N//9,255,-1); Lf=cv2.GaussianBlur(L.astype(np.float32)/255,(0,0),1.); dist=cv2.distanceTransform((L<128).astype(np.uint8),cv2.DIST_L2,5); fade=np.clip((r-.16)/.2,0,1); rg=np.random.default_rng(2); ns=sum(cv2.resize(rg.normal(0,1,(n,n)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*a for n,a in ((14,3.),(40,2.5),(120,2.),(500,1.6)))
    I=(47+np.clip(hp*1.5,-30,45)*fade+ns*1.1)*Lf+(19+14*np.exp(-dist/24))*(1-Lf); b=np.zeros((N,N),np.uint8); cn,_=cv2.findContours(L,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(b,cn,-1,255,2,cv2.LINE_AA)
    for la in (-70,-80): rr=int(math.tan(math.radians((90+la)/2))/math.tan(math.radians(15))/R*N/2); [cv2.ellipse(b,(N//2,N//2),(rr,rr),0,a,a+1.2,110,2,cv2.LINE_AA) for a in np.arange(0,360,2.4)]
    for lo in range(0,360,30): p0,p1=q(lo,-86.5),q(lo,-60); cv2.line(b,tuple(int(c) for c in p0),tuple(int(c) for c in p1),60,1,cv2.LINE_AA)
    I=np.clip(I+b/255.*66,0,255).astype(np.uint8); im=Image.fromarray(I).convert('RGB'); d=ImageDraw.Draw(im); f=font('courier',30)
    for t,lo,la in (('80°S',14,-79.4),('70°S',10,-69.4)): d.text(q(lo,la),t,font=f,fill=(190,190,188))
    ff=font('courier',54); t='A N T A R C T I C A'; d.text((N*.5-d.textlength(t,font=ff)/2,N*.66),t,font=ff,fill=(175,175,173)); im.save(f'{P}/map/ant.png'); json.dump({'p87':q(20,-87),'pole':(N/2,N/2),'N':N},open(f'{P}/map/ant.json','w'))
