from eng import *
import sys,re,subprocess,glob
from multiprocessing import Pool
FPS=30; DUR=67.0
VO=dict(v01=.25,v02=5.85,v03=12.35,v04=17.1,v05=21.7,v06=28.25,v07=36.1,v08=43.85,v09=52.05,v10=58.35,v11=61.5)
WD=dict(v01=[(0,.83,'Two riders.'),(1.23,2.15,'Two motorcycles.'),(2.62,3.83,'One destination…'),(4.48,5.39,'the South Pole.')],
v02=[(0,1.56,'−20 degrees…'),(1.92,2.46,'on a good day.'),(3.13,3.70,'And after'),(3.85,4.7,'15 days…'),(5.65,6.28,'they made it.')],
v03=[(0,1.06,'Now the crazy part.'),(1.43,2.7,'Their bikes were almost stock.'),(2.96,4.5,'Royal Enfield Himalayans.')],
v04=[(0,2.64,'So how does a small engine survive…'),(2.83,4.3,'where the air runs out?')],
v05=[(0,.84,'The higher you climb,'),(1.16,1.83,'the thinner the air.'),(2.45,3.73,"An old carburettor doesn't notice."),(3.95,5.1,'It keeps pouring in fuel…'),(5.31,6.32,'and the engine chokes.')],
v06=[(0,1.56,'But the Himalayan has fuel injection.'),(2.04,4.11,'A tiny sensor feels the air pressure drop.'),(4.54,5.54,'The computer cuts the fuel.'),(6.18,7.6,'And the engine keeps running clean.')],
v07=[(0,1.77,"It can't bring the lost power back."),(2.29,3.69,'So this engine pulls early.'),(4.09,5.4,'34 newton metres…'),(5.71,7.47,'at just 4,000 revs.')],
v08=[(0,.26,'Now…'),(.46,1.32,'follow the parts.'),(1.89,2.3,'The frame?'),(2.66,3.69,'First designed in England.'),(4.24,4.68,'The brakes?'),(5.12,5.63,'By Brembo,'),(5.78,6.55,'an Italian company…'),(6.92,7.99,'and made in India.')],
v09=[(0,1.74,'And it all comes together here.'),(2.27,2.67,'Chennai.'),(3.25,5.06,'More than 3,000 motorcycles…'),(5.24,6.03,'every single day.')],
v10=[(0,1.18,'From a pencil sketch…'),(1.44,2.78,'to the bottom of the world.')],
v11=[(0,1.6,'Which machine should we open up next?'),(1.91,2.34,'Comment it.'),(2.7,2.96,'And follow,'),(3.15,4.39,'Sketch to Road.')])
CAPS=[]
for k,ph in WD.items():
    for a,b,s in ph:
        w=s.split(); n=[len(x)+1.6 for x in w]; T=sum(n); x=a
        for i,(q,l) in enumerate(zip(w,n)): e=x+(b-a)*l/T; CAPS.append((VO[k]+x,VO[k]+(e if i<len(w)-1 else b+.22),q)); x=e
CAPS=[(a,min(b,CAPS[i+1][0]) if i+1<len(CAPS) else b,s) for i,(a,b,s) in enumerate(CAPS)]
FAST=[]
def fast(a,b,n=8): FAST.append((a,b,n))
# ------------------------------------------------------------------ assets
A={}
def ell(cx,cy,rx,ry,turns=1.12,a0=-2.2,wob=.03,n=70,seed=0): return [(cx+rx*(1+wob*math.sin(a*2.3+seed)+.035*(a-a0)/6)*math.cos(a),cy+ry*(1+wob*math.cos(a*1.7+seed)+.05*(a-a0)/6)*math.sin(a)) for a in np.linspace(a0,a0+turns*2*math.pi,n)]
def bez(p0,p1,p2,n=60): p0,p1,p2=map(np.array,(p0,p1,p2)); return [tuple((1-u)**2*p0+2*u*(1-u)*p1+u*u*p2) for u in np.linspace(0,1,n)]
def fr(t,h=None,q=1): im=cv2.imread(f'{FR}/{int(t*24):05d}.jpg'); return im if h is None else cv2.resize(im,(int(864*h/1536),h),interpolation=cv2.INTER_AREA)
def silh(name,hh):
    a=cv2.imread(f'{P}/cut/{name}.png',-1)[...,3]; ys,xs=np.where(a>20); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=hh/a.shape[0]; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[::-1]; a=cv2.copyMakeBorder(a,0,60,60,60,cv2.BORDER_CONSTANT); h,w=a.shape; a=a.astype(np.float32)*np.linspace(1,.25,h)[:,None]; a=cv2.GaussianBlur(a,(0,0),sigmaX=11,sigmaY=15); return Spr(pre(np.full((h,w,3),(92,62,38),np.float32),a*.85),ay=0)
def smoke(seed,h=420,dark=True):
    n=sum(rngnoise(h,h,c,seed+c)*a for c,a in ((150,1.),(60,.6),(24,.34),(9,.16))); yy,xx=np.mgrid[-1:1:h*1j,-1:1:h*1j]; r=np.hypot(xx,yy); a=np.clip((n*.42+1.05-r*1.55)*1.6,0,1)*np.clip((1-r)*4,0,1); g=np.clip((38 if dark else 226)+n*(20 if dark else 14),0,255); g=halftone(g.astype(np.float32),5.6,.78,.25); return Spr(pre(np.repeat(g[...,None],3,2),a*255*.93))
