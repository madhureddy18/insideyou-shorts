# splits the work evenly over machines. job.json: {"name","mode":"stills"|"film","shots":[ids] or null,"machines":n,"w","h","s"}
import json,math
j=json.load(open('yt/ninja/job.json')); S=json.load(open('yt/ninja/shots.json')); ids=j.get('shots') or list(S); M=j['machines']
cost={'garage':1.5,'bridge':1.,'studio':.8,'paper':.5,'jet':1.3}; T=[]
for i in ids:
    n=S[i]['n']; st=S[i]['step']; c=cost[S[i]['set']]
    if j['mode']=='stills':
        for q in j.get('at',[.7]): T.append([c+1.5,f'{i}:{int(n*q)//st*st}:{int(n*q)//st*st}'])
    else:
        fr=math.ceil(n/st); per=j.get('per',24); k=max(1,round(fr/per))
        for a in range(k): x,y=fr*a//k,fr*(a+1)//k-1; T.append([c*(y-x+1)+1.5,f'{i}:{x*st}:{y*st}'])
T.sort(reverse=True); B=[[0,[]] for _ in range(M)]
for c,t in T: b=min(B); b[0]+=c; b[1].append(t)
print('m='+json.dumps([{'i':i,'t':' '.join(b[1])} for i,b in enumerate(B) if b[1]]))
