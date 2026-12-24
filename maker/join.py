# puts the finished lessons of every language together, with the list the website reads
import json,glob,os,re,shutil
os.makedirs('pub',exist_ok=True); open('pub/.nojekyll','w'); open('pub/index.html','w').write('<!doctype html><meta charset="utf-8"><title>Journey to the Truth</title><meta http-equiv="refresh" content="0;url=https://journeytothetruth.world/">')
V={}
for f in glob.glob('got/**/*.json',recursive=True):
    l=os.path.basename(os.path.dirname(f)); n=os.path.basename(f)[:-5]; I=json.load(open(f)); d=os.path.dirname(f); sz={}
    for p,s,q,a in I: sz[p]=s+q+a
    assert all(os.path.getsize(f'{d}/{n}-{p}.mp3')==z for p,z in sz.items()),f
    os.makedirs('pub/'+l,exist_ok=True); [shutil.move(f'{d}/{n}-{p}.mp3',f'pub/{l}/{n}-{p}.mp3') for p in sz]; V.setdefault(l,{})[n]=I
for l,v in V.items():
    open(f'pub/{l}/index.js','w').write('// lesson: [pack, start, length of question, length of answer]\nexport const V='+json.dumps({k:v[k] for k in sorted(v,key=int)},separators=(',',':'))+';\n'); print(l,len(v))