def grain_snow(n,seed,smin,smax): r=np.random.default_rng(seed); return r.uniform(0,1,(n,2)),r.uniform(smin,smax,n),r.uniform(.4,1,n)
def load():
    A['pap']=paper(1); A['drk']=paper(4,True); im=cv2.imread(P+'/cut/snow.png').astype(np.float32); h,w=im.shape[:2]
    im=im[:int(h*.985)]; g=im.mean(2,keepdims=True); yy=np.linspace(0,1,im.shape[0])[:,None,None]; q=im/255.; q=np.clip((q-.5)*1.42+.46,0,1); q=q*np.array([1.06,1.0,.86]); q=q*(1-.42*np.clip(1-yy*3.2,0,1)); q=np.clip(q+(halftone(np.clip(q.mean(2)*255,0,255).astype(np.float32),6.5,.78,1.)/255-q.mean(2))[...,None]*.13*(yy<.56),0,1); A['snow']=Spr(np.dstack([(q*255).astype(np.uint8),np.full(q.shape[:2],255,np.uint8)])); A['snow_h']=im.shape[0]
    A['red']=Spr(np.dstack([(np.clip(cv2.GaussianBlur(q.mean(2).astype(np.float32),(0,0),2)[...,None]*np.array([60,46,255.]),0,255)).astype(np.uint8),np.full(q.shape[:2],255,np.uint8)]))
    for n in('riderA','riderB','riderF'): A[n]=sticker(n,1050,False,0,.6,False); A[n+'s']=silh(n,1050); A[n+'c']=sticker(n,900,True,10)
    A['poleC']=sticker('pole',1300,False,0,.5,False); A['poleS']=silh('pole',1300); A['side']=sticker('side',640); A['sideS']=sticker('side',150,edge=4,dots=.15); A['sideB']=sticker('side',860,edge=11); A['eng']=sticker('engine',900,edge=11); A['carb']=sticker('carb',760,edge=11,gam=.95); A['sens']=sticker('sensor',430,edge=11,gam=.7); A['ecu']=sticker('ecu',400,edge=10); A['brake']=sticker('brake',820,edge=11)
    f=cv2.imread(P+'/cut/side_frame.png',-1); full=cv2.imread(P+'/cut/side.png',-1); f[330:620,1090:1165,3]=np.where(f[330:620,1090:1165,3]>0,f[330:620,1090:1165,3],0)
    ys,xs=np.where(full[...,3]>20); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; k=860/(y1-y0); m=cv2.resize(f[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_AREA); al=cv2.copyMakeBorder(m[...,3],37,37,37,37,cv2.BORDER_CONSTANT); g=cv2.cvtColor(cv2.copyMakeBorder(m[...,:3],37,37,37,37,cv2.BORDER_CONSTANT),cv2.COLOR_BGR2GRAY).astype(np.float32); g=np.clip(.55+g/255.*1.3,0,1)[...,None]; gl=cv2.GaussianBlur(al.astype(np.float32),(0,0),16)*.7; aa=np.maximum(al,gl); A['frameY']=Spr(pre(np.array(Y)*(g*(al[...,None]>40)+(al[...,None]<=40)),aa)); A['frameC']=sticker('side_frame',520,edge=10,gam=.6)
    A['world']=Spr(np.dstack([cv2.imread(P+'/map/world.png'),np.full(cv2.imread(P+'/map/world.png').shape[:2],255,np.uint8)])); A['india']=Spr(np.dstack([cv2.imread(P+'/map/india.png'),np.full(cv2.imread(P+'/map/india.png').shape[:2],255,np.uint8)])); A['ant']=Spr(np.dstack([cv2.imread(P+'/map/ant.png'),np.full((3000,3000),255,np.uint8)]))
    A['p_line']=photo(fr(23.6),430,560,focus=(.5,.62)); A['p_weld']=photo(fr(31.4),430,560,focus=(.4,.55)); A['p_clay']=photo(fr(41.),430,560,focus=(.5,.5)); A['p_dyno']=photo(fr(70),430,560,focus=(.5,.55)); A['p_eng']=photo(fr(49),400,460,focus=(.5,.5)); A['p_line2']=photo(fr(22.6),520,400,focus=(.5,.62))
    sk=cv2.imread('/home/claude/real440/render/sketch.png'); A['sk0']=sk
    k=1500/sk.shape[1]; sk=cv2.resize(sk,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); A['sketch']=Spr(np.dstack([sk,np.full(sk.shape[:2],255,np.uint8)]))
    for i in range(4): A[f'sm{i}']=smoke(i+1); A[f'pf{i}']=smoke(i+11,dark=False)
    A['mov']=[None]*200
    for i in range(150):
        im=fr((1404+i)/24,1180); im=im[60:1000,20:660]; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); hot=np.clip((im[...,2].astype(np.float32)-im[...,0]-105)/60,0,1)[...,None]; b=np.repeat(halftone(np.clip(g*1.35,0,255),5.6,.78,.25)[...,None],3,2); b=b*(1-hot)+im*hot; b=cv2.copyMakeBorder(b.clip(0,255).astype(np.uint8),12,12,12,12,cv2.BORDER_CONSTANT,value=(240,240,240)); A['mov'][i]=Spr(np.dstack([b,np.full(b.shape[:2],255,np.uint8)]))
    A['jw']=json.load(open(P+'/map/world.json')); A['ji']=json.load(open(P+'/map/india.json')); A['ja']=json.load(open(P+'/map/ant.json'))
    rid=np.zeros((900,1700),np.float32); xs=np.arange(1700); base=np.interp(xs,[0,250,520,760,980,1190,1290,1420,1700],[880,790,640,520,330,120,40,170,420]); rg=np.random.default_rng(4); base=base+sum(np.interp(xs,np.linspace(0,1700,n),rg.uniform(-1,1,n))*a for n,a in ((24,34),(70,15),(260,6))); A['ridge']=base; yy=np.arange(1600)[:,None]; al=np.clip(yy-base+.5,0,1)
    wm=cv2.imread(P+'/map/world.png',0); tx=wm[1500:2300,4000:4850]; tx=cv2.resize(tx,(1700,1600),interpolation=cv2.INTER_CUBIC).astype(np.float32); tx=tone(tx,1,99,.75); sn=np.clip((base+210+rngnoise(1600,1700,30,3)*38-yy)/60,0,1); tx=tx*(1-sn*.75)*.72+sn*235*(.55+.45*tx/255); A['mtn']=Spr(pre(np.repeat(halftone(tx,5.6,.78,.35)[...,None],3,2),al*255))
# ------------------------------------------------------------------ small animated pieces
def pop(c,sp,x,y,t,a,rot=0.,k=1.,d=.32,par=1.,al=1.,frm=1.55,**kw):
    if t<a: return
    u=(t-a)/d; q=expo(u); c.put(sp,x,y,k*mix(frm,1,q),rot+(1-q)*.05,al*cl(u*4),par=par,**kw)
def slide(c,sp,x,y,t,a,dx=0,dy=0,rot=0.,k=1.,d=.55,r0=.18,al=1.,par=1.):
    if t<a: return
    q=eo((t-a)/d,5); s=math.sin((t-a)*1.1+x)*.004; c.put(sp,x+dx*(1-q),y+dy*(1-q),k,rot+r0*(1-q)+s,al*cl((t-a)*14),par=par)
def typed(s,t,a,cps=26): return s[:max(0,int((t-a)*cps))]
def tline(c,s,x,y,t,a,fn='elite',size=54,col=INK,cps=26,align='l',**k):
    q=typed(s,t,a,cps)
    if not q: return
    sp=text(q,fn,size,col,**k); f=font(fn,size); w0=f.getlength(s); x0=x if align=='l' else x-w0/2; c.put(sp,x0+f.getlength(q)/2,y+0*(sp.h),1.)
