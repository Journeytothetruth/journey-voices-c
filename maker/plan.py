import json,os
J=[]
for l in('km','lo','my'):
    T=[n for n in range(1,29) if not os.path.exists(f'out/{l}/{n}.json')]
    for i in range(0,len(T),3): J.append({'l':l,'r':' '.join(map(str,T[i:i+3]))})
print('m='+json.dumps({'include':J}))
