import re,sys
src=open('/home/claude/real440/snd/mix.py').read(); i=src.index("add(AMB,fade(wind(0,12.4"); head=src[:i].replace('DUR=89.8','DUR=67.0')
exec(head)
for n in('whoosh','boom','ping','ir','verb','clank'):
    m=re.search(r'^def '+n+r'\(.*?(?=^\S)',src[i:],re.S|re.M); exec(m[0])
MUS=np.zeros((N,2)); TK=np.zeros((N,2))
VO=dict(v01=.25,v02=5.85,v03=12.35,v04=17.1,v05=21.7,v06=28.25,v07=36.1,v08=43.85,v09=52.05,v10=58.35,v11=61.5)
# ---- small sounds
def hit(g=1.,f=44): x=boom(f,1.5,1.); n=len(x); q=np.arange(n)/SR; return np.tanh(x*1.3+hp(noise(n),1800)*np.exp(-q*38)*.5+bp(noise(n),300,1400)*np.exp(-q*22)*.8)*g
def key(s): r=np.random.default_rng(s); n=int(.05*SR); q=np.arange(n)/SR; return (bp(r.standard_normal(n),1400,6200)*np.exp(-q*190)+np.sin(2*np.pi*(210+r.random()*60)*q)*np.exp(-q*120)*.5)*.5
def pen(d,s=0):
    n=int(d*SR); r=np.random.default_rng(s); u=np.arange(n)/n; e=np.sin(np.pi*u)**.6*(.55+.45*np.sin(u*2*np.pi*2.3+1)**2); return bp(r.standard_normal(n),1700,5200,1)*e*.35+bp(r.standard_normal(n),500,1300,1)*e*.18
def flap(s=0): n=int(.24*SR); q=np.arange(n)/SR; r=np.random.default_rng(s); return bp(r.standard_normal(n),350,3800,1)*(np.exp(-q*26)+.6*np.exp(-((q-.055)/.012)**2))*.7+np.sin(2*np.pi*92*q)*np.exp(-q*40)*.6
def popn(f=520): n=int(.12*SR); q=np.arange(n)/SR; return np.sin(2*np.pi*(f*q+f*.5*(1-np.exp(-q*60))/60))*np.exp(-q*42)*.6+hp(noise(n),3000)*np.exp(-q*160)*.25
def riser(d): n=int(d*SR); u=np.arange(n)/n; f=180*2**(u*2.4); return np.stack([(bp(noise(n),400,6000,1)*u**2.6*.55+np.sin(2*np.pi*np.cumsum(f)/SR+c)*u**3*.16) for c in(0,1.2)],1)
def rev(d=1.): return boom(60,d,.8)[::-1]
def wh(t,d=.62,g=.8,pan=0,hi=4600): x=whoosh(d,320,hi,.58); add(FX,x,t-d*.58,g,pan)
# ---- ambience
snowa=fade(wind(0,5.95,.20,.5,1),.02,.25); add(AMB,snowa,0); add(AMB,fade(wind(59.9,61.6,.34,.5,8),.05,.3),59.9); add(AMB,fade(lp(np.stack([noise(int(3.4*SR)) for _ in(0,1)],1),260)*.16,.3,.3),8.9)
add(ENG,fade(thumper(0,2.8,lambda t:1500+900*max(0,min(1,(t-1.1)*3)),lambda t:.25,3),.02,.3),0,.24)
# ---- transitions
for t,g in((2.72,.8),(4.68,1.),(5.75,.9),(8.92,.9),(12.25,.9),(13.12,.55),(17.0,.9),(21.6,.8),(24.0,.9),(28.15,.9),(30.12,.8),(32.75,.6),(34.35,.8),(35.95,.9),(38.35,.6),(43.7,.9),(46.12,.9),(48.2,.8),(50.9,.9),(52.1,.6),(58.3,.8),(60.02,1.),(61.35,.8),(64.1,.8)): wh(t+.02,.62,g*.75,(-.3 if int(t*10)%2 else .3))
for t,g,f in((.02,.8,42),(4.68,1.1,38),(4.93,.7,52),(11.48,1.,40),(13.95,.7,50),(17.02,.6,44),(19.93,.8,46),(20.36,.8,55),(20.86,.75,46),(21.14,.95,55),(27.02,1.1,36),(30.14,.7,42),(40.15,.9,42),(54.3,.9,42),(57.3,.6,55),(60.02,1.,38),(61.5,.6,48),(62.4,.8,44)): add(FX,hit(g*.62,f),t)
for t,d in((3.5,1.2),(10.2,1.28),(18.8,1.13),(26.1,.92),(39.3,.85),(59.0,1.02)): add(FX,riser(d),t,.55)
# ---- hand-made details
def typ(s,t,cps,g=.34):
    for i,ch in enumerate(s):
        if ch!=' ': add(TK,key(i*7+len(s)),t+i/cps,g*(.8+.4*rng.random()),.12*np.sin(i))
