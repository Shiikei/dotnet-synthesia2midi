# visible.py (2026-12-23) : periodes ou le clavier n'est pas a l'ecran, d'apres la lumiere des touches image par image (lum.npz)
#   python3 visible.py <lum.npz> <images par seconde> [<lecture.mid> <decalage ms de contact.py> <sortie.mid>]
#   clavier present = profil des touches ressemblant au profil habituel (correlation > 0,35) ; un fondu ou des touches allumees gardent assez de profil
#   mesure sur 7 videos : 0,40 au moins clavier present (Firestarter, Doctor Doom compris), moins de 0,30 clavier absent (hors transitions)
#   absence retenue : 1,5 s au moins, trous de moins de 0,5 s ignores, 0,25 s de marge a chaque bout
#   une note est retiree si son attaque, recalee au contact, tombe dans une absence (page de partition ou generique lus comme des barres, RUSH E) ; une note deja engagee garde sa fin
#   garde-fou : si plus de 5 % des notes tombaient dans les absences, rien n'est retire (clavier mal reconnu plutot qu'absent), cle refus
import sys,json,shutil,numpy as np
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def absences(Y,fps):
    n=len(Y);B=np.median(Y[int(.05*n):int(.95*n)],0);z=B-B.mean();u=Y-Y.mean(1,keepdims=True)
    c=(u*z).sum(1)/np.maximum(1e-6,np.sqrt((u*u).sum(1)*(z*z).sum()));g=Y.std(1)/max(1,B.std());ok=c>.35
    def runs(x):e=np.flatnonzero(np.diff(np.concatenate([[0],x.astype(np.int8),[0]])));return list(zip(e[::2],e[1::2]))
    for i,j in runs(ok):
        if j-i<.5*fps:ok[i:j]=False
    A=[(i/fps,j/fps) for i,j in runs(~ok) if j-i>=1.5*fps]
    return [(round(float(a+(.25 if a>0 else 0)),2),round(float(b-(.25 if b<n/fps-.01 else 0)),2)) for a,b in A],c,g,ok
if __name__=='__main__':
    Y=np.load(sys.argv[1])['L'][:,0,:].astype(np.float32)/2;A,c,g,ok=absences(Y,float(sys.argv[2]))
    X=[];refus=False;n_=0
    if len(sys.argv)>3:
        from noter import midi
        from decale import ecrit
        M=midi(sys.argv[3]);o=float(sys.argv[4])/1000;X=[m for m in M if any(a<=m[0]+o<=b for a,b in A)]
        refus=len(X)>.05*len(M);n_=len(X);X=[] if refus else X
        if X:ecrit([m for m in M if m not in X],sys.argv[5])
        else:shutil.copyfile(sys.argv[3],sys.argv[5])
    print(json.dumps(dict(retirees=[[round(m[0]+o,3),m[2],round(1000*m[1])] for m in X],refus=n_ if refus else 0,absences=A,duree=round(len(Y)/float(sys.argv[2]),2),images_absentes=int((~ok).sum()),correlation_min_presente=round(float(c[ok].min()),2) if ok.any() else None,isolees=int((c<=.35).sum()-sum(round((b-a)*float(sys.argv[2])) for a,b in A)))))
