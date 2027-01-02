import json,re
W=json.load(open('/home/claude/h2r/words.json')); nrm=lambda s: re.sub(r'[^a-z0-9%]','',s.lower()); FPS=24
CH={}
for k,w in W.items():
    j=[i for i,x in enumerate(w) if nrm(x[0]).startswith('script')][0]; CH[int(k)]=[(nrm(a),b,c,a) for a,b,c in w[j+1:]]
# where each chapter's narration sits on the master clock; pieces = (chapter, from, to, master start)
PIE=[]; clock=.3; OFF={}
def add(ch,a,b,gap):
    global clock; PIE.append((ch,round(a,3),round(b,3),round(clock,3))); s=clock-a; clock+=b-a+gap; return s
def t(ch,word,k=1):
    n=0
    for a,b,c,_ in CH[ch]:
        if a==nrm(word):
            n+=1
            if n==k:
                for A,B,s in OFF[ch]:
                    if A-.3<=b<=B+.3: return b+s
    raise SystemExit(f'no word {ch} {word} {k}')
def raw(ch,i): return CH[ch][i]
for ch in range(1,12):
    w=CH[ch]; a=w[0][1]-.10; b=w[-1][2]+.25
    if ch==1:
        i=[i for i,x in enumerate(w) if x[0]=='it' and w[i+1][0]=='has'][0]; m=(w[i-1][2]+w[i][1])/2; s1=add(1,a,m,0); BO=clock; clock+=1.3; s2=add(1,m,b,.55); OFF[1]=[(a,m,s1),(m,b,s2)]
    elif ch==8: s=add(8,a,b,0); OFF[8]=[(a,b,s)]; RIDE=clock+.2; clock+=9.6
    else: s=add(ch,a,b,.55 if ch<11 else 0); OFF[ch]=[(a,b,s)]
