import numpy as np,re,os,json,subprocess
os.environ.setdefault('OMP_NUM_THREADS','1')
SR=24000
PV=dict(ar=('ar_JO-kareem-medium',1.12),es=('es_ES-davefx-medium',1.12),hi=('hi_IN-pratham-medium',1.12),ko=('ko_KR-kss-medium',1.10),pt=('pt_BR-faber-medium',1.12),sq=('sq_AL-edon-medium',1.12),tr=('tr_TR-dfki-medium',1.10),zh=('zh_CN-chaowen-medium',1.12))
MM=dict(km='khm',lo='lao',my='mya')
def rs(a,sr):
    if sr==SR: return a
    from scipy.signal import resample_poly; from math import gcd
    g=gcd(sr,SR); return resample_poly(a,SR//g,sr//g).astype(np.float32)
def trim(a,th=.012,pad=.03):
    i=np.flatnonzero(np.abs(a)>th); 
    return a[max(0,i[0]-int(pad*SR)):i[-1]+int((pad+.05)*SR)] if len(i) else a[:0]
def level(a,t=.148):
    m=np.abs(a)>.01
    if not m.any(): return a
    a=a*(t/np.sqrt(np.mean(a[m]**2)))
    # peaks are rounded off softly above .6, never clipped
    x=np.abs(a); return np.where(x>.6,np.sign(a)*(.6+.28*np.tanh((x-.6)/.28)),a).astype(np.float32)
class Eng:
    def __init__(s,lg):
        s.lg=lg; import onnxruntime as ort
        if lg in PV:
            from piper import PiperVoice,SynthesisConfig
            s.v=PiperVoice.load(f'm/{PV[lg][0]}.onnx'); o=ort.SessionOptions(); o.intra_op_num_threads=1; o.inter_op_num_threads=1
            s.v.session=ort.InferenceSession(f'm/{PV[lg][0]}.onnx',o,providers=['CPUExecutionProvider']); s.c=SynthesisConfig(length_scale=PV[lg][1],noise_scale=.6,noise_w_scale=.7)
        elif lg in MM:
            import sherpa_onnx as so
            d='m/'+MM[lg]; s.t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=d+'/model.onnx',lexicon='',tokens=d+'/tokens.txt',noise_scale=.6,noise_scale_w=.7,length_scale=1.06),num_threads=1,provider='cpu')))
            s.ok=set(l[0] for l in open(d+'/tokens.txt') if l.strip())|{' '}
        else:
            from kokoro_onnx import Kokoro; from misaki import ja
            o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get('KT','1')); s.k=Kokoro.from_session(ort.InferenceSession('m/kokoro.onnx',o,providers=['CPUExecutionProvider']),'m/voices.bin'); s.g=ja.JAG2P(); s.voice=os.environ.get('JV','jm_kumo')
    def raw(s,t):
        if s.lg in PV:
            L=[x.audio_float_array for x in s.v.synthesize(t,s.c)]
            sr=s.v.config.sample_rate; o=[]
            for a in L: o+=[trim(rs(a,sr)),np.zeros(int(.24*SR),np.float32)]
            return np.concatenate(o[:-1]) if o else np.zeros(0,np.float32)
        if s.lg in MM:
            if s.lg=='lo': t=t.replace('ໜ','ຫນ').replace('ໝ','ຫມ').replace('ຳ','ໍາ').replace('ຣ','ຣ'); t=re.sub(r'(\S)\s*ໆ',r'\1',t)
            o=[]
            for seg in re.split(r'([.,;:!?។៕៖၊။—–]+|\s-\s)',t):
                if re.fullmatch(r'[.,;:!?។៕៖၊။—–\s-]*',seg or ' '): 
                    if seg.strip(): o.append(np.zeros(int((.34 if re.search('[.!?។៕။]',seg) else .2)*SR),np.float32))
                    continue
                seg=''.join(c for c in seg.lower() if c in s.ok).strip()
                if len(seg)<1: continue
                # long phrases are read in pieces, cut at a space
                W=[''] 
                for w in seg.split(' '):
                    if len(W[-1])+len(w)>95 and W[-1]: W.append('')
                    W[-1]=(W[-1]+' '+w).strip()
                for w in W:
                    a=s.t.generate(w,sid=0,speed=1.0); o+=[trim(rs(np.array(a.samples,np.float32),a.sample_rate)),np.zeros(int(.09*SR),np.float32)]
            return np.concatenate(o) if o else np.zeros(0,np.float32)
        o=[]
        for sen in re.findall(r'[^。！？]+[。！？]?',t):
            for ch in ([sen] if len(sen)<90 else re.findall(r'.{1,88}(?:[、，]|$)|.{1,88}',sen)):
                p=s.g(ch); p=p[0] if isinstance(p,tuple) else p; r=s.k.create(p,voice=s.voice,speed=float(os.environ.get('JS','.9')),is_phonemes=True); a,sr=r[0],r[1]; o+=[trim(rs(a.astype(np.float32),sr)),np.zeros(int(.25*SR),np.float32)]
        return np.concatenate(o[:-1]) if o else np.zeros(0,np.float32)
    def say(s,P):
        o=[np.zeros(int(.06*SR),np.float32)]
        for t,g in P:
            a=s.raw(t)
            if len(a): o+=[level(a),np.zeros(int(g*SR),np.float32)]
        return np.concatenate(o)
def mp3(a,br):
    return subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',br,'-reservoir','0','-write_xing','0','-id3v2_version','0','-f','mp3','-'],input=a.astype(np.float32).tobytes(),capture_output=True).stdout
