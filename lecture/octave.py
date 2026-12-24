# octave.py (2026-12-23, v2.6) : controle par le son que la numerotation des touches n'est pas decalee d'une ou deux octaves
#   python3 octave.py <video> <lecture.mid non decalee> [decalages de test, en demi-tons]
#   correction = demi-tons a ajouter au MIDI (0 = octave confirmee, incertaine = pas de verdict net). Mesures en dB.
#   a chaque attaque : energie qui apparait a la fondamentale supposee, moins une penalite si elle apparait aussi une octave plus bas ;
#   une mesure est ecartee si une autre note jouee au meme moment explique deja cette frequence
import sys,json,subprocess,numpy as np
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from noter import midi
from video import infos,lire
SR=11025;N=4096;HA=(0,12,19,24,28,31,34,36)
def son(F): return np.frombuffer(lire(['ffmpeg','-v','error','-i',F,'-vn','-ac','1','-ar',str(SR),'-f','s16le','-'],'son') if infos(F,'codec_type','a:0') else b'',np.int16).astype(np.float32)/32768
def retard(a,A):
    H=55;M=256;k=(len(a)-M)//H;w=np.hanning(M);E=np.zeros(k);old=None
    for i in range(0,k,4000):
        j=np.arange(i,min(k,i+4000));S=np.log1p(200*np.abs(np.fft.rfft(a[j[:,None]*H+np.arange(M)]*w,axis=1)));D=np.diff(np.vstack([S[:1] if old is None else old,S]),axis=0);E[j]=np.clip(D,0,None).sum(1);old=S[-1:]
    g=np.arange(-.25,1.15,.005);x=np.arange(k)*H/SR+M/2/SR;m=np.mean([np.interp(t+g,x,E) for t in A],0);return g[np.convolve(m,np.ones(3)/3,'same').argmax()]
def mesure(a,L,o,tr=0):
    w=np.hanning(N);C={-12:[],0:[],12:[]};T=np.array([x[0] for x in L]);cache={}
    def spec(i):
        if i not in cache:cache[i]=np.abs(np.fft.rfft(a[i:i+N]*w))
        return cache[i]
    for t,d,p in L:
        i=int((t+o)*SR);j=i-N
        if j<0 or i+N>len(a):continue
        act=[(b,q) for u,b,q in L[max(0,np.searchsorted(T,t-6)):np.searchsorted(T,t+.35)] if u+b>t-.45 and not (abs(u-t)<.004 and q==p)]
        for s in(-12,0,12):
            m=p+s
            if not 40<=m+tr<=96:continue
            if any((m-q) in HA or (s!=12 and m==q) for b,q in act):continue
            if s==12 and any((m-q) in HA for b,q in act):continue
            f=440*2**((m+tr-69)/12)*N/SR;l,h=int(np.floor(f*.98)),int(np.ceil(f*1.02))+1;A=spec(i)[l:h].max();B=spec(j)[l:h].max();v=spec(i)[int(f*.80):int(f*1.25)+2];C[s].append(20*np.log10((A+1e-4)/(max(B,np.median(v))+1e-4)))
    R={s:(round(float(np.median(x)),1),len(x)) if len(x)>=8 else (None,len(x)) for s,x in C.items()};z=R[0][0];b=R[-12][0];h=R[12][0]
    if z is None or b is None:return dict(octave='incertaine',raison='trop peu de mesures',mesures=R)
    return dict(z=z,b=b,mesures=R)
def decide(a,L,o):                             # score = ce qui apparait a la fondamentale, penalise par ce qui apparait une octave dessous
    S={}
    for tr in(-24,-12,0,12,24):
        r=mesure(a,L,o,tr)
        if r.get('z') is not None:S[tr]=round(r['z']-2*max(0,r['b']),1)
    if not S:return dict(correction=None,raison='trop peu de mesures')
    k=max(S,key=S.get);m=S[k]-max([S[x] for x in S if x!=k] or [-99]);return dict(correction=k if S[k]>8 and m>5 else 'incertaine',marge=round(m,1),scores=S)
if __name__=='__main__':
    a=son(sys.argv[1])
    if len(a)<SR*5:print('pas de son');sys.exit()
    L=sorted(midi(sys.argv[2]));T=sorted({t for t,d,p in L});o=retard(a,[t for i,t in enumerate(T) if i==0 or t-T[i-1]>.09]);L=L[:1500]
    for x in map(int,sys.argv[3:] or ['0']):print('  test %+d :'%x,json.dumps(decide(a,[(t,d,p+x) for t,d,p in L],o)),flush=True)