END=clock+.4; TOTAL=END+5.0
S=[]
def sh(id,start,fn,st,step=1,**p): S.append([id,start,fn,st,step,p])
B,G,X='bridge','garage','studio'
sh('a1',0,'side',B); sh('a2',t(1,'any')-.1,'tyre',B); sh('a3',t(1,'even')-.1,'over',B); sh('a3b',t(1,'says')-.1,'chase',B,y=560)
sh('a4',BO+1.3,'paper','paper',stamps=[['s1.png',5.396,('a',1,'headlight',1),.14,.375,-4,.66],['s2.png',5.33,('a',1,'warranty',1),.16,.14,3,.64],['s3.png',5.735,('a',1,'allowed',1),.13,-.095,-5,.68]],cams=[[0,[.3,-1.5,1.35],[.10,.20,0],46],[('a',1,'and',1),[-.25,-1.1,1.55],[.05,.02,0],40]])
sh('a5',t(1,'this',3)-.1,'hero',B,2); sh('a6',t(1,'engineers')-.1,'imp',X,dark=1,spin=[.25,.5],cam=[.5,-1.7,.7,.2,-1.35,.55],lens=58)
sh('b1',t(2,'inside')-.3,'gopen',G); sh('b2',t(2,'8200')-.5,'bench',G,2,tex='folder.png'); sh('b3',t(2,'started')-.1,'tools',G,2); sh('b4',t(2,'designed')-.3,'bench',G,2,tex='sketch.png')
sh('b5',t(2,'this')-.2,'silh',G,2); sh('b6',t(2,'acceleration')-.1,'launch',B); sh('b7',t(2,'piece')-.15,'frame',G); sh('b8',t(2,'thin')-.1,'weld',G); sh('b9',t(2,'let')-.2,'frameheat',G)
sh('c1',CH and t(3,CH[3][0][0])-.1,'engine',G); sh('c2',t(3,'its')-.1,'engclose',G,2); sh('c3',t(3,'needed')-.1,'cylin',X,mode='breathe',hz=.62); sh('c4',t(3,'force')-.5,'cylin',X,mode='boost')
sh('c5',t(3,'turbo')-.2,'turbo',X); sh('c6',t(3,'moment')-.4,'turbo',X,wake=1); sh('c7',t(3,'motorcycle')-.3,'lean',B); sh('c8',t(3,'chose')-.5,'drive',X); sh('c9',t(3,'wrist')-.5,'launch',B); sh('c10',t(3,'hit')-.8,'imp',X,dark=1,hot=1,spin=[3,4],cam=[.3,-1.5,.6,.1,-1.1,.45])
sh('d1',t(4,'when')-.2,'squeeze',X); sh('d2',t(4,'pump')-.1,'pump',X); sh('d3',t(4,'hot')-.2 if 0 else t(4,'hot',2)-.2,'cylin',X,mode='knock',hz=.8); sh('d4',t(4,'break')-.3,'engclose',G,glow=1)
sh('d5',t(4,'cars')-.15,'ic',X); sh('d6',t(4,'on')-.3,'noroom',G); sh('d7',t(4,'asked')-.5,'paper','paper',tex='request.png',stamps=[['no.png',1.42,('a',4,'they',1),.34,.055,-6,.24],['no.png',1.42,('a',4,'said',1),.34,-.195,5,.24],['no.png',1.42,('a',4,'no',2),.34,-.445,-4,.26]],cams=[[0,[.2,-1.1,1.5],[.02,.30,0],42],[('b',4,'they',1,-.35),[.5,-1.55,1.15],[.16,-.16,0],46]])
J=dict(); sh('e1',t(5,'but')-.3,'jet','jet'); sh('e2',t(5,'makes')-.3,'jet','jet',cam=[3.4,-4.4,1.9,2.9,-3.7,1.85],tg=[1.6,-1.3,1.75],lens=34,hz=1.1); sh('e3',t(5,'idea')-.4,'jet','jet',cam=[-3.0,-5.6,2.6,-.6,-5.9,2.1],tg=[-.4,.0,1.7],lens=36)
sh('e4',t(5,'piece')-.35,'imp',X,spin=[0,.12],cam=[0,-3.4,.55,0,-1.55,.42]); sh('e5',t(5,'about')-1.6,'imp',X,ball=1,spin=[.05,.05],cam=[.2,-2.7,.75,.5,-2.5,.65],lens=46)
sh('e6',t(5,'full')-.35,'imp',X,spin=[.3,11],cam=[-.9,-1.9,.8,.1,-1.5,.5]); sh('e7',t(5,'tips')-.3,'imp',X,spin=[.3,.3],cam=[.62,-.95,.62,.50,-.80,.56],lens=60,tg=[.22,0,.12],fs=3.2,tilt=40); sh('e8',t(5,'pushes')-.3,'flow',X); sh('e9',t(5,'intercooler')-.5,'drop',X)
sh('f1',t(6,CH[6][0][0])-.3,'xray','studio2',2); sh('f2',t(6,'so')-.15,'imp',X,dark=1,spin=[2.2,3.5],cam=[0,-1.9,.75,0,-1.2,.55]); sh('f3',t(6,'breaks')-.15,'burst',X,at=.45,slow=.16); sh('f4',t(6,'jet')-.2,'jet','jet',cam=[4.4,-1.0,1.3,3.7,-3.0,2.0],tg=[1.3,-1.0,1.8],lens=32,hz=.8)
sh('f5',t(6,'piece')-.15,'case',X); sh('f6',t(6,'they')-.15,'burst',X,wire=1,at=.9,slow=.2); sh('f7',t(6,'then')-.15,'burst',X,at=1.5,slow=.42)
sh('g1',t(7,'but')-.3,'partial',G,2); sh('g2',t(7,'exhaust')-.9,'valves',X); sh('g3',t(7,'gearbox')-1.1,'gears',X); sh('g4',t(7,'where')-.5,'wings',G); sh('g5',t(7,'keep')-.25,'lowfront',B); sh('g6',t(7,'racing')-.9,'tyres',G); sh('g7',t(7,'now',2)-.15,'build',G); sh('g8',t(7,'this')-.3,'done',G,2)
sh('h1',t(8,'which')-.3,'aerial',B,2); sh('h2',t(8,'summer')-.5,'tower',B,2); sh('h3',t(8,'rider')-.2,'start',B,2); sh('h4',t(8,'bridge',2)-.2,'small',B,2); sh('h5',t(8,'kawasaki')-.15,'dash',B,v=[340,372],y=300)
for i,(fn,d,p) in enumerate([('launch',1.2,{}),('ftyre',.9,{}),('helmet',1.2,{}),('dash',1.5,dict(v=[375,390],y=620)),('lowfront',1.1,{}),('side2',1.1,{}),('over',1.0,dict(y=650)),('dash',1.6,dict(v=[391,400],y=860))]):
    sh(f'r{i}',RIDE+sum([1.2,.9,1.2,1.5,1.1,1.1,1.0,1.6][:i]),fn,B,**p)
