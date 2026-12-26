import json,re,sys
src=open('scenes.py').read(); S=sorted((m[0],round(float(m[1])*24),round(float(m[2])*24)) for m in re.findall(r"@shot\('(s\d+)', ([\d.]+), ([\d.]+)\)",src))
w=dict(s01=130,s02=105,s03=90,s04=85,s05=75,s07=48,s08=30,s09=38,s10=27,s11=42,s12=44,s13=30,s14=34,s15=45,s16=32,s17=48,s18=105,s19=98,s20=78); only=sys.argv[1:]
assert all(a[2]==b[1] for a,b in zip(S,S[1:])),S
F=[(s,f,w[s]) for s,a,b in S if not only or s in only for f in range(a,b)]; tot=sum(x[2] for x in F); n=20 if not only else min(20,max(1,round(tot/3000))); jobs=[[] for _ in range(n)]; acc=0
for s,f,c in F: jobs[min(n-1,int(acc/tot*n))].append((s,f)); acc+=c
J=[]
for i,j in enumerate(jobs):
    r=[]
    for s,f in j:
        if r and r[-1][0]==s: r[-1][2]=f+1
        else: r.append([s,f,f+1])
    J.append({'id':i,'cmd':';'.join(f'{a}:{b}:{c}' for a,b,c in r)})
json.dump({'name':'himalayan440-p1','scale':.8,'samples':24,'jobs':J},open('job.json','w'),indent=1); print(len(F),round(tot/3600,1),[j['cmd'] for j in J])
