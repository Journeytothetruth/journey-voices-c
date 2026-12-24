# python3 rec.py lang lesson-range [bitrate]: records one lesson at a time; finished lessons are skipped, so it can stop and go on
import sys,time; from core import *; from eng import *
lg,rng=sys.argv[1],sys.argv[2]; br=sys.argv[3] if len(sys.argv)>3 else '24k'; a,b=map(int,rng.split('-'))
O=f'out/{lg}'; os.makedirs(O,exist_ok=True); e=None
for n in range(a,b+1):
    if os.path.exists(f'{O}/{n}.json'): continue
    e=e or Eng(lg); t=time.time(); packs=[b'']; I=[]; sec=0
    for q in Qs(lg,n):
        qa=e.say([(clean(lg,q['q']),.25)]); aa=e.say(parts(lg,q)); sec+=(len(qa)+len(aa))/SR; Q=mp3(qa,br); A=mp3(aa,br)
        if packs[-1] and len(packs[-1])+len(Q)+len(A)>2300000: packs.append(b'')
        I.append([len(packs)-1,len(packs[-1]),len(Q),len(A)]); packs[-1]+=Q+A
    for i,p in enumerate(packs): open(f'{O}/{n}-{i}.mp3','wb').write(p)
    json.dump(I,open(f'{O}/{n}.json','w')); print(f'{lg} {n}: {len(I)} questions {sec/60:.0f} min, {sum(map(len,packs))/1e6:.1f} MB in {len(packs)} files, took {(time.time()-t)/60:.1f} min',flush=True)