sh('i1',t(9,CH[9][0][0])-.1,'away',B); sh('i2',t(9,'never')-.4,'herolow',B,2)
sh('j1',t(10,'so')-.3,'paper','paper',stamps=[['s1.png',5.396,-1,.14,.375,-4,.66],['s2.png',5.33,-1,.16,.14,3,.64],['s3.png',5.735,-1,.13,-.095,-5,.68]],cams=[[0,[-.3,-1.45,1.3],[.08,.15,0],44]])
sh('j2',t(10,'headlight')-.3,'hero',B,2); sh('j3',t(10,'120')-.15,'exhaust',G); sh('j4',t(10,'inspection')-.3,'inspect',G); sh('j5',t(10,'and',2)-.1,'paper','paper',stamps=[['s1.png',5.396,-1,.14,.375,-4,.66],['s2.png',5.33,('a',10,'warranty',1),.16,.14,3,.68],['s3.png',5.735,-1,.13,-.095,-5,.68],['s4.png',5.01,-1,.15,-.33,3,.62],['s5.png',6.08,-1,.12,-.565,-3,.70]],cams=[[0,[.2,-1.35,1.25],[.10,.05,0],42]]); sh('j6',t(10,'because',3)-.1,'start',B,2)
sh('k1',t(11,'but')-.3,'dark',G,2,off=0); sh('k2',t(11,'same')-.3,'sxgarage',G); sh('k3',t(11,'h2sx')-.3 if any(x[0]=='h2sx' for x in CH[11]) else t(11,'bike')+.6,'sx',B,2,tour=1); sh('k4',t(11,'kawasaki')-.3,'sx',B,2,tour=1,rot=35); sh('k5',t(11,'wildest')-.2,'side',B,y=150); sh('k6',t(11,'test')-.5,'imp',X,spin=[2.5,.05],cam=[.3,-2.0,.6,0,-1.6,.45]); sh('k7',t(11,'sometimes')-.3,'dark',G,2); sh('k8',t(11,'learn')-.2,'sxgarage',G); sh('k9',END-.2,'dark',G,2,off=.9)
for s in S:
    if s[2]=='sxgarage': s[5]['tour']=1
S.sort(key=lambda s:s[1]); res={}; edl=[]
for i,(id,st,fn,se,step,p) in enumerate(S):
    f0=round(st*FPS) if i else 0; f1=round((S[i+1][1] if i+1<len(S) else TOTAL)*FPS)
    if id=='a3b': f1=round(BO*FPS)
    def cv(x):
        if isinstance(x,tuple): return round(t(x[1],x[2],x[3])+(x[4] if len(x)>4 else 0)-f0/FPS,3)
        return [cv(y) for y in x] if isinstance(x,list) else x
    p={k:cv(v) for k,v in p.items()}; n=f1-f0
    res[id]=dict(n=n,step=step,set={'studio2':'studio'}.get(se,se),fn=fn,p=p); edl.append([id,f0,f1,step])
json.dump(res,open('shots.json','w'),indent=0); words=[[a[3],round(b0,2),round(b1,2),ch] for ch in range(1,12) for a in CH[ch] for A,Bq,s in OFF[ch] if A<=a[1]<Bq for b0,b1 in [(a[1]+s,a[2]+s)]]
json.dump(dict(edl=edl,pieces=PIE,words=words,blackout=[BO,BO+1.3],ride=RIDE,end=END,total=TOTAL),open('edl.json','w'))
fr=sum((f1-f0+st-1)//st for _,f0,f1,st in edl); print('total',round(TOTAL,1),'shots',len(edl),'frames to render',fr)
print(' '.join(f'{i}:{(b-a)/24:.1f}' for i,a,b,_ in edl)); bad=[i for i,a,b,_ in edl if b-a<10]; print('too short',bad)