typ('on a GOOD day',7.72,30); typ('now the crazy part:',12.4,24); typ('studded tyres',14.35,46,.26); typ('smaller sprocket',14.6,46,.26); typ('no oil cooler',14.85,46,.26); typ('SAME FUEL LESS AIR',26.05,30,.3); typ('a pencil sketch',58.5,24)
for i,(t,d) in enumerate(((6.75,.5),(8.12,.25),(14.45,.25),(14.7,.25),(14.95,.25),(17.75,.6),(30.75,.55),(35.0,.28),(37.35,.3),(42.05,.35),(58.4,.85))): add(TK,pen(d,i),t,.85,.2*(-1)**i)
for i,t in enumerate((11.52,54.78,55.03,55.33,24.1,46.3)): add(TK,flap(i),t+.12,.55,(-.4,-.4,.4,0,.2,.2)[i])
for i,t in enumerate((6.0,11.62,15.22,15.62,24.5,29.1,31.0,32.85,34.75,37.1,38.5,41.82,44.3,45.72,46.5,49.0,51.3,61.75,62.09,62.43,62.77,63.11)): add(TK,popn(430+60*(i%4)),t,.42,.1*(-1)**i)
for i in range(20): add(TK,key(i+50),5.9+.95*(1-(1-i/20)**.45),.2)                 # degrees falling
for i in range(15): u=(i+.5)/15; add(TK,ping(1700,.10,.10),9.95+1.5*(.5-np.sin(np.arcsin(1-2*u)/3)),.8)   # days
for i in range(22): add(TK,key(i+90),55.3+1.5*(1-(1-i/22)**.4),.16)
for i in range(12): add(TK,ping(900+i*18,.09,.07),21.8+i*.17,.8)
for t in(46.25,48.55,51.4,53.62): add(FX,ping(1320,1.1,.13),t,1.)
add(FX,np.tanh(sum(np.sin(2*np.pi*f*np.arange(int(.7*SR))/SR) for f in(196,277,392))*.4)*np.exp(-np.arange(int(.7*SR))/SR*5)*.25,45.68)
x=np.concatenate([thumper(27.05,27.95,lambda t:900-520*(t-27.05),lambda t:.7,6)]); add(ENG,fade(x,.01,.12),27.05,.8)
add(ENG,fade(thumper(34.3,36.05,lambda t:1700+900*(t-34.3),lambda t:.5,8),.08,.2),34.3,.62); add(ENG,fade(thumper(38.95,41.2,lambda t:900+3100*min(1,max(0,(t-39)/.9)),lambda t:.8,9),.05,.5),38.95,.45)
dr=np.zeros(int(1.4*SR)); 
for i in range(14): q=np.arange(int(.05*SR))/SR; j=int(i*.095*SR); dr[j:j+len(q)]+=np.sin(2*np.pi*(700*q+5200*q*q))*np.exp(-q*70)*.3
add(TK,dr,25.6,.45)
n=int(1.*SR); q=np.arange(n)/SR; add(FX,np.sin(2*np.pi*(900*q-330*q*q))*np.exp(-q*1.8)*.05,31.4)
add(TK,key(3)*1.4,65.25,1.); add(FX,ping(1568,1.2,.18),65.3); add(FX,ping(2093,1.2,.14),65.4)
# ---- score: 112 bpm, D minor, pulse + clock + pads; drops out for the question and the stall
B=60/112; hz=lambda m:440*2**((m-69)/12)
def saw(f,d,cut,det=.004):
    n=int(d*SR); q=np.arange(n)/SR; o=[]
    for c in(-1,1): x=sum((2*((f*(1+det*k*c)*q+.13*k)%1)-1) for k in(-1,0,1))/3; o.append(lp(x,cut))
    return np.stack(o,1)
