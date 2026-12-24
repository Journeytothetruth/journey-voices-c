import sys,os,urllib.request as u,subprocess
l=sys.argv[1]; os.makedirs('m',exist_ok=True)
K='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'; S='https://huggingface.co/willwade/mms-tts-multilingual-models-onnx/resolve/main/'
def g(a,b):
    for i in range(5):
        try: u.urlretrieve(a,b); return
        except Exception as e: print(e); err=e
    raise err
if l=='ja': g(K+'kokoro-v1.0.onnx','m/kokoro.onnx'); g(K+'voices-v1.0.bin','m/voices.bin')
elif l in('km','lo','my'):
    d={'km':'khm','lo':'lao','my':'mya'}[l]; os.makedirs('m/'+d,exist_ok=True)
    for f in('model.onnx','tokens.txt'): g(S+d+'/'+f,f'm/{d}/{f}')
else:
    from eng import PV; n=PV[l][0]; a,b,q=n.split('-'); p=f'https://huggingface.co/rhasspy/piper-voices/resolve/main/{a[:2]}/{a}/{b}/{q}/{n}.onnx'
    g(p,f'm/{n}.onnx'); g(p+'.json',f'm/{n}.onnx.json')
