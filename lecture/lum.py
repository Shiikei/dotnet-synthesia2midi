# lum.py (2026-12-23, v2.6) : lumiere de chaque touche, image par image (Y U V), lignes haut+5 a haut+25, centre +-3 px
#   python3 lum.py <video> <sortie.npz> <haut donne par clavier.py> <KEYS.json>
import sys,json,subprocess,numpy as np
from video import fini,complete
F,S,haut=sys.argv[1],sys.argv[2],int(sys.argv[3]);K=sorted((k[2],k[1]) for k in json.load(open(sys.argv[4]))['keys']);P=[p for p,x in K];X=np.clip([int(round(x)) for p,x in K],3,1276);I=X[:,None]+np.arange(-3,4)
p=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-vf','scale=1280:-2,crop=iw:20:0:%d,format=yuv444p'%(haut+5),'-vsync','0','-f','rawvideo','-'],stdout=subprocess.PIPE);L=[]
while True:
    b=p.stdout.read(3*1280*20)
    if len(b)<76800:fini(p,'lumiere');break
    L.append(np.frombuffer(b,np.uint8).reshape(3,20,1280).mean(1)[:,I].mean(2))
complete(F,len(L));L=np.array(L,np.float32);np.savez(S,L=np.round(L*2).astype(np.uint16),P=P);print('lumiere',L.shape,flush=True)
