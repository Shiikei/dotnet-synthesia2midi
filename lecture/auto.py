# auto.py (2026-12-23, v2.6) : une video -> un MIDI, sans aucun reglage
#   python3 auto.py <video> <prefixe de sortie>        (1 a 3 min ; numpy et ffmpeg requis ; les scripts voisins sont cherches a cote de celui-ci)
#   <prefixe>.mid : lecture brute | <prefixe>_auto.mid : cale sur l'allumage des touches | <prefixe>_auto_filtre.mid : sans les fausses noires de flammes.py
#   <prefixe>_rapport.json : toutes les mesures et les alertes. L'octave est controlee par le son, jamais corrigee.
# v3.0.1 (2026-12-24) : memes notes que la v3.0. Grands tableaux sur disque (moins de memoire), lecture interrompue = erreur, videos d'une autre largeur que 1280 px mises a l'echelle (video.py)
# v3.0 (2026-12-24) : cascade_v3_0.py (touches noires decalees ou rares, La0 a Si0) ; cle barres_sans_note du rapport : barres nettes qui n'ont donne aucune note, clavier visible ; 3 passages ou plus au meme endroit (0,5 s d'ecart au moins) = alerte
# v2.9 (2026-12-23) : cascade_v2_9.py (silence d'une ligne) ; visible.py retire les notes attaquees quand le clavier n'est pas a l'ecran (cle visible du rapport ; <prefixe>.mid les garde)
# v2.8 (2026-12-23) : cascade_v2_8.py ; le rapport liste les silences courts coupes et refuses (cle silences_courts)
import sys,json,subprocess,os,time,re
T=os.path.dirname(os.path.abspath(__file__))+'/';F,n=sys.argv[1:3];E=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=os.pathsep.join([T]+[x for x in [os.environ.get('PYTHONPATH')] if x]));t0=time.time();A=[]
def go(s,*a,**k):
    r=subprocess.run(['python3',T+s,*map(str,a)],capture_output=True,text=True,env=dict(E,**{x:str(y) for x,y in k.items()}))
    if r.returncode:print('ECHEC',s,'arrete par le systeme (signal %d, memoire insuffisante ?)'%-r.returncode if r.returncode<0 else (r.stdout+r.stderr).strip()[-400:]);sys.exit(1)
    return r.stdout.strip().split('\n')
v=json.loads(go('vitesse.py',F,'--sauts')[-1])
if not v['vp']:print('ECHEC vitesse',v);sys.exit(1)
vp=v.get('vp_moyen') or v['vp'];k=json.loads(go('clavier.py',F,n+'_k.json')[-1])
go('lum.py',F,n+'_lum.npz',k['haut'],n+'_k.json');g=go('fondu.py',n+'_lum.npz',v['fps'],n+'_g.json')[-1]
d=json.loads(go('fond.py',F,k['haut'],n+'_decor.npz')[-1])
c=go('cascade_v3_0.py',MINPITCH=21,F=F,FPS=v['fps'],VP=vp,YB=0,YW=0,KEYS=n+'_k.json',GAIN=n+'_g.json',OUT=n,**(dict(DECOR=n+'_decor.npz') if d['corriger'] else {}))[-1]
x,y=re.search(r'inexpliquees (\d+) / (\d+)',c).groups();inex=100*int(x)/max(1,int(y))
if d['corriger']:A.append('fond clair retire (%.0f)'%d['median'])
if max(d['change'])>.1:A.append('decor changeant')
if inex>6:A.append('%.0f %% de lignes inexpliquees'%inex)
if inex>30:                                     # lecture absurde : pas de MIDI final, tout est garde pour le diagnostic
    os.replace(n+'.mid',n+'_diagnostic.mid');json.dump(dict(video=F,statut='LECTURE RATEE',vitesse=v,clavier=k,fondu=g,fond=d,lecture=c,alertes=A),open(n+'_rapport.json','w'),indent=1)
    print(os.path.basename(n),'LECTURE RATEE : %.0f %% de lignes inexpliquees, aucun MIDI exporte (voir %s_rapport.json et %s_diagnostic.mid)'%(inex,os.path.basename(n),os.path.basename(n)),flush=True);sys.exit(2)
s=json.loads(go('contact.py',F,n+'.mid',n+'_k.json',k['haut'],vp*v['fps'])[-1]);ms=s['decalage_ms']
w=json.loads(go('visible.py',n+'_lum.npz',v['fps'],n+'.mid',ms,n+'_v.mid')[-1])
f=json.loads(go('flammes_v2_8.py',n+'_lum.npz',n+'_v.mid',v['fps'],ms,n+'_f.mid',n+'_courts.json')[-1]);go('decale.py',n+'_v.mid',n+'_auto.mid',ms);go('decale.py',n+'_f.mid',n+'_auto_filtre.mid',ms);os.remove(n+'_f.mid');os.remove(n+'_v.mid')
o=go('octave.py',F,n+'.mid')[-1].strip();o=json.loads(o[o.index('{'):]) if '{' in o else dict(correction=None,raison=o)
if not v['fiable']:A.append('vitesse peu fiable')
if v.get('alerte'):A.append(v['alerte'])
if not s.get('fiable'):A.append('contact a verifier')
if o['correction'] not in(0,None,'incertaine'):A.append('OCTAVE : le son indique %+d demi-tons'%o['correction'])
elif not k['complet']:A.append('clavier incomplet, octave '+('confirmee par le son' if o['correction']==0 else 'non verifiee'))
if w['retirees']:A.append('%d notes retirees, clavier absent'%len(w['retirees']))
if w['refus']:A.append('clavier mal reconnu : %d notes hors periode visible, gardees'%w['refus'])
b=[];nm=lambda p:['Do','Do#','Re','Re#','Mi','Fa','Fa#','Sol','Sol#','La','La#','Si'][p%12]+str(p//12-1)
for q in json.load(open(n+'_orphelines.json')):       # temps recales au contact ; barres vues quand le clavier est absent (generique, page de partition) ignorees
    u=[(round(t+ms/1000,2),l) for t,l in q['barres'] if not any(a<=t+ms/1000<=z for a,z in w['absences'])]
    if u:b.append(dict(touche=nm(q['note']),x=q['x'],largeur=q['largeur'],nombre=len(u),passages=1+sum(y[0]-x[0]>=.5 for x,y in zip(u,u[1:])),barres=u))
b.sort(key=lambda q:-q['nombre'])
for q in b:
    if q['passages']>=3:A.append('%s : %d barres vues sans note'%(q['touche'],q['nombre']))
if f['retirer']:A.append('%d fausses noires probables (flammes ou halo)'%f['retirer'])
json.dump(dict(video=F,vitesse=v,clavier=k,fondu=g,fond=d,lecture=c,silences_courts=json.load(open(n+'_courts.json')),contact=s,visible=w,barres_sans_note=b,flammes=f,octave=o,alertes=A,duree_s=round(time.time()-t0)),open(n+'_rapport.json','w'),indent=1)
print(os.path.basename(n),'%.0f s |'%(time.time()-t0),c.split('|')[0],'| vitesse',vp,'| decalage',ms,'ms | octave',o['correction'],'| alertes :',A or 'aucune',flush=True)
