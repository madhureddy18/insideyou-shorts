import cv2,numpy as np,math,ctypes,os,json,functools
from PIL import Image,ImageDraw,ImageFont
P='/home/claude/pole'; FR='/home/claude/real440/fr'; W,H=1080,1920; cv2.setNumThreads(1)
L=ctypes.CDLL(P+'/blit.so'); vp=ctypes.c_void_p; ci=ctypes.c_int; cf=ctypes.c_float
L.blit.argtypes=[vp,ci,ci,vp,ci,ci,vp,cf,ci,ci,ci,ci,ci]; L.acc.argtypes=[vp,vp,ci]; L.fin.argtypes=[vp,vp,ci,ci]; L.look.argtypes=[vp,ci,ci,vp,vp,vp,ci,ci,ci,ci]
Y=(0,222,255); RED=(38,24,214); INK=(24,22,20); WH=(244,244,244); PAP=(222,226,228)      # BGR
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
lin=lambda a,b,t:cl((t-a)/(b-a))
def eo(u,p=4): return 1-(1-cl(u))**p
def expo(u): u=cl(u); return 1. if u>=1 else 1-2**(-10*u)
def eio(u): u=cl(u); return u*u*u*(u*(u*6-15)+10)
def ein(u,p=3): return cl(u)**p
def back(u,s=1.9): u=cl(u)-1; return u*u*((s+1)*u+s)+1
def mix(a,b,u): return a+(b-a)*u
def rngnoise(h,w,c,seed): return cv2.resize(np.random.default_rng(seed).normal(0,1,(max(2,h//c),max(2,w//c))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
class Spr:
    """premultiplied BGRA sprite with smaller copies for clean shrinking; anchor = centre"""
    def __init__(s,a,ax=.5,ay=.5):
        s.m=[np.ascontiguousarray(a)]; s.h,s.w=a.shape[:2]; s.ax,s.ay=ax*s.w,ay*s.h
        while min(s.m[-1].shape[:2])>40 and len(s.m)<5: q=s.m[-1]; s.m.append(cv2.resize(q,(q.shape[1]//2,q.shape[0]//2),interpolation=cv2.INTER_AREA))
def pre(bgr,a):
    a=a.astype(np.float32); return np.dstack([bgr.astype(np.float32)*(a[...,None]/255),a]).round().clip(0,255).astype(np.uint8)
class Ctx:
    def __init__(s): s.d=np.zeros((H,W,3),np.uint8); s.base=(0,0,1.,0.); s.cam=(0,0,1.,0.); s.sh=(0,0)
    def M(s,par=1.):
        x,y,z,r=s.cam; z=1+(z-1)*par if par!=1. else z; bx,by,bz,br=s.base; k=z*bz; a=r+br; c,n=math.cos(a)*k,math.sin(a)*k; x,y=x*par,y*par
        return np.array([[c,-n,W/2+bx+s.sh[0]*par-(c*x-n*y)],[n,c,H/2+by+s.sh[1]*par-(n*x+c*y)]])
    def put(s,sp,x,y,k=1.,rot=0.,al=1.,mode=0,par=1.,ky=None,hud=False):
        if al<=.003 or k<=0: return
        M=np.array([[1,0,W/2],[0,1,H/2.]]) if hud else s.M(par); ky=ky or k; c,n=math.cos(rot),math.sin(rot); B=np.array([[c*k,-n*ky,x],[n*k,c*ky,y],[0,0,1.]]); A=np.vstack([M,[0,0,1]])@B; sc=math.sqrt(abs(A[0,0]*A[1,1]-A[0,1]*A[1,0])); i=0
        while i+1<len(sp.m) and sc*2**i<.62: i+=1
        q=sp.m[i]; f=sp.w/q.shape[1]; g=sp.h/q.shape[0]; A=A@np.array([[f,0,-sp.ax],[0,g,-sp.ay],[0,0,1]]); I=np.linalg.inv(A)[:2].astype(np.float32); co=A@np.array([[0,q.shape[1],0,q.shape[1]],[0,0,q.shape[0],q.shape[0]],[1,1,1,1.]])
        I=np.ascontiguousarray(I); L.blit(s.d.ctypes.data,W,H,q.ctypes.data,q.shape[1],q.shape[0],I.ctypes.data,al,mode,int(co[0].min())-1,int(co[1].min())-1,int(co[0].max())+2,int(co[1].max())+2)
    def fill(s,col): s.d[:]=np.array(col,np.uint8)
    def pt(s,p,par=1.): M=s.M(par); p=np.asarray(p,np.float64).reshape(-1,2); return p@M[:,:2].T+M[:,2]
    def scale(s): return s.cam[2]*s.base[2]
    def mark(s,pts,w,col,frac=1.,al=1.,rough=.0,taper=0.,mode='n'):
        """a drawn stroke (marker, route line): shown up to frac of its length"""
        if frac<=0 or al<=0: return
        p=np.asarray(pts,np.float64); 
        if len(p)<2: return
        sg=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; e=sg[-1]*min(1,frac); n=int(np.searchsorted(sg,e)); n=max(1,min(n,len(p)-1)); u=(e-sg[n-1])/max(1e-6,sg[n]-sg[n-1]); p=np.vstack([p[:n],p[n-1]+(p[n]-p[n-1])*min(1,u)]); q=s.pt(p); w=w*s.scale()
        x0,y0=np.floor(q.min(0)-w-6).astype(int); x1,y1=np.ceil(q.max(0)+w+6).astype(int); x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
        if x1<=x0 or y1<=y0: return
        m=np.zeros((y1-y0,x1-x0),np.uint8); r=((q-[x0,y0])*16).round().astype(np.int32)
        if taper: 
            for i in range(len(r)-1): cv2.line(m,tuple(int(v) for v in r[i]),tuple(int(v) for v in r[i+1]),255,max(1,int(round(w*(1-taper*abs(math.sin(i*.09+1)))))),cv2.LINE_AA,4)
        else: cv2.polylines(m,[r],False,255,max(1,int(round(w))),cv2.LINE_AA,4)
        a=m.astype(np.float32)/255*al
        if rough: a*=1-rough*RGH[y0:y1,x0:x1]
        d=s.d[y0:y1,x0:x1]; a=a[...,None]; d[:]=(d*(1-a)+np.array(col,np.float32)*a).astype(np.uint8)
        return p[-1]
    def disc(s,x,y,r,col,al=1.,ring=0):
        q=s.pt((x,y))[0]; r=r*s.scale(); x0,y0,x1,y1=int(q[0]-r-ring-3),int(q[1]-r-ring-3),int(q[0]+r+ring+4),int(q[1]+r+ring+4)
        if x0<0 or y0<0 or x1>W or y1>H: return
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.circle(m,(int((q[0]-x0)*16),int((q[1]-y0)*16)),int(r*16),255,ring if ring else -1,cv2.LINE_AA,4); a=(m/255.*al)[...,None]; d=s.d[y0:y1,x0:x1]; d[:]=(d*(1-a)+np.array(col)*a).astype(np.uint8)
    def rect(s,x,y,w,h,col,al=1.):
        q=s.pt([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]); x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+1,[W,H])
        if x1<=x0 or y1<=y0: return
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[((q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); a=(m/255.*al)[...,None]; d=s.d[y0:y1,x0:x1]; d[:]=(d*(1-a)+np.array(col)*a).astype(np.uint8)
RGH=np.clip(rngnoise(H,W,3,5)*.5+rngnoise(H,W,14,6)*.35,0,1)
# ---------------------------------------------------------------- print look
def halftone(g,cell=6.,ang=.78,mixk=.5):
    h,w=g.shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); c,s=math.cos(ang),math.sin(ang); u=(xx*c+yy*s)*2*math.pi/cell; v=(-xx*s+yy*c)*2*math.pi/cell; d=(np.cos(u)+np.cos(v))*.25+.5; t=np.clip((g/255.-d)*3.2+.5,0,1)*255; return g*(1-mixk)+t*mixk
def tone(g,lo=2,hi=98,gam=1.,a=None):
    q=g[a>128] if a is not None else g; l,h=np.percentile(q,(lo,hi)); return np.clip((g-l)/(h-l),0,1)**gam*255
def sticker(name,hh,bw=True,edge=9,dots=.38,shadow=True,tint=None,gam=.85,crop=None,src=None,edgecol=(246,246,246),maxsrc=None):
    """a cut-out photo: black-and-white print dots, rough white paper edge, soft shadow"""
    a=src if src is not None else cv2.imread(f'{P}/cut/{name}.png',cv2.IMREAD_UNCHANGED); al=a[...,3]
    if crop: al=crop(al.copy())
    ys,xs=np.where(al>20); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; al=al[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=hh/a.shape[0]; a=cv2.resize(a[...,:3],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); al=cv2.resize(al,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
    if bw: g=tone(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32),1,99,gam,al); b=cv2.GaussianBlur(g,(0,0),1.4); g=np.clip(g+(g-b)*.9,0,255); g=halftone(g,5.6,.78,dots); a=np.repeat(g[...,None],3,2)
    else: a=np.clip((a.astype(np.float32)-118)*1.12+124,0,255); g=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32); a=np.clip(a+(halftone(g,5.6,.78,1.)-g)[...,None]*dots*.35,0,255)
    if tint is not None: a=a*(np.array(tint,np.float32)/255)
    p=edge+26; a=cv2.copyMakeBorder(a.astype(np.float32),p,p,p,p,cv2.BORDER_REPLICATE); al=cv2.copyMakeBorder(al,p,p,p,p,cv2.BORDER_CONSTANT).astype(np.float32)/255; h,w=al.shape
    if edge: n=rngnoise(h,w,9,3)*1.3; ds=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5); e=np.clip(edge+n-ds+.5,0,1); E=np.maximum(e,al)
    else: E=al
    col=a*al[...,None]+np.array(edgecol,np.float32)*(1-al[...,None]); col*= (1-.06*np.clip(rngnoise(h,w,4,8),0,1))[...,None]
    A=E
    if shadow: sh=cv2.GaussianBlur(np.roll(E,(10,7),(0,1)),(0,0),9)*.50; A=E+sh*(1-E); col=col*(E/np.maximum(A,1e-4))[...,None]
    return Spr(pre(col,A*255))
def photo(img,w,h,bw=True,border=14,dots=.32,rot=0,tape=True,gam=.9,focus=(.5,.5)):
    a=img if isinstance(img,np.ndarray) else cv2.imread(img); k=max(w/a.shape[1],h/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); x=int((a.shape[1]-w)*focus[0]); y=int((a.shape[0]-h)*focus[1]); a=a[y:y+h,x:x+w]
    g=tone(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32),1,99,gam); hg=halftone(g,5.6,.78,dots); a=np.repeat(hg[...,None],3,2) if bw else np.clip(a+(hg-g)[...,None]*.5,0,255)
    b=border; a=cv2.copyMakeBorder(a.astype(np.float32),b,b,b,b,cv2.BORDER_CONSTANT,value=(238,240,241)); p=34; hh,ww=a.shape[:2]; a=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_REPLICATE); E=np.zeros(a.shape[:2],np.float32); E[p:p+hh,p:p+ww]=1; n=rngnoise(*E.shape,7,4)*.8; ds=cv2.distanceTransform((E>.5).astype(np.uint8),cv2.DIST_L2,5); E=np.clip(ds-1.2+n,0,1)
    if tape:
        t=np.zeros_like(E); cv2.fillPoly(t,[np.array([[p+ww//2-70,p-20],[p+ww//2+66,p-26],[p+ww//2+72,p+20],[p+ww//2-66,p+24]],np.int32)],1.,cv2.LINE_AA); a=a*(1-.62*t[...,None])+np.array([150,214,232])*.62*t[...,None]; E=np.maximum(E,t*.86)
    s=cv2.GaussianBlur(np.roll(E,(12,8),(0,1)),(0,0),10)*.55; A=E+s*(1-E); return Spr(pre(a*(E/np.maximum(A,1e-4))[...,None],A*255))
_ft={}
def font(n,s):
    if (n,s) not in _ft: _ft[(n,s)]=ImageFont.truetype(f'{P}/fonts/{n}.ttf',s)
    return _ft[(n,s)]
@functools.lru_cache(None)
def text(s,fn='anton',size=120,col=WH,track=0,worn=.0,shadow=0.,bg=None,pad=(18,10),slant=0.,glow=0.,hl=None):
    f=font(fn,size); ws=[f.getlength(ch) for ch in s]; tw=int(sum(ws)+track*(len(s)-1)) if track else int(f.getlength(s)); asc,desc=f.getmetrics(); bb=f.getbbox(s); top,bot=bb[1],bb[3]; m=30; h=bot-top+2*m; w=tw+2*m+(12 if fn=='play' else 0); im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    if track:
        x=m
        for ch,c in zip(s,ws): d.text((x,m-top),ch,font=f,fill=255); x+=c+track
    else: d.text((m,m-top),s,font=f,fill=255)
    a=np.asarray(im).astype(np.float32)/255
    if worn: n=rngnoise(h,w,2,len(s)+size)*.6+rngnoise(h,w,11,len(s)+3)*.7; a*=np.clip(1-worn*np.clip((n-.75)*2.2,0,1),0,1)
    c=np.empty((h,w,3),np.float32); c[:]=col; A=a
    if bg is not None or hl is not None:
        px,py=pad; q=np.zeros((h,w),np.float32); x0,x1,y0,y1=max(1,m-px),min(w-1,w-m+px),max(1,m-py),min(h-1,h-m+py)
        if hl is not None:
            xs=np.arange(x0,x1); rg=np.random.default_rng(size+len(s)); e1=y0+np.interp(xs,np.linspace(x0,x1,9),rg.uniform(-5,7,9)); e2=y1+np.interp(xs,np.linspace(x0,x1,9),rg.uniform(-7,5,9)); yy=np.arange(h)[:,None]; q[:,x0:x1]=np.clip(yy-e1+.5,0,1)*np.clip(e2-yy+.5,0,1); q*=.93+.07*np.clip(rngnoise(h,w,3,9),-1,1); bg=hl
        else: q[y0:y1,x0:x1]=1
        A=np.maximum(a,q); c=c*a[...,None]+np.array(bg,np.float32)*(1-a[...,None])
    if shadow or glow:
        k=cv2.GaussianBlur(np.roll(A,3,0),(0,0),9 if shadow else 14)*(shadow or glow); B=np.clip(A+k*(1-A),0,1); c=c*(A/np.maximum(B,1e-4))[...,None]+(np.array(col,np.float32)*(1-A/np.maximum(B,1e-4))[...,None] if glow else 0); A=B
    if slant: M=np.float32([[1,-slant,slant*h/2],[0,1,0]]); c=cv2.warpAffine(c,M,(w,h),borderMode=cv2.BORDER_REPLICATE); A=cv2.warpAffine(A,M,(w,h))
    return Spr(pre(c,A*255))
def paper(seed=1,dark=False,h=2300,w=1400):
    n=sum(rngnoise(h,w,c,seed+c)*a for c,a in ((1,1.6),(3,1.7),(40,1.6),(220,3.4))); fib=cv2.GaussianBlur(np.random.default_rng(seed+9).normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=9,sigmaY=.7)*9; cr=np.zeros((h,w),np.float32); rg=np.random.default_rng(seed)
    for i in range(16): x,y=rg.uniform(0,w),rg.uniform(0,h); an=rg.uniform(0,3.14); l=rg.uniform(200,900); cv2.line(cr,(int(x),int(y)),(int(x+math.cos(an)*l),int(y+math.sin(an)*l)),float(rg.uniform(-9,9)),2,cv2.LINE_AA)
    cr=cv2.GaussianBlur(cr,(0,0),2.2); b=(19. if dark else 222.); g=b+(n*.55+fib*.25+cr*.35 if dark else n+fib*.55+cr); c=np.repeat(g[...,None],3,2)+np.array([1.,.5,-.5] if dark else [-3.,0,1.]); 
    if dark: sp=rg.uniform(0,1,(h,w))>.99988; c[cv2.dilate(sp.astype(np.uint8),np.ones((2,2)))>0]=120
    return Spr(np.dstack([np.clip(c,0,255).astype(np.uint8),np.full((h,w),255,np.uint8)]))
# grain, dot screen, vignette
_g=np.random.default_rng(1).normal(0,1,(1024,1024)); _g=cv2.GaussianBlur(_g,(0,0),.7); GR=np.ascontiguousarray(np.clip(_g/_g.std()*22,-127,127).astype(np.int8)); _y,_x=np.mgrid[0:H,0:W].astype(np.float32); _c,_s=.7071,.7071; DOT=np.ascontiguousarray(((np.cos((_x*_c+_y*_s)*2*math.pi/6)+np.cos((-_x*_s+_y*_c)*2*math.pi/6))*63).astype(np.int8)); VG=np.ascontiguousarray((255*(1-.34*np.clip((np.hypot((_x-W/2)/W*1.1,(_y-H/2)/H)-.26)/.55,0,1)**1.6)).astype(np.uint8))
def finish(d,f,grain=5,ca=0.):
    if ca>.15:
        for ch,s in ((0,1+ca*.004),(2,1-ca*.004)): d[...,ch]=cv2.warpAffine(d[...,ch],np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    r=np.random.default_rng(f//2); fl=250+int(r.integers(0,6)); d=np.ascontiguousarray(d); L.look(d.ctypes.data,W,H,DOT.ctypes.data,GR.ctypes.data,VG.ctypes.data,int(r.integers(1024)),int(r.integers(1024)),fl,grain); return d
