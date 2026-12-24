import json,re,os,sys,time,subprocess,hashlib,numpy as np
W='lang/'
def L(p): t=open(p).read(); return json.loads(t[t.index('{'):].rstrip().rstrip(';'))
DIG={ord(c):str(i%10) for s in('០១២៣៤៥៦៧៨៩','໐໑໒໓໔໕໖໗໘໙','၀၁၂၃၄၅၆၇၈၉','०१२३४५६७८९','٠١٢٣٤٥٦٧٨٩') for i,c in enumerate(s)}
# numbers in words
def big(n,U,F):
    for v,w,one in U:
        if n>=v:
            a,b=divmod(n,v); return (big(a,U,F) if (a>1 or one) else '')+w+(big(b,U,F) if b else '')
    return F(n)
def km(n):
    o='សូន្យ មួយ ពីរ បី បួន ប្រាំ ប្រាំមួយ ប្រាំពីរ ប្រាំបី ប្រាំបួន'.split(); t=' ដប់ ម្ភៃ សាមសិប សែសិប ហាសិប ហុកសិប ចិតសិប ប៉ែតសិប កៅសិប'.split(' ')
    F=lambda k:o[k] if k<10 else t[k//10]+(o[k%10] if k%10 else '')
    return big(n,[(10**9,'ពាន់លាន',1),(10**6,'លាន',1),(1000,'ពាន់',1),(100,'រយ',1)],F)
def lo(n):
    o='ສູນ ໜຶ່ງ ສອງ ສາມ ສີ່ ຫ້າ ຫົກ ເຈັດ ແປດ ເກົ້າ'.split()
    def F(k):
        if k<10: return o[k]
        a,b=divmod(k,10); return ('ສິບ' if a==1 else 'ຊາວ' if a==2 else o[a]+'ສິບ')+('' if not b else 'ເອັດ' if b==1 else o[b])
    return big(n,[(10**9,'ຕື້',1),(10**6,'ລ້ານ',1),(10**5,'ແສນ',1),(10**4,'ໝື່ນ',1),(1000,'ພັນ',1),(100,'ຮ້ອຍ',1)],F)
def my(n):
    o='သုည တစ် နှစ် သုံး လေး ငါး ခြောက် ခုနစ် ရှစ် ကိုး'.split()
    F=lambda k:o[k] if k<10 else ((o[k//10] if k//10>1 else '')+('ဆယ့်' if k%10 else 'ဆယ်')+(o[k%10] if k%10 else ''))
    return big(n,[(10**9,'ဘီလီယံ',1),(10**6,'သန်း',1),(10**5,'သိန်း',1),(10**4,'သောင်း',1),(1000,'ထောင်',1),(100,'ရာ',1)],F)
def zh(n):
    o='零一二三四五六七八九'
    if n>=10**8: a,b=divmod(n,10**8); return zh(a)+'亿'+(zh(b) if b else '')
    if n>=10**4: a,b=divmod(n,10**4); return zh(a)+'万'+(('零' if b<1000 else '')+zh(b) if b else '')
    r='';z=0
    for v,w in((1000,'千'),(100,'百'),(10,'十'),(1,'')):
        d=n//v%10
        if d: r+=('零' if z and r else '')+('' if v==10 and d==1 and not r else o[d])+w; z=0
        elif r: z=1
    return r or '零'
NW=dict(km=km,lo=lo,my=my,zh=zh)
to=dict(ar=' إلى ',es=' al ',hi=' से ',ko='절부터 ',km=' ដល់ ',lo=' ຫາ ',my=' မှ ',pt=' a ',sq=' deri ',tr=' ile ',zh='至',ja='から')
CV=dict(ar=lambda c,v:f' الأصحاح {c}، الآية {v}',es=lambda c,v:f' capítulo {c}, versículo {v}',hi=lambda c,v:f' अध्याय {c}, पद {v}',ko=lambda c,v:f' {c}장 {v}절',km=lambda c,v:f' ជំពូក {c} ខ {v}',lo=lambda c,v:f' ບົດທີ {c} ຂໍ້ {v}',my=lambda c,v:f' အခန်းကြီး {c} အခန်းငယ် {v}',pt=lambda c,v:f' capítulo {c}, versículo {v}',sq=lambda c,v:f' kapitulli {c}, vargu {v}',tr=lambda c,v:f' bölüm {c}, ayet {v}',zh=lambda c,v:f'第{c}章{v}节',ja=lambda c,v:f'{c}章{v}節')
AND=dict(ar=' و',es=' y ',hi=' और ',ko=', ',km=' និង ',lo=' ແລະ ',my=' နှင့် ',pt=' e ',sq=' dhe ',tr=' ve ',zh='、',ja='、')
def cv(lg,s):
    def f(m):
        vs=re.sub(r'[\s]*[,،、၊，][\s]*',AND[lg],m.group(2)); vs=re.sub(r'\s*[-–]\s*',lambda _:'节至' if 0 else to[lg],vs)
        if lg=='ko': vs=vs.replace('절부터 ','절부터 ')
        return CV[lg](m.group(1),vs)
    return re.sub(r'\s*(\d+)\s*[:：]\s*(\d+(?:\s*[-–]\s*\d+)?(?:\s*[,،、၊，]\s*\d+(?:\s*[-–]\s*\d+)?(?!\s*[:：\d]))*)',f,s)
ORD=dict(es=lambda s:re.sub(r'\b([123]) (?=[A-ZÁÉÍÓÚ])',lambda m:('Primera de ','Segunda de ','Tercera de ')[int(m[1])-1],s),
 pt=lambda s:re.sub(r'\b([123]) (?=[A-ZÁÉÍÓÚÂÊÔ])',lambda m:('Primeira de ','Segunda de ','Terceira de ')[int(m[1])-1],s),
 tr=lambda s:re.sub(r'\b([123])\. (?=[A-ZÇĞİÖŞÜ])',lambda m:('Birinci ','İkinci ','Üçüncü ')[int(m[1])-1],s),
 sq=lambda s:re.sub(r'\b([123]) (?=[A-ZÇË])',lambda m:('E para e ','E dyta e ','E treta e ')[int(m[1])-1],s),
 hi=lambda s:re.sub(r'(?<!\d)([123]) (?=[^\s\d]+ \d+:)',lambda m:('पहला ','दूसरा ','तीसरा ')[int(m[1])-1],s),
 ar=lambda s:re.sub(r'(?<!\d)([123]) ([^\s\d]+)(?= \d+:)',lambda m:m[2]+' '+('الأولى','الثانية','الثالثة')[int(m[1])-1],s))
def clean(lg,s):
    s=s.translate(DIG); s=re.sub(r'\s*[（(](?=[^）)]*(?:\d+\s*[:：]\s*\d|KJV))[^）)]*[）)]','',s); s=re.sub(r'<[^>]+>','',s)
    if lg in ORD: s=ORD[lg](s)
    s=cv(lg,s)
    s=re.sub(r'(?<=\d)[.,](?=\d{3}(?!\d))','',s)
    s=re.sub(r'(\d+)\s*[-–]\s*(\d+)',lambda m:m[1]+to[lg].replace('절부터','')+m[2],s)
    if lg in NW: s=re.sub(r'\d+',lambda m:NW[lg](int(m[0])),s)
    s=re.sub(r'[“”"«»„‟「」『』*_]','',s); s=s.replace('…','.').replace('’',"'").replace('‘','').replace('\n','. ')
    if lg=='tr': s=TRF(s)
    return re.sub(r'\s+',' ',s).strip()
TRF=lambda s:re.sub(r"(?<=[a-zçğıöşü])'(?=[a-zçğıöşü])",'',s)
def parts(lg,q):
    "the same order as the first recordings: verse, reference, explanation, cards, details"
    P=[]
    for v in q['v']: P+=[(v[3] if len(v)>3 and v[3] else v[0],.30),(v[1],.55)]
    P+=[(s,.5) for s in q['a']]
    x=q.get('x')
    if x:
        k=x['k']
        if k in('facts','steps','flip'):
            P.append((x['q'],.45))
            for a in x['a']: P+=[(a[0],.28),(a[1],.45)]
        elif k=='claims': P+=[(x['q'],.45)]+[(a,.4) for a in x['a']]
        elif k=='scene':
            for a in x.get('list',[]): P+=[(a[0],.28),(a[1],.45)]
        if x.get('end'): P.append((x['end'],.45))
    if q.get('n'): P.append((q['n'],.45))
    for a in q.get('d',[]): P+=[(a[0],.28),(a[1],.45)]
    return [(clean(lg,s),g) for s,g in P if clean(lg,s)]
def Qs(lg,n): return [q for a in L(f'{W}{lg}/{n}.js')['acts'] for q in a['q']]
if __name__=='__main__':
    for lg in sys.argv[1:]:
        q=Qs(lg,1); print('==',lg,clean(lg,q[1]['q'])); print(' | '.join(p for p,_ in parts(lg,q[1]))[:500]); print(' | '.join(p for p,_ in parts(lg,q[9]))[-260:])
