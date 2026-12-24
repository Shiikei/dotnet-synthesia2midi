# fondu.py (2026-12-23, v2.6 etape 4) : instant ou le clavier apparait et courbe du fondu d'ouverture, d'apres la lumiere des touches
#   python3 fondu.py <lum.npz> <images par seconde> <sortie.json>   (sortie = GAIN de cascade_v2_5_2.py)
#   clavier visible = au moins 60 % des touches claires assombries dans la meme proportion (a 25 % pres), de facon stable
import sys,json,numpy as np
def fondu(Y,fps):
    n=len(Y);B=np.median(Y[int(.05*n):int(.95*n)],0);N=int(min(n,25*fps));g=np.ones(N);c=np.zeros(N);m=B>np.percentile(B,35)
    for i in range(N):
        q=Y[i,m]/B[m];g[i]=np.median(q);c[i]=(np.abs(q-g[i])/max(g[i],.02)<.25).mean()
    k=int(.4*fps);ok=np.array([c[i:i+k].min()>=.6 and g[i:i+k].min()>.12 for i in range(N-k)])
    a=next((i for i in range(len(ok)) if ok[i:i+int(1.5*fps)].mean()>.9),0);return a,g,c
if __name__=='__main__':
    fps=float(sys.argv[2]);L=np.load(sys.argv[1])['L'][:,0,:]/2.;a,g,c=fondu(L,fps);f=next((i for i in range(len(g)) if g[i:i+5].min()>.95),0);G=np.where(np.arange(len(g))<f+2,g,1.)
    json.dump(dict(a=a,g=[round(float(x),3) for x in G]),open(sys.argv[3],'w'));print('clavier visible a %.2f s, pleine lumiere a %.2f s'%(a/fps,f/fps))
