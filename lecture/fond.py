# fond.py (2026-12-23, v2.7) : decor fixe derriere les barres, mesure sur les images d'origine (30e centile dans le temps, pixel par pixel)
#   python3 fond.py <video> <haut du clavier> <sortie.npz>   ; les images sans clavier (titres) sont ecartees
#   corriger = fond median > 30, ou zone de plus de 60 px au-dessus du plancher de 45 de la cascade ; change = part du decor qui varie, par quart de video
import sys,json,subprocess,numpy as np
from video import fini
F,haut,S=sys.argv[1],int(sys.argv[2]),sys.argv[3];YB=365;W=1280
j=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=avg_frame_rate:format=duration','-of','json',F],capture_output=True,text=True).stdout);u,w=map(int,j['streams'][0]['avg_frame_rate'].split('/'));pas=max(1,int(float(j['format']['duration'])*u/w)//240)
p=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-vf','select=not(mod(n\\,%d)),scale=1280:-2,format=gray,crop=1280:%d:0:0'%(pas,haut+30),'-vsync','0','-f','rawvideo','-'],stdout=subprocess.PIPE);A=[];K=[]
while True:
    b=p.stdout.read((haut+30)*W)
    if len(b)<(haut+30)*W:fini(p,'fond');break
    a=np.frombuffer(b,np.uint8).reshape(-1,W);A.append(a[:YB].copy());K.append(a[haut+5:haut+25].mean(0))
K=np.array(K);R=np.median(K,0);z=R-R.mean();c=np.array([((k-k.mean())*z).sum()/max(1e-6,np.sqrt(((k-k.mean())**2).sum()*(z**2).sum())) for k in K]);g=K.std(1)/max(1,R.std())
ok=(c>.7)&(g>.8);A=np.array(A)[ok]
def cen(X):return np.concatenate([np.percentile(X[:,y:y+40],30,axis=0) for y in range(0,YB,40)]).astype(np.float32)
B=cen(A);col=np.median(B,0);x=np.flatnonzero(R>60);x0,x1=x[0],x[-1]
e=np.flatnonzero(np.diff(np.concatenate([[0],(np.convolve(col,np.ones(3)/3,'same')>45).astype(int),[0]])));bloc=int(max(e[1::2]-e[::2])) if len(e) else 0
q=np.array_split(A,4);d=[float((np.abs(cen(s)-B)>15).mean()) for s in q]
med=float(np.median(col[x0:x1+1]));np.savez(S,B=B);print(json.dumps(dict(corriger=bool(med>30 or bloc>60),images=int(ok.sum()),ecartees=int((~ok).sum()),median=round(float(np.median(col[x0:x1+1])),1),c10=round(float(np.percentile(col[x0:x1+1],10)),1),c90=round(float(np.percentile(col[x0:x1+1],90)),1),max=round(float(col.max()),1),bloc=bloc,change=[round(v,3) for v in d])))
