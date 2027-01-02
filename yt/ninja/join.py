import json,sys,os,subprocess,glob
fr,out=sys.argv[1:3]; S=json.load(open('yt/ninja/shots.json')); miss={}
for i,s in S.items():
    n,st=s['n'],s['step']; F=sorted(glob.glob(f'{fr}/{i}_*.jpg'))
    if not F: continue
    want=[f'{fr}/{i}_{f:04d}.jpg' for f in range(0,n,st)]; m=[w for w in want if not os.path.exists(w)]
    if m: miss[i]=[int(x[-8:-4]) for x in m]
    last=F[0]; L=open('l.txt','w')
    for w in want:
        if os.path.exists(w): last=w
        L.write(f"file '{os.path.abspath(last)}'\nduration {st/24}\n")
    L.write(f"file '{os.path.abspath(last)}'\n"); L.close()
    vf='fps=24' if st==1 else 'fps=12,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l.txt','-vf',vf+',format=yuv420p','-frames:v',str(n),'-c:v','libx264','-crf','13','-preset','medium',f'{out}/{i}.mp4'],check=False)
json.dump(miss,open(f'{out}/missing.json','w')); print(miss)