on=lambda t:0. if 19.85<t<21.5 or 27.0<t<28.1 or 60.<t<61.3 else .55 if t<5.75 else 1.
CH=[(38,(62,65,69)),(34,(58,62,65)),(41,(60,65,69)),(36,(60,64,67))]
bar=4*B; nb=int(DUR/bar)+1
for b in range(nb):
    t0=b*bar; r,ch=CH[(b//2)%4]
    p=sum(saw(hz(m),bar*1.12,900+500*np.sin(b)) for m in ch)/3; p=fade(p,.35,.45); 
    if on(t0+bar/2)>0 or b==0: add(MUS,p,t0,.085*(.7+.5*min(1,t0/30)))
    for k in range(8):
        t=t0+k*B/2; g=on(t); 
        if t>DUR-1.2 or g==0: continue
        n=int(.24*SR); q=np.arange(n)/SR; f=hz(r+(12 if k in(3,6) else 0)); x=np.tanh(lp(2*((f*q)%1)-1,240+500*np.exp(-0)*(1 if k%2 else .5))*1.6)*np.exp(-q*9)*np.minimum(1,q*300); add(MUS,x,t,.23*g*(1.15 if k==0 else .8))
        if t>5.6: h=hp(noise(int(.05*SR)),7000)*np.exp(-np.arange(int(.05*SR))/SR*(110 if k%2 else 170)); add(MUS,h,t,.055*g,.3*(-1)**k)
        if k%4==0 and t>5.6: n2=int(.35*SR); q2=np.arange(n2)/SR; add(MUS,np.sin(2*np.pi*(46*q2+7*(1-np.exp(-q2*34))))*np.exp(-q2*11),t,.40*g)
        if k%4==2 and t>21.5: n2=int(.2*SR); q2=np.arange(n2)/SR; add(MUS,bp(noise(n2),900,5000)*np.exp(-q2*24)*.8+np.sin(2*np.pi*190*q2)*np.exp(-q2*30)*.4,t,.13*g)
    if t0>21.5:
        for k in range(16):
            t=t0+k*B/4; g=on(t)
            if g and t<DUR-1.5: m=(ch[k%3]+12)+(12 if k%8==6 else 0); n=int(.16*SR); q=np.arange(n)/SR; add(MUS,np.sin(2*np.pi*hz(m)*q+1.2*np.sin(2*np.pi*hz(m)*2*q)*np.exp(-q*30))*np.exp(-q*22),t,.045*g,.5*np.sin(k*1.3))
add(MUS,fade(np.stack([np.sin(2*np.pi*73.4*np.arange(int(1.7*SR))/SR)]*2,1)*.10,.05,.1),19.9)
MUS=verb(MUS,1.1,.22)[:N]; FX=verb(FX,1.6,.20,5)[:N]; TK=verb(TK,.5,.12,7)[:N]
# ---- voice and balance
V=np.zeros(N)
for k,t in VO.items():
    x,_=sf.read(f'/home/claude/pole/vo/{k}.wav'); x=x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.13; i=int(t*SR); V[i:i+len(x)]+=x[:N-i]
V=hp(V,80); V=V+.35*bp(V,2400,5200); a=np.abs(V); en=np.maximum(lp(a,18),1e-5); g=np.minimum(1,(.12/en)**.4); V=np.tanh(V*g*1.35)*.95
act=np.clip(lp((np.convolve(a,np.ones(4800)/4800,'same')>.008).astype(float),5),0,1); d=1-.56*act; d2=1-.46*act
bed=MUS*d[:,None]*1.05+AMB*d[:,None]+ENG*d[:,None]*.9+FX*d2[:,None]*.68+TK*d2[:,None]*.7; M=bed+V[:,None]*np.array([1,1])
e=np.ones(N); e[int(66.4*SR):]=np.linspace(1,0,N-int(66.4*SR))**1.5; M*=e[:,None]; M/=max(1,np.abs(M).max()/.97); sf.write('/home/claude/pole/mix.wav',M,SR)
bb=bp(bed.mean(1),300,4000); vv=bp(V,300,4000)
for k,t in VO.items(): s=slice(int(t*SR),int(t*SR)+sf.info(f'/home/claude/pole/vo/{k}.wav').frames); print(k,round(10*np.log10(np.mean(vv[s]**2)/np.mean(bb[s]**2)),1),end='  ')
for n,x in(('mus',MUS),('amb',AMB),('fx',FX),('eng',ENG),('tk',TK),('v',V)): print(n,round(10*np.log10(np.mean(x**2)+1e-9),1),end=' ')
