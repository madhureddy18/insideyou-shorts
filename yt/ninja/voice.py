import json,subprocess
E=json.load(open('edl.json')); inp=[];fl=[]
for i,(ch,a,b,s) in enumerate(E['pieces']):
    inp+=['-i',f'vo/c{ch:02d}.wav']; fl.append(f"[{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={b-a-.06:.3f}:d=0.06,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=2,equalizer=f=140:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2,adelay={int(s*1000)}[v{i}]")
n=len(fl); subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fl)+';'+''.join(f'[v{i}]' for i in range(n))+f"amix={n}:normalize=0,apad=whole_dur={E['total']},atrim=0:{E['total']},loudnorm=I=-16:TP=-3:LRA=7[o]",'-map','[o]','-ar','48000','-ac','1','voice.wav'],check=True)
