# flammes_v2_8.py (2026-12-23) = flammes.py + 6e argument : <OUT>_courts.json de cascade_v2_8. Une note rejouee juste apres un silence court trouve une touche deja allumee :
#   l'absence de saut ne prouve plus rien, elle est gardee (Bling-Bang-Bang-Born, Re#5 a 28,65 s et 31,73 s, vraies). Sans silence court, resultat identique a flammes.py.
# flammes.py (2026-12-23, v2.6) : repere les fausses noires creees par des flammes ou un halo le long d'une barre blanche
#   python3 flammes.py <lum.npz> <lecture.mid> <images par s> <decalage ms de contact.py> [sortie.mid]
#   une noire est suspecte si, a la fois : une blanche voisine est tenue pendant plus de 20 % de sa duree ; sa touche ne change pas
#   de lumiere au contact (moins de 0,2 fois un allumage typique) ; elle n'est jamais lue seule 30 ms ou plus, avant ou apres la blanche
#   l'absence de saut seule ne suffit pas : le halo de la blanche peut masquer l'allumage (Doctor Doom, Sol#4 144,94 s et Re#4 204,27 s, vraies)
import sys,json,numpy as np
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from noter import midi
NO=(1,3,6,8,10)
def suspectes(L,P,M,fps,o,C=()):                    # L : images x (Y U V) x touches ; M : notes (debut, duree, hauteur) ; o : decalage en s
    I={int(p):j for j,p in enumerate(P)}
    def saut(t,p):
        c=int(np.ceil((t+o)*fps));j=I[p];x=L[max(0,c-int(.13*fps)-1):max(1,c-1),:,j];y=L[c+1:c+1+max(2,int(.09*fps)),:,j]
        return np.median(y,0)-np.median(x,0) if len(x) and len(y) else np.full(3,np.nan)
    M=sorted(M);M=[m for m in M if m[2] in I];J=np.array([saut(t,p) for t,d,p in M]);U={}
    for k in(0,1):                             # allumage typique des blanches (0) et des noires (1)
        Q=J[np.array([(p%12 in NO)==bool(k) for t,d,p in M])&np.isfinite(J[:,0])];u=np.median(Q,0) if len(Q) else np.zeros(3)
        for _ in range(5):
            if np.linalg.norm(u)<1e-3:break
            g=Q@u/(u@u)>.4;u=np.median(Q[g],0) if g.sum()>5 else u
        U[k]=u
    out=[];u=U[1]
    if u@u<=1:return out
    for (t,d,p),j in zip(M,J):
        if p%12 not in NO:continue
        V=[(max(t,a),min(t+d,a+b)) for a,b,q in M if abs(q-p)==1 and min(t+d,a+b)>max(t,a)];r=float(j@u/(u@u))
        if any(f-e>.2*d for e,f in V) and abs(r)<.2:
            s=max(min(e for e,f in V)-t,t+d-max(f for e,f in V))
            out.append(dict(t=round(t,3),note=p,ms=round(1000*d),saut=round(r,2),seule_ms=round(1000*s),verdict='garder (lue seule)' if s>=.03 else 'garder (rejouee, touche deja allumee)' if any(c[2]==p and 0<t-c[0]<.08 for c in C) else 'retirer'))
    return out
if __name__=='__main__':
    z=np.load(sys.argv[1]);M=midi(sys.argv[2]);S=suspectes(z['L'].astype(np.float32)/2,z['P'],M,float(sys.argv[3]),float(sys.argv[4])/1000,json.load(open(sys.argv[6]))['coupes'] if len(sys.argv)>6 else ())
    print(json.dumps(dict(retirer=sum(x['verdict']=='retirer' for x in S),cas=S)))
    if len(sys.argv)>5:
        from decale import ecrit
        ecrit([m for m in M if not any(x['verdict']=='retirer' and abs(m[0]-x['t'])<.002 and m[2]==x['note'] for x in S)],sys.argv[5])