def flash(c,t,a,col,d=.18,al=1.):
    if a<=t<a+d: c.d[:]=(c.d*(1-(1-(t-a)/d)*al)+np.array(col)*((1-(t-a)/d)*al)).astype(np.uint8)
S1=grain_snow(420,1,.5,1.6)
def blow(c,t,v=1.,al=.8,seed=0,zoom=0.):
    p,s,b=S1; x=((p[:,0]+t*.62*v*(0.5+s*.55)+seed*.37)%1.15-.07)*W; y=((p[:,1]+t*.13*v*s+.02*np.sin(t*3+p[:,0]*20))%1.1-.05)*H; r=s*1.9
    for i in range(len(p)):
        dx=int(10*s[i]*v+2); cv2.line(c.d,(int(x[i]),int(y[i])),(int(x[i])-dx,int(y[i])-dx//5),(250,246,240) if b[i]>.55 else (226,218,206),max(1,int(r[i])),cv2.LINE_AA)
def paperbg(c,ox=0,oy=0): c.put(A['pap'],ox*.3,oy*.3,1.02,hud=True)
def darkbg(c): c.put(A['drk'],0,0,1.02,hud=True)
# ------------------------------------------------------------------ 1  the hook
HZ=0
def world1(c,z=1.,y=0,red=False,x=0): c.put(A['red' if red else 'snow'],x,y,1.02*z,par=1.)
def s1(c,t):
    sh=A['snow_h']*1.02
    if t<2.72:                                          # both riders, words standing behind them
        u=t/2.72; z=1.06+.05*u+.08*eio((t-1.42)/.3); c.cam=(0,20*u,z,-.012+.02*u); c.put(A['snow'],0,-40,.94,par=.35)
        for i,(w,x,y,sz,a,cc) in enumerate((('THEY RODE THESE',0,-560,138,-.2,WH),('TO THE',0,-412,104,.05,WH),('SOUTH POLE',0,-240,196,.18,Y))):
            q=expo((t-a)/.4) if a>0 else 1.; c.put(text(w,'anton',sz,cc,worn=.55,shadow=.55),x,y+46*(1-q),mix(1.35,1,q),0,cl((t-a)*9) if a>0 else 1,par=.62)
        for n,x,y,k in (('riderB',-222,388,.72),('riderA',222,410,.75)): e=1+.0*t; c.put(A[n+'s'],x+14,y+525*k-118*k,k*1.03,ky=k*.24); c.put(A[n],x,y,k,par=1.)
    elif t<4.68:                                        # one destination: helmet, then up and away
        u=(t-2.72)/1.96; c.cam=(0,-330+20*u,1.62+.22*u,.03-.03*u); c.put(A['snow'],0,-60,.94,par=.3); w=('ONE','DESTINATION'); 
        q=expo((t-2.87)/.35); c.put(text('ONE','anton',330,WH,worn=.55,shadow=.5),0,-545+60*(1-q),.62,0,cl((t-2.87)*9),par=.8); q=expo((t-3.25)/.35); c.put(text('DESTINATION','anton',222,Y,worn=.5,shadow=.6),0,-352+40*(1-q),.62,0,cl((t-3.25)*9),par=.8)
        c.put(A['riderFs'],0,900,1.0); c.put(A['riderF'],0,398,1.12)
        q=expo((t-3.25)/.35); 0
    else:                                               # the pole
        a=4.68; u=(t-a)/1.07; k=1.0+.07*u+.10*(1-expo((t-a)/.5)); c.cam=(0,0,k,.0); rd=4.86<=t<5.0; c.put(A['red' if rd else 'snow'],0,-40,.94,par=.5)
        q=expo((t-4.73)/.35); c.put(text('THE','anton',120,WH,worn=.5,shadow=.5),-318,-560,1,0,cl((t-4.73)*9),par=.8); c.put(text('SOUTH','anton',330,WH,worn=.6,shadow=.55),0,-330,mix(1.4,1,q),0,cl((t-4.73)*9),par=.8); q=expo((t-4.93)/.35); c.put(text('POLE','anton',430,RED,worn=.6,shadow=.55),0,40,mix(1.4,1,q),0,cl((t-4.93)*9),par=.8)
        for n,x,y,kk in (('riderB',-330,470,.40),('riderA',352,486,.42)): c.put(A[n+'s'],x+8,y+525*kk-118*kk,kk*1.03,ky=kk*.24); c.put(A[n],x,y,kk)
        c.put(A['poleS'],10,775,.9,ky=.12); c.put(A['poleC'],0,238,.86)
    blow(c,t,1.3 if t<4.68 else 1.8); flash(c,t,4.68,WH,.12,.9); flash(c,t,2.72,WH,.10,.7)
    if t<.12: flash(c,t,0,WH,.12,.55)
fast(0,.2,4); fast(1.42,1.72,6); fast(2.6,2.95,8); fast(4.55,4.95,8)
# ------------------------------------------------------------------ 2  cold, then the map
def s2a(c,t):
    u=t-5.75; paperbg(c); c.cam=(0,-6*u,1.+.018*u,0); v=-int(round(20*eo((t-5.9)/.95,3))); s=f'−{abs(v)}°C'
    # thermometer
    x=-330; q=eo((t-5.8)/.5); h=760*q; c.rect(x,-60,86,h+20,INK); c.rect(x,-60,70,max(0,h),(232,234,235)); lv=mix(640,190,eo((t-5.9)/1.0,3)); c.rect(x,-60+380-lv/2,34,lv*q,RED); c.disc(x,350,74*q,INK); c.disc(x,350,60*q,RED)
    for i in range(9): c.rect(x+70,-400+i*78,30 if i%2 else 48,5,INK,cl((t-6-i*.03)*8))
    pop(c,text(s,'anton',300,INK,worn=.55),110,-150,t,5.88,d=.3,frm=1.25); c.mark(ell(112,-140,345,215,1.14,seed=2),12,Y,eio((t-6.75)/.5),1,.25,.3)
    tline(c,'on a GOOD day',-150,140,t,7.72,size=74,cps=30); c.mark([(-140,190),(60,184),(330,192)],9,RED,eio((t-8.12)/.25),1,.3)
def antcam(t):
    p=np.array(A['ja']['pole'])-1500; a=eio((t-8.95)/1.35); z=mix(.62,5.6,a)*(1+.03*(t-9)); return p,z,a
def s2b(c,t):
    darkbg(c); p,z,a=antcam(t); q87=np.array(A['ja']['p87'])-1500; mid=(p+q87)/2; tgt=mid*a+np.array([0,-20.])*(1-a); c.cam=(tgt[0]-0*a,tgt[1]+ (60/z)*a,z,.05-.10*eio((t-8.9)/3.2)); c.put(A['ant'],0,0,1.)
    w=1/z
    R=np.hypot(*(q87-p))
    for k in (1,2,3): c.mark([(p[0]+R*k/3*math.cos(b),p[1]+R*k/3*math.sin(b)) for b in np.linspace(0,6.3,90)],2*w,(150,150,148),1,.55*a)
    if t>9.7:
        n=text('87°S','courier',44,(205,205,203)); c.put(n,q87[0]+64*w*1.1,q87[1]-44*w,w,0,cl((t-9.7)*6)); c.disc(q87[0],q87[1],13*w,Y,cl((t-9.7)*8)); rt=bez(q87,(q87+p)/2+np.array([-26,10]),p); f=eio((t-9.95)/1.5); e=c.mark(rt,8*w,Y,f,1,0); c.disc(p[0],p[1],15*w,WH,cl((t-9.8)*8)); c.disc(p[0],p[1],26*w,WH,cl((t-9.8)*8),3)
        if e is not None and f<1.01: 
            c.put(A['sideS'],e[0]-46*w,e[1]-52*w,w*.85,.0); c.put(A['sideS'],e[0]+80*w,e[1]+22*w,w*.85,.03)
        d=int(1+14*f); c2=c.cam; c.cam=(0,0,1,0); c.put(text('DAY','anton',70,WH,worn=.4),-300,-650,1,0,cl((t-9.9)*6)); c.put(text(str(d),'anton',230,Y,worn=.5),-300,-500,1,0,cl((t-9.9)*6)); c.put(text(f'{int(round(400*f))} KM','anton',90,WH,worn=.4),300,-560,1,0,cl((t-9.9)*6)); c.put(text('RIDDEN ON ICE','courier',36,(200,200,198)),300,-480,1,0,cl((t-9.9)*6))
        if t>11.46: 
            slide(c,A['p_pole'],170,-90,t,11.5,dx=500,dy=-200,rot=.06,k=.98); pop(c,text('16 DEC 2021','anton',84,INK,hl=Y,worn=.4),-170,210,t,11.62,rot=-.04)
        c.cam=c2
    flash(c,t,11.46,WH,.2,.95)
fast(5.6,6.0,8); fast(8.75,9.1,8); fast(9.1,10.2,3); fast(11.46,11.9,5)
# ------------------------------------------------------------------ 3  almost stock
def s3(c,t):
    paperbg(c,t*8); u=t-12.25; c.cam=(0,0,1+.02*u,-.004*u); 
    if t<15.2: tline(c,'now the crazy part:',0,-640,t,12.35,size=66,cps=24,align='c')
    slide(c,A['sideB'],0,60,t,13.05,dx=-1500,rot=-.012,r0=-.05,d=.6,k=.79)
    q=eio((t-13.95)/.35)
    if q>0 and t<15.2: sp=text('ALMOST STOCK','anton',150,INK,hl=Y,worn=.55); c.put(sp,0,-440,1*mix(1.2,1,expo((t-13.95)/.3)),-.025,cl((t-13.95)*10))
    for s,x,y,a,p in (('studded tyres',300,545,14.35,((330,505),(440,460),(392,345))),('smaller sprocket',-255,560,14.6,((-330,520),(-400,440),(-318,300))),('no oil cooler',-250,-235,14.85,((-60,-235),(60,-190),(110,60)))):
        tline(c,s,x,y,t,a,size=48,cps=46,align='c',col=INK); c.mark(bez(*p),7,RED,eio((t-a-.1)/.25),1,.25)
        if t>a+.33: e=np.array(p[2]); d=e-np.array(p[1]); d=d/np.hypot(*d); n=np.array([-d[1],d[0]]); c.mark([tuple(e-d*26+n*18),tuple(e),tuple(e-d*26-n*18)],7,RED,1,1,.2)
    c.put(text('bike: illustration','courier',30,(70,70,68)),0,612,1,0,cl((t-13.4)*5))
    if t>15.25: pop(c,text('ROYAL ENFIELD','anton',112,INK,worn=.5),0,-635,t,15.22,frm=1.3); pop(c,text('HIMALAYAN','anton',210,INK,worn=.5),0,-465,t,15.62,frm=1.3); c.put(text("411 cc, the 440's older brother",'courier',42,INK,bg=Y,pad=(16,11)),0,-318,1,0,cl((t-16.0)*7))
fast(12.12,12.45,8); fast(13.05,13.4,5)
# ------------------------------------------------------------------ 4  the question
def s4(c,t):
    if t<19.93:
        u=t-17; darkbg(c); c.cam=(0,0,1+.05*u,0); r=math.sin(u*5)*.004; b=1+.012*math.sin(u*9); c.disc(0,20,470,(40,40,40),.7*cl(u*4)); slide(c,A['eng'],0,60,t,17.0,dy=1300,rot=r-.02,k=b*.88,d=.6)
        c.mark(ell(0,68,440,452,1.1,seed=1),14,Y,eio((t-17.75)/.6),1,.25,.35); c.put(text('HOW DOES IT','play',92,WH),0,-650,1,0,cl((t-17.2)*7)); c.put(text('survive?','play',150,Y),0,-535,mix(1.3,1,expo((t-18.9)/.3)),0,cl((t-18.9)*9))
    else:
        W4=((19.93,'where',0),(20.36,'the air',1),(20.86,'runs',0),(21.14,'out?',1)); i=max(j for j,w in enumerate(W4) if t>=w[0]); a,s,y=W4[i]
        c.fill(Y if y else (20,20,20)); 
        if not y: darkbg(c)
        q=expo((t-a)/.22); c.cam=(0,0,1+.10*(t-a),0); c.put(text(s,'play',250,INK if y else Y),0,-60,mix(1.6,1,q),-.02,cl((t-a)*16))
fast(16.85,17.35,8); fast(19.93,20.05,5); fast(20.36,20.48,5); fast(20.86,20.96,5); fast(21.14,21.24,5)
# ------------------------------------------------------------------ 5  thinner air; the carburettor
_r=np.random.default_rng(7); AX=_r.uniform(-560,560,2600); AYH=_r.uniform(0,1,2600); AU=_r.uniform(0,1,2600); AK=_r.uniform(0,6.28,2600)
def s5a(c,t):
    paperbg(c); u=eio((t-21.6)/2.35); c.cam=(mix(-120,60,u),mix(330,-250,u),1.02+.05*u,0); keep=AU<np.exp(-1.9*AYH)
    for i in np.where(keep)[0]:                                                 # air: crowded low, almost empty high
        y=900-AYH[i]*1950+6*math.sin(t*3+AK[i]); x=AX[i]*1.35+8*math.sin(t*2+AK[i]*2); q=c.pt((x,y))[0]
        if -5<q[0]<W+5 and -5<q[1]<H+5: cv2.circle(c.d,(int(q[0]*8),int(q[1]*8)),int(6.2*8),(166,120,52),-1,cv2.LINE_AA,3)
    c.put(A['mtn'],0,780); f=eio((t-21.7)/2.2); xs=np.linspace(250,1278,90); B=A['ridge']; sm=np.convolve(np.pad(B,30,'edge'),np.ones(61)/61,'valid'); pts=[(x-850,sm[int(x)]-20-6) for x in xs]; e=c.mark(pts,11,Y,f,1,0)
    if e is not None: j=min(88,int(f*89)); an=math.atan2(pts[j+1][1]-pts[j][1],pts[j+1][0]-pts[j][0]); c.put(A['sideS'],e[0]+30*math.sin(an),e[1]-66*math.cos(an),1.05,an*.85)
    cm=c.cam; c.cam=(0,0,1,0); al=int(round(5000*f/50)*50); c.put(text('ALTITUDE','courier',44,INK,bg=(218,222,224),pad=(10,6)),-300,-690,1); c.put(text(f'{al:,} m','anton',150,INK,worn=.5),-255,-590,1); c.put(text('AIR LEFT','courier',44,INK,bg=(218,222,224),pad=(10,6)),330,-690,1); c.put(text(f'{int(round(100*math.exp(-al/8100)))}%','anton',150,RED,worn=.5),330,-590,1); c.cam=cm
def drop(c,x,y,k,col): c.disc(x,y+k*.4,k*.62,col); q=c.pt([(x-k*.56,y+k*.12),(x,y-k*1.1),(x+k*.56,y+k*.12)]); cv2.fillPoly(c.d,[(q*8).astype(np.int32)],tuple(int(v) for v in col),cv2.LINE_AA,3)
def s5b(c,t):
    paperbg(c,-t*8); u=t-24.0; sh=0
    if t>27.02: sh=1-lin(27.02,27.9,t); c.sh=(math.sin(t*91)*16*sh,math.cos(t*77)*12*sh)
    c.cam=(0,0,1+.02*u,0)
    if t<27.0:
        slide(c,A['carb'],-40,-150,t,24.0,dx=1400,rot=.02,r0=.14); 
        if t>24.5: pop(c,text('OLD CARBURETTOR','anton',104,INK,hl=Y,worn=.5),0,-620,t,24.5,rot=-.02)
        if t>25.6:
            for i in range(9):
                p=((t-25.6)*1.5+i/9)%1.; 
                if t-25.6>p/1.5*0+i*.07: drop(c,38+10*math.sin(i*9),232+p*250,24,(0,196,240))
        a=cl((t-24.7)*5); k=eio((t-24.9)/1.4)
        for s,y,v,col in (('AIR',530,1-.42*k,(166,120,52)),('FUEL',612,1.,(0,196,240))): c.put(text(s,'anton',60,INK),-400,y,1,0,a); c.rect(90,y,760,54,(196,198,200),a); c.rect(90-380+380*v,y,760*v,54,col,a)
        if t>26.05: c.put(text('SAME FUEL. LESS AIR.','elite',54,RED),0,-505,1,0,cl((t-26.05)*8))
    else:
        c.put(A['eng'],0,60,1.02,.02*math.sin(t*60)*sh)
        for i in range(12):
            p=t-27.05-i*.055
            if p>0: c.put(A[f'sm{i%4}'],-150+260*math.sin(i*2.4)-p*160,-330-p*330+90*math.cos(i*3),.45+p*1.5,i+p*.6,cl(p*8)*cl(1.35-p))
        pop(c,text('CHOKES','anton',330,RED,worn=.6,shadow=.35),0,-480,t,27.22,rot=-.05,frm=1.8,d=.22)
    flash(c,t,27.0,RED,.22,.95); c.sh=(0,0)
fast(21.5,21.75,6); fast(23.85,24.4,8); fast(27.0,27.45,5)
# ------------------------------------------------------------------ 6  the sensor
def s6(c,t):
    darkbg(c)
    if t<30.12:
        u=t-28.15; z=1+.03*u+1.5*ein((t-29.3)/.82,3); c.cam=(mix(0,48,cl((z-1)/1.2)),mix(0,100,cl((z-1)/1.2)),z,0); slide(c,A['sideB'],0,100,t,28.15,dx=1500,rot=.0,r0=.04,k=.79); c.put(text('FUEL','anton',210,WH,worn=.55),0,-610,1,0,cl((t-28.85)*9)); c.put(text('INJECTION','anton',210,Y,worn=.55),0,-405,mix(1.25,1,expo((t-29.1)/.3)),0,cl((t-29.1)*9))
        for i in range(3): p=((t-28.9)*1.3+i/3)%1; c.disc(48,100,30+p*150,Y,(1-p)*.9*cl((t-28.9)*5),5)
    elif t<34.35:
        m=eio((t-32.55)/.55); c.cam=(mix(0,60,m),mix(-12,455,m),mix(1.0,.96,m)+.02*(t-30),0)
        c.mark(bez((40,60),(40,330),(60,560)),8,Y,eio((t-32.5)/.5),1,0)
        k=mix(2.6,1,expo((t-30.12)/.5)); c.put(A['sens'],0,-160,1.2*k,-.05+.02*math.sin(t*1.3),1); c.mark(ell(10,-150,500,300,1.12,seed=3),13,Y,eio((t-30.75)/.55),1,.25,.35); pop(c,text('AIR PRESSURE SENSOR','anton',92,INK,hl=Y,worn=.45),0,-600,t,31.0,rot=-.02)
        d=eio((t-31.3)/1.2); hp=int(round(1013-473*d)); q=cl((t-31.1)*6)*(1-m); c.put(text(f'{hp:,} hPa','anton',140,WH,worn=.4),0,230,1,0,q); c.put(text('sea level' if d<.12 else 'climbing…' if d<.96 else 'at 5,000 m','courier',46,(200,200,198)),0,335,1,0,q)
        if t>32.6:
            slide(c,A['ecu'],60,600,t,32.6,dy=700,rot=.03); pop(c,text('ENGINE COMPUTER','anton',84,WH,worn=.4),60,330,t,32.85); f=1-.47*eio((t-33.05)/.7)
            c.put(text('FUEL','anton',62,WH),-330,1010,1,0,cl((t-32.9)*7)); c.rect(150,1010,700,58,(58,58,58),cl((t-32.9)*7)); c.rect(150-350+350*f,1010,700*f,58,Y,cl((t-32.9)*7))
    else:
        u=t-34.35; c.cam=(0,0,1+.03*u,0); i=int((t-34.35)*24*1.75)+0; i=min(103,i); k=mix(1.5,1,expo(u/.45)); c.put(A['mov'][i],0,-30,1.18*k,-.015); pop(c,text('CLEAN BURN','anton',150,INK,hl=Y,worn=.5),0,-600,t,34.75,rot=-.03); c.mark([(290,440),(350,520),(490,330)],30,(90,200,60),eio((t-35.0)/.28),1,.1)
fast(28.02,28.6,8); fast(29.75,30.45,8); fast(32.55,33.1,4); fast(34.25,34.65,8)
# ------------------------------------------------------------------ 7  pulls early
def s7(c,t):
    paperbg(c,t*6); u=t-35.95; 
    if t<38.35:
        c.cam=(0,0,1+.02*u,0); slide(c,A['side'],0,250,t,35.98,dx=-1400,k=1.06,r0=-.05); c.put(text('POWER AT 5,000 m','elite',62,INK),0,-560,1,0,cl((t-36.1)*7)); q=eio((t-36.5)/.7); c.rect(0,-430,860,120,INK,cl((t-36.1)*7)); c.rect(0,-430,844,104,(206,208,210),cl((t-36.1)*7)); v=1-.4*q; c.rect(-422+422*v,-430,844*v,104,Y,cl((t-36.1)*7))
        if t>37.1: c.mark([(100,-385),(250,-475),(410,-380)],0.1,RED,0); pop(c,text('LOST','anton',96,RED,worn=.4),254,-430,t,37.1,rot=-.05); c.mark([(60,-300),(250,-316),(430,-296)],10,RED,eio((t-37.35)/.3),1,.3)
    else:
        z=1+.02*(t-38.35); c.cam=(0,0,z,0); cx,cy,R=0,90,400; a0,a1=math.radians(150),math.radians(390); q=eo((t-38.35)/.5); f=lambda v:a0+(a1-a0)*v/7
        c.disc(cx,cy,(R+66)*q,INK); c.disc(cx,cy,(R+52)*q,(30,29,28)); 
        for i in range(71): 
            v=i/10; b=f(v); L_=44 if i%10==0 else 26 if i%5==0 else 16; on=t>38.4+i*.006
            if on: c.mark([(cx+(R-L_)*math.cos(b),cy+(R-L_)*math.sin(b)),(cx+R*math.cos(b),cy+R*math.sin(b))],8 if i%10==0 else 4,RED if v>=6 else WH,1)
            if i%10==0 and on: c.put(text(str(i//10),'anton',62,WH),cx+(R-92)*math.cos(b),cy+(R-92)*math.sin(b))
        v=4*back((t-39.0)/.95,1.2) if t>39 else 0; v+=.03*math.sin(t*23) if t>39.9 else 0; b=f(max(0,v)); c.mark([(cx+(R+24)*math.cos(x),cy+(R+24)*math.sin(x)) for x in np.linspace(a0,b,60)],22,Y,1); c.mark([(cx-50*math.cos(b),cy-50*math.sin(b)),(cx+(R-60)*math.cos(b),cy+(R-60)*math.sin(b))],13,RED,1); c.disc(cx,cy,34,WH)
        c.put(text('x1000 rpm','courier',36,(180,180,178)),cx,cy+120,1,0,q)
        if t>40.15: n=int(round(34*eo((t-40.15)/.7,3))); pop(c,text(f'{n} Nm','anton',300,INK,worn=.55),0,-560,t,40.15,frm=1.3)
        else: pop(c,text('PULLS EARLY','anton',190,INK,worn=.55),0,-540,t,38.5,frm=1.3)
        if t>41.82: pop(c,text('AT JUST 4,000 RPM','anton',104,INK,hl=Y,worn=.45),0,-370,t,41.82,rot=-.02); b=f(4); c.mark(ell(cx+(R-88)*math.cos(b),cy+(R-88)*math.sin(b),74,70,1.1),9,Y,eio((t-42.05)/.35),1,.2)
fast(35.82,36.35,8); fast(38.25,38.5,6)
# ------------------------------------------------------------------ 8  follow the parts
def wp(n): j=A['jw']; p=j['pts'][n]; return np.array([p[0]-j['size'][0]/2,p[1]-j['size'][1]/2])
def ip(n): j=A['ji']; p=j['pts'][n]; return np.array([p[0]-j['size'][0]/2,p[1]-j['size'][1]/2])
def pin(c,p,t,a,w):
    if t<a: return
    c.disc(p[0],p[1],15*w*back((t-a)/.3),Y); u=((t-a)*1.1)%1; c.disc(p[0],p[1],(16+60*u)*w,Y,(1-u)*.8,4)
def s8(c,t):
    E,I_,PU,CH=wp('hertford'),wp('bergamo'),wp('pune'),wp('chennai'); darkbg(c)
    if t<46.12:
        u=t-43.7; c.cam=(0,0,1+.03*u,0); slide(c,A['sideB'],0,30,t,43.7,dy=1300,r0=.06,k=.79); 
        if t>45.68: c.put(A['frameY'],0,30,.79,math.sin((t-43.7)*1.1)*.004,cl((t-45.68)*9)*(.85+.15*math.sin(t*40)))
        pop(c,text('FOLLOW THE PARTS','anton',140,WH,worn=.5),0,-590,t,44.3,al=1-lin(45.55,45.68,t)); pop(c,text('THE FRAME','anton',170,Y,worn=.5),0,-590,t,45.72); return
    k=[(46.12,E+(30,-10),2.6),(47.95,E+(60,30),2.75),(48.55,I_+(-5,-20),2.3),(50.45,I_+(30,10),2.45),(51.35,(PU+CH)/2+(0,-10),2.0),(52.2,(PU+CH)/2+(10,0),2.3)]
    for (a,p,z),(b,q,y) in zip(k,k[1:]):
        if t<b or b==52.2: v=eio((t-a)/(b-a)) if a in(47.95,50.45) else lin(a,b,t); pos=mix(np.array(p),np.array(q),v); z0=mix(z,y,v); z0*=1-.52*math.sin(v*math.pi) if a==50.45 else 1-.16*math.sin(v*math.pi) if a==47.95 else 1; break
    if t>50.45:
        g=eio((t-50.5)/.95); rt=np.array(bez(I_,(I_+PU)/2+(40,-330),PU,240)); e=rt[min(239,int(g*239))]; on=eio((t-50.45)/.3); q=eio((t-51.2)/.6); pos=mix(pos if t<50.75 else e+np.array([20,70])/z0,mix(e+np.array([20,70])/z0,PU+np.array([95,60]),q),on)
    c.cam=(pos[0],pos[1],z0,.0); w=1/z0; c.put(A['world'],0,0)
    if t<49.2:
        pin(c,E,t,46.2,w); c.put(text('ENGLAND','anton',120,WH,worn=.5,shadow=.6),E[0]-150*w,E[1]-560*w,w*mix(1.4,1,expo((t-46.5)/.3)),0,cl((t-46.45)*8)); slide(c,A['frameC'],E[0]+40*w,E[1]+230*w,t,46.25,dx=700*w,dy=100*w,rot=-.03,k=.92*w); c.mark([(E[0],E[1]+16*w),(E[0]+20*w,E[1]+70*w),(E[0]+30*w,E[1]+120*w)],6*w,Y,eio((t-46.5)/.3))
        c.put(text('designed with Harris Performance','courier',40,INK,bg=Y,pad=(16,12)),E[0]+30*w,E[1]-440*w,w,0,cl((t-46.9)*8))
    if t>48.1:
        g=eio((t-50.5)/.95); far_=1-lin(50.5,50.8,t); pin(c,I_,t,48.5,w); rt=bez(I_,(I_+PU)/2+(40,-330),PU); e=c.mark(rt,8*w,Y,g,1); 
        c.put(text('THE BRAKES','anton',120,WH,worn=.5,shadow=.6),I_[0],I_[1]-580*w,w*mix(1.4,1,expo((t-48.12)/.3)),0,cl((t-48.12)*8)*far_); pop(c,text('BREMBO, ITALY','anton',96,INK,hl=Y,worn=.45),I_[0],I_[1]-440*w,t,49.0,rot=-.02,k=w,al=far_)
        bp=(I_ if g<=0 or e is None else e)+np.array([20,250])*w; slide(c,A['brake'],bp[0],bp[1],t,48.35,dx=900*w,rot=.03,k=w*mix(.74,.5,g))
        if g>=.98: pin(c,PU,t,51.4,w); pop(c,text('MADE IN INDIA','anton',120,INK,hl=Y,worn=.45),PU[0]+110*w,PU[1]-300*w,t,51.3,rot=-.02,k=w)
fast(43.55,44.1,8); fast(46.0,46.35,8); fast(47.95,48.6,6); fast(50.45,51.4,5)
# ------------------------------------------------------------------ 9  Chennai
def s9(c,t):
    PU,CH=ip('pune'),ip('chennai'); u=t-52; z=mix(.62,1.5,eio((t-52.0)/1.9))*(1+.012*u); q=eio((t-52)/1.9); tgt=CH+np.array([-30.,150.]); mid=(PU+CH)/2+np.array([0,40]); pos=mix(mid,tgt,q); c.cam=(pos[0],pos[1],z,.0); w=1/z; darkbg(c); c.put(A['india'],0,0)
    src=[(PU,'brake',.20),(CH+np.array([-150,-1200.]),'frameC',.30),(CH+np.array([700,-1000.]),'eng',.20)]
    for i,(p,n,k) in enumerate(src): f=eio((t-52.3-i*.16)/1.25); rt=bez(p,(np.array(p)+CH)/2+np.array([0,-160]),CH); c.mark(rt,7*w,Y,max(f,.001),1); j=min(59,int(f*59)); e=rt[j]; c.put(A[n],e[0],e[1]-30*w,k*w*1.6*(1-.3*f),0,1-lin(.93,1,f))
    if t>53.6: pin(c,CH,t,53.6,w)
    c.cam=(0,0,1,0)
    if t>54.25: pop(c,text('CHENNAI','anton',250,WH,worn=.55,shadow=.5),0,-600,t,54.3,frm=1.4)
    for n,x,y,a,r in (('p_line',-290,-90,54.75,-.07),('p_weld',290,-60,55.0,.06),('p_dyno',-10,150,55.3,-.015)): slide(c,A[n],x,y,t,a,dx=(-900 if x<0 else 900 if x>0 else 0),dy=900 if x==-10 else 0,rot=r,k=.90)
    if t>55.25:
        n=int(round(3000*eo((t-55.3)/1.5,3)/10)*10); c.rect(0,600,1080,310,(18,18,18),.86*cl((t-55.25)*8)); c.put(text(f'{n:,}+','anton',230,Y,worn=.5),-190,585,1,0,cl((t-55.3)*8)); c.put(text('MOTORCYCLES','anton',74,WH),305,540,1,0,cl((t-55.6)*7)); c.put(text('EVERY DAY','anton',92,INK,hl=Y),300,650,mix(1.3,1,expo((t-57.3)/.25)),-.02,cl((t-57.3)*10))
fast(51.9,52.2,6); fast(54.75,55.0,3)
# ------------------------------------------------------------------ 10  sketch to pole
def s10(c,t):
    WX,WY,WR=SKW
    if t<60.02:
        z=mix(.70,.74,lin(58.3,59.4,t))*(1+ (60.02>t)*0)*math.exp(4.1*ein((t-59.25)/.77,2.4)); f=eio((t-59.15)/.6); c.fill((206,216,222)); paperbg(c); c.cam=(WX*f,WY*f,z,-.03*(1-f)); k=1.; c.put(A['sketch'],0,0,1.,mode=2)
        cv=eio((t-58.2)/.85)
        if cv<1: x=c.pt((-760+1520*cv,0))[0][0]; x=int(cl(x,0,W)); c.d[:,x:]=(c.d[:,x:]*.0+np.array([222,226,228])*1).astype(np.uint8); 
        c.cam=(0,0,1,0); c.put(text('a pencil sketch','elite',92,INK),0,-560,1,-.02,cl((t-58.5)*7)*(1-lin(59.3,59.5,t)))
    else:
        u=t-60.02; k=1+.05*u+.55*(1-expo(u/.6)); c.cam=(0,0,k,0); c.put(A['snow'],0,-40,.94,par=.5); c.put(text('THE BOTTOM','anton',210,WH,worn=.55,shadow=.55),0,-560,1,0,cl((t-60.2)*8),par=.8); c.put(text('OF THE WORLD','anton',178,Y,worn=.55,shadow=.55),0,-365,1,0,cl((t-60.5)*8),par=.8)
        for n,x,y,kk in (('riderB',-300,380,.62),('riderA',305,400,.64)): c.put(A[n+'s'],x+10,y+525*kk-118*kk,kk*1.03,ky=kk*.24); c.put(A[n],x,y,kk)
        c.put(A['poleS'],8,712,.78,ky=.11); c.put(A['poleC'],0,250,.74); blow(c,t,1.5); flash(c,t,60.02,WH,.14,.85)
SKW=(470,150,140)
fast(58.18,58.4,5); fast(59.35,60.45,8)
# ------------------------------------------------------------------ 11  what next
def s11(c,t):
    darkbg(c); u=t-61.35; c.cam=(0,0,1+.012*u,0); m=eio((t-63.95)/.4)
    if m<1:
        c.cam=(0,1100*m,1,0); c.put(text('WHICH MACHINE','anton',160,WH,worn=.5),0,-560,mix(1.3,1,expo((t-61.33)/.3)),0,cl((t-61.30)*9)); c.put(text('NEXT?','anton',300,Y,worn=.5),0,-330,mix(1.3,1,expo((t-62.4)/.3)),-.02,cl((t-62.35)*9))
        O=['A SUPERCAR','A FIGHTER JET','A BULLET TRAIN','A ROCKET','YOUR BIKE?']; i=int((t-61.75)/.34)
        if t>61.75: i=min(i,4); a=61.75+i*.34; c.put(text(O[i],'anton',130,INK,hl=Y,worn=.4),0,10,mix(1.18,1,expo((t-a)/.18)),.02 if i%2 else -.02)
        c.put(text('comment it below','elite',62,WH),0,215,1,0,cl((t-63.4)*8))
    if m>0:
        c.cam=(0,-1100*(1-m),1,0); c.put(A['sideB'],0,-330,.72,-.02); c.put(text('SKETCH TO ROAD','anton',160,WH,worn=.45),0,130,1); pr=math.exp(-((t-65.25)/.09)**2)*.08; c.rect(0,320,470*(1-pr),124*(1-pr),Y if t<65.25 else (90,200,60)); c.put(text('FOLLOW' if t<65.25 else 'FOLLOWING','anton',74,INK),0,320,1-pr); c.put(text('@sketchtoroad','courier',54,(225,225,223)),0,540,1,0,cl((t-64.4)*6))
        cx,cy=mix(420,120,eio((t-64.45)/.7)),mix(900,352,eio((t-64.45)/.7)); 
        if t>64.45: q=c.pt([(cx,cy),(cx,cy+78),(cx+19,cy+61),(cx+33,cy+92),(cx+48,cy+85),(cx+34,cy+55),(cx+58,cy+53)]); r=(q*8).astype(np.int32); cv2.fillPoly(c.d,[r],(250,250,250),cv2.LINE_AA,3); cv2.polylines(c.d,[r],True,(20,20,20),3,cv2.LINE_AA,3)
fast(61.2,61.5,8); fast(63.95,64.35,8); fast(64.45,65.1,3)
SC=[(0,s1),(5.75,s2a),(8.92,s2b),(12.25,s3),(17.0,s4),(21.6,s5a),(24.0,s5b),(28.15,s6),(35.95,s7),(43.7,s8),(52.0,s9),(58.3,s10),(61.35,s11)]
# transitions: direction the old picture leaves in; the new one follows it
TR={5.75:('x',-1),8.92:('y',1),12.25:('x',1),17.0:('y',-1),21.6:('z',1),24.0:('x',-1),28.15:('x',1),35.95:('x',-1),43.7:('y',-1),52.0:('n',0),58.3:('z',1),61.35:('y',1)}
CP={}
def compose(c,t):
    i=max(j for j,(a,_) in enumerate(SC) if t>=a or j==0); a,fn=SC[i]; c.base=(0,0,1.,0.); c.sh=(0,0); D=.17; ca=0
    if a in TR and t-a<.42:
        k,s=TR[a]; q=(1-expo((t-a)/.42)); ca=q*3
        c.base=(s*W*-.75*q,0,1+.12*q,0) if k=='x' else (0,-s*H*.6*q,1+.1*q,0) if k=='y' else (0,0,1+.5*q,0) if k=='z' else (0,0,1,0)
    if i+1<len(SC):
        b=SC[i+1][0]
        if b in TR and b-t<D: k,s=TR[b]; q=ein(1-(b-t)/D,2.6); ca=max(ca,q*3); c.base=(s*W*.75*q,0,1+.12*q,0) if k=='x' else (0,s*H*.6*q,1+.1*q,0) if k=='y' else (0,0,1+.7*q,0) if k=='z' else (0,0,1,0)
    c.cam=(0,0,1.,0.); wrap=c.base; fn(c,t); c.base=(0,0,1.,0.); return ca
def frame(c,f,acc=np.zeros(W*H*3,np.uint16)):
    t=f/FPS+1e-4; n=max([k for a,b,k in FAST if a<=t<b]+[1]); ca=0
    if n==1: ca=compose(c,t); d=c.d
    else:
        for i in range(n): ca=max(ca,compose(c,max(0,t+(i/n-.5)*.62/FPS))); L.acc(acc.ctypes.data,c.d.ctypes.data,W*H*3)
        L.fin(acc.ctypes.data,c.d.ctypes.data,W*H*3,n); d=c.d
    q=Ctx.__new__(Ctx); q.d=d; q.base=(0,0,1.,0.); q.cam=(0,0,1.,0.); q.sh=(0,0)
    for a,b,s in CAPS:
        if a<=t<b: q.put(text(s,'courier',54,WH,bg=(26,26,26),pad=(20,13)),0,430,1,0,.97); break
    if t>66.7: d[:]=(d*(1-lin(66.7,67,t))).astype(np.uint8)
    return finish(d,f,5,ca)
def seg(a):
    i,f0,f1=a; load2(); c=Ctx(); p=f'/tmp/pseg{i}.mp4'; ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-g','60',p],stdin=subprocess.PIPE)
    for f in range(f0,f1): ff.stdin.write(cv2.cvtColor(frame(c,f),cv2.COLOR_BGR2RGB).tobytes())
    ff.stdin.close(); ff.wait(); return p
def load2():
    load(); c=Ctx(); s1(c,5.4); im=c.d.copy()[330:1700,60:1020]; A['p_pole']=photo(im,430,560,bw=False,focus=(.5,.6))
if __name__=='__main__':
    if sys.argv[1]=='t':
        load2(); c=Ctx()
        for x in sys.argv[2:]: cv2.imwrite(f'/tmp/p_{float(x):06.2f}.jpg',frame(c,int(round(float(x)*FPS))),[1,90])
    else:
        N=int(DUR*FPS); 
        with Pool(2) as p: S=p.map(seg,[(0,0,int(N*.47)),(1,int(N*.47),N)],1)
        open('/tmp/pl.txt','w').write(''.join(f"file '{s}'\n" for s in S)); subprocess.run(f'ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/pl.txt -c copy {P}/video.mp4',shell=True,check=True)
