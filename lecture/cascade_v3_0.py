# v3.0.1 (2026-12-24) = v3.0, memes notes : R et P sur disque, lecture interrompue = erreur, mise a l'echelle si la video ne fait pas 1280 px de large
# v3.0 (2026-12-24) = v2.9 + touches noires mal reperees (Fairy Tail : aucune noire lue) :
#   - si la largeur des noires s'appuie sur moins de 60 lignes, elle est cherchee jusqu'a 0,3 touche de la frontiere des blanches (une noire est souvent dessinee decalee)
#   - une noire trop rare pour etre apprise prend le repere de sa propre barre, si celle-ci est stable sur 8 lignes (Take On Me, La#1 et La#2 joues une fois) ; NR_=0 : coupe
#   - MINPITCH=21 : La0, La#0 et Si0 lus aussi, mais seulement si leur repere est appris (les numeros de mesure defilent la) ; elles ne changent rien aux autres touches
#   - <OUT>_orphelines.json : barres nettes qui ne donnent aucune note, groupees par endroit. Ne change jamais les notes.
# v2.9 (2026-12-23) = v2.8 + silence d'UNE ligne : seulement dans les morceaux laisses entiers par la v2.8, si centre et deux bords sont sombres sur cette ligne,
#   si chaque bord est sombre sur au moins 2 lignes de suite autour d'elle (coins arrondis), sans voisine sur les bords ; memes garde-fous que la v2.8 (40 ms, 4 lignes, contraste 45, pas d'etiquettes). UN=0 : v2.8.
# v2.8 (2026-12-23) = v2.7.2 + silences courts : une barre est aussi coupee par un silence de 2 lignes sur la mediane sans lissage vertical (3 lignes lissees avant).
#   un bord recouvert par la barre d'une voisine ne compte pas ; deux morceaux d'au moins 40 ms (PMIN) ; une vraie barre des deux cotes, 45 niveaux au-dessus du silence (CMIN).
#   jamais avec des etiquettes (MOT >= 0,1). La regle ne fait qu'ajouter des coupures. OUT_courts.json : coupes faites, et silences refuses pour le seul contraste. FIN=0 : v2.7.2.
# v2.7.2 (2026-12-23) = v2.7.1 + accord de deux blanches voisines dont une seule a un repere appris (geometrie + coeur plat + bord net, criteres d'Astra)
#   essai : TESTREP=<notes MIDI> remplace un repere appris par celui de la grille ; blocs etudies dans <OUT>_accords.json
# v2.7.1 (2026-12-23) = v2.7 + etiquettes : si un meme dessin se repete au bas des barres (MOT >= 0,1 ; 0,16 et 0,19 avec noms de notes, 0,05 au plus sans),
#   un creux a cote d'une lettre ne coupe la note que s'il revient a 30 % du fond (50 % ailleurs). Sans etiquettes, code identique a la v2.7.
# v2.7 (2026-12-23) = v2.5.3 + DECOR=<sortie de fond.py> : le decor fixe et clair est retire avant l'empilement (Carol of the Bells, fond gris a 56)
#   Sans DECOR, code identique a la v2.5.3.
# v2.5.3 (2026-12-23) = v2.5.2 + touches au bord de l'image. Clavier de 61 touches : le Do2, colle au bord, n'etait jamais lu.
#   Memes MIDI a l'octet pres que la v2.5.2 sur les 9 videos connues.
# v2.5.2 (2026-12-23) = v2.5.1 + trois ajouts :
#  - les reperes ne s'apprennent que sur le corps des barres (centre et largeur stables sur 5 lignes), plus sur les bouts arrondis ni les lettres
#  - deux touches voisines ne peuvent pas etre apprises au meme endroit (moins de la moitie de l'ecart prevu : la moins etayee redevient deduite)
#  - GAIN=<fichier de fondu.py> : images noires avant l'apparition du clavier, puis fondu d'ouverture compense (remplace DEBUT)
# v2.5.1 (2026-12-22) = v2.5 + une regle : a chaque passage, une note (Do, Do#...) qui n'a plus de mesures valables perd son
#   decalage appris et revient a la grille + derive. Cas Starlight (noms ecrits sur les barres, aucun Fa dans le morceau) :
#   le Fa etait appris sur les lettres "F#" et garde ensuite, d'ou un faux Fa sur chaque Fa#.
# v2.5 (2026-12-22) = v2.4 + deux corrections :
#  - grille du clavier numerotee de proche en proche (Doctor Doom : notes un demi-ton trop bas)
#  - largeur mini d'une barre 0,25 touche au lieu de 0,4 (Tanjiro : noires de 8 px confondues avec des blanches)
#  plus : instrument Grand Piano dans le MIDI, et DEBUT=<s> pour ignorer un logo anime. Pas de filtre anti-flammes.
# Cascade v2.4 = v2.3 + reperes appris avec un decalage propre a chaque note (2026-12-22, apres l'echec a l'aveugle sur
#   Solo Leveling : barres centrees sur la partie visible de la touche, Fa -5,7 px, Si +6,5 px). Un decalage par note, commun
#   aux octaves ; une blanche ne peut pas etre centree sur une noire voisine.
# Rappel v2.3 = v2.2 + controle des noires lues en meme temps qu'une blanche voisine (Re#6 fantome d'Avengers, 1:22) :
#   transition : deux blanches qui se suivent expliquent deja la forme -> noire retiree
#   une seule blanche : noire retiree si le bord de la blanche ne bouge pas de son cote, ou s'il s'elargit des deux cotes (halo)
#   la duree seule ne suffit jamais ; tout est liste dans OUT_controle.json (retirees et douteuses gardees)
# Rappel v2.1 : v2 + changements (2026-12-22, apres l'echec sur Avengers 58/89)
#  a. reperes de bords appris du centre vers les cotes en suivant la derive ; touches rares deduites
#  b. plus de filtre de 40 ms : minimum de 4 lignes de barre seulement
#  c. halo : une barre elargie des DEUX cotes autour d'un centre fiable reste une seule note (HALO=0 pour couper).
#     L'accord blanche + noire voisine est teste avant ; le halo ne sert qu'en repli.
#  d. deux blanches voisines jouees ensemble (bord gauche de l'une, bord droit de l'autre) = deux notes
# v2.2 (2026-12-22, apres l'echec a l'aveugle sur GODS 32/53) :
#  f. extinction jugee par rapport au FOND LOCAL de la touche : seuil = B + 0,5 x (P - B) (FOND=0 pour couper)
#  g. deux touches proches soudees par le halo (vide <= 10 px entre leurs reperes) = deux notes
#  h. barre sombre sans halo : plus etroite que le repere des DEUX cotes, centre bon a 1,5 px = meme touche (dernier repli)
#  i. contraste minimal : pic >= 1,7 x fond de la ligne (une brume n'est pas une barre)
#  j. lecture des le debut de la video (la v1 et la v2 perdaient environ 2,5 s) ; accords : touches vraiment apprises seulement
#  e. largeurs typiques apprises d'apres la position des barres (GODS : halo permanent, noires 23 px, blanches 32)
# Decoupage par les BORDS des barres :
#  1. hauteur = touche dont les deux bords de reference collent aux bords exterieurs mesures
#  2. un bord de blanche + un bord de noire voisine = les deux notes
#  3. un creux interne ne cree ni ne coupe jamais une note
#  4. repetition = toute la largeur s'eteint (gauche, centre, droite)
# Variables : F, FPS, VP (px/image), KEYS (json de casc.keygrid), OUT (prefixe), CACHE (piano roll, facultatif)
import os, sys, json, struct, subprocess, collections, tempfile, shutil
import numpy as np
import casc
from video import travail, fini
F = os.environ['F']; FPS = casc.FPS; STEP = casc.STEP; YB = casc.YBOT; W = casc.W; v = casc.VP * FPS
OUT = os.environ['OUT']; CACHE = os.environ.get('CACHE', ''); BAND = 300
TOL = float(os.environ.get('TOL', '3')); HALO = os.environ.get('HALO', '1') == '1'; MINL = int(os.environ.get('MINL', '4')); FLOOR = 45.
N = casc.N; nm = lambda p: N[p % 12] + str(p // 12 - 1); BL = {1, 3, 6, 8, 10}

GAIN = json.load(open(os.environ['GAIN'])) if os.environ.get('GAIN') else None      # fondu d'ouverture : image du clavier visible, luminosite par image
DEC = np.load(os.environ['DECOR'])['B'][:casc.YBOT] if os.environ.get('DECOR') else None        # v2.7 : decor fixe et clair, mesure par fond.py
DK = None if DEC is None else 255 / np.maximum(60, 249 - DEC)
def image(i, f):
    if GAIN is not None:
        if i < GAIN['a']: return np.zeros_like(f)
        g = GAIN['g'][i] if i < len(GAIN['g']) else 1.
        if g <= .97: f = np.clip(f / max(g, .12), 0, 255).astype(np.uint8)
    return f if DEC is None else np.clip((f - DEC - 6) * DK, 0, 255).astype(np.uint8)
DEBUT = float(os.environ.get('DEBUT', '0'))             # secondes : ignore les notes avant (logo anime du debut)

def grille():                       # casc.keygrid, mais les blanches sont numerotees de proche en proche : l'arrondi ne s'accumule plus
    F, W, H, KEYS, st = casc.F, casc.W, casc.H, casc.KEYS, casc.st
    if os.path.exists(KEYS): return json.load(open(KEYS))
    # meme detection que bars9g : creux entre blanches sur la ligne YW, noires sur YB
    def med(y):
        vf = 'fps=0.33,format=gray,crop=%d:2:0:%d' % (W, int(y * H))
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '2', '-t', '120', '-i', F, '-vf', vf, '-f', 'rawvideo', '-'],
                           capture_output=True).stdout
        a = np.frombuffer(p[:len(p) // (2 * W) * 2 * W], dtype=np.uint8).reshape(-1, 2, W)[:, 0, :]
        return np.median(a, axis=0).tolist()
    mb = med(float(os.environ['YB'])); mw = med(float(os.environ['YW']))
    dips = [x for x in range(2, W - 2) if mw[x] <= min(mw[x - 2:x + 3]) and mw[x] < 0.8 * max(mw[max(0, x - 12):x + 13])]
    d2 = []
    for x in dips:
        if not d2 or x - d2[-1] > 6: d2.append(x)
    ww = st.median([q - p for p, q in zip(d2, d2[1:])])
    ks = [0]; bons = [d2[0]]
    for q_ in d2[1:]:
        r_ = round((q_ - bons[-1]) / ww)
        if r_ >= 1: ks.append(ks[-1] + r_); bons.append(q_)
    d2 = bons; n = len(ks); mk = sum(ks) / n; md = sum(d2) / n
    w = sum((k - mk) * (d - md) for k, d in zip(ks, d2)) / sum((k - mk) ** 2 for k in ks); x0 = md - w * mk
    while x0 - w >= -0.3 * w: x0 -= w
    white = []; i = 0
    while x0 + (i + 1) * w <= W + 0.3 * w: white.append((x0 + i * w, x0 + (i + 1) * w)); i += 1
    def dark(x):
        a = max(0, int(x - w * 0.25)); b = min(W, int(x + w * 0.25)); return sum(mb[a:b]) / max(1, b - a)
    v = [dark(white[i][1]) for i in range(len(white) - 1)]; best = None
    for p in range(7):
        pb = [v[i] for i in range(len(v)) if (i + p) % 7 in (0, 1, 3, 4, 5)]
        pn = [v[i] for i in range(len(v)) if (i + p) % 7 not in (0, 1, 3, 4, 5)]
        sc = st.mean(pn) - st.mean(pb)
        if best is None or sc > best[0]: best = (sc, p)
    p = best[1]; keys = []
    for i, (a_, b_) in enumerate(white):
        keys.append(['w', (a_ + b_) / 2, (i + p) % 7])
        if i < len(white) - 1 and (i + p) % 7 in (0, 1, 3, 4, 5): keys.append(['b', b_, -1])
    c0 = next(i for i, k in enumerate(keys) if k[2] == 0)
    cs = [i for i in range(len(keys)) if keys[i][2] == 0]
    ci = min(cs, key=lambda i: abs(keys[i][1] - W / 2)); off = 60 - (ci - c0)
    out = {'ww': w, 'keys': [[k[0], k[1], i - c0 + off] for i, k in enumerate(keys)]}
    json.dump(out, open(KEYS, 'w')); return out

def disque(t, forme=None):          # grand tableau sur disque plutot qu'en memoire (fichier sans nom, efface tout seul) : memes valeurs, mais le systeme peut liberer la memoire
    f = tempfile.TemporaryFile(dir=os.path.dirname(os.path.abspath(OUT)))
    return f if forme is None else np.asarray(np.memmap(f, t, 'w+', shape=forme))
def roll():
    if CACHE and os.path.exists(CACHE): z = np.load(CACHE); return z['r'], z['t']
    half = YB / v + .15; D = BAND / v; y0 = (YB - BAND) // 2
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', F], capture_output=True, text=True).stdout)
    besoin = 3 * W * v * dur; libre_ = shutil.disk_usage(os.path.dirname(os.path.abspath(OUT))).free          # R : 1 octet par pixel, P : 2
    if libre_ < besoin + 2e8: sys.exit('disque trop plein : %d Mo libres, %d Mo necessaires' % (libre_ / 1e6, (besoin + 2e8) / 1e6))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', F, '-vf', 'select=not(mod(n\\,%d)),%sformat=gray,crop=%d:%d:0:0' % (STEP, travail(F)[1], W, YB),
                          '-vsync', '0', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    buf = collections.deque(); n = 0; T = -(YB - y0 - BAND + 1) / v; R = disque(np.uint8); tm = []
    while T + half < dur:
        while not buf or buf[-1][0] < T + half:
            b = p.stdout.read(YB * W)
            if len(b) < YB * W: fini(p, 'cascade'); break       # plus rien a lire : fin de la video, ou ffmpeg arrete en route
            buf.append((n * STEP / FPS, image(n * STEP, np.frombuffer(b, np.uint8).reshape(YB, W)))); n += 1
        while buf and buf[0][0] < T - half: buf.popleft()
        if len(buf) < 10: break
        for y in range(y0 + BAND - 1, y0 - 1, -1):
            l = []
            for t, f in buf:
                s = y + v * (t - T)
                if 0 <= s <= YB - 1: a = int(s); g = s - a; l.append(f[a] * (1 - g) + f[min(a + 1, YB - 1)] * g)
            R.write((np.median(np.array(l, np.float32), axis=0).clip(0, 255).astype(np.uint8) if len(l) >= 8 else np.zeros(W, np.uint8)).tobytes()); tm.append(T + (YB - y) / v)
        T += D
    p.kill(); R.flush(); R = np.asarray(np.memmap(R, np.uint8, 'r', shape=(len(tm), W))); tm = np.array(tm)
    if CACHE: np.savez(CACHE, r=R, t=tm)
    return R, tm

R, tm = roll(); NR = len(R)
k3 = np.ones(3, np.float32) / 3
P = disque(np.float16, R.shape)                       # lissage 3 px x 3 lignes, par blocs (memoire)
for a_ in range(0, NR, 2000):
    i0, i1 = max(0, a_ - 1), min(NR, a_ + 2001); q = R[i0:i1].astype(np.float32)
    q = (np.pad(q, ((0, 0), (1, 0)))[:, :-1] + q + np.pad(q, ((0, 0), (0, 1)))[:, 1:]) / 3
    u = (q + np.vstack([q[:1], q[:-1]]) + np.vstack([q[1:], q[-1:]])) / 3
    P[a_:min(NR, a_ + 2000)] = u[a_ - i0:a_ - i0 + min(NR, a_ + 2000) - a_]      # R (mediane brute, sans lissage vertical) sert plus bas aux silences de 2 lignes

def blobs(p):                       # bords exterieurs a mi-hauteur ; creux internes <= 7 px ignores
    out = []; e = np.flatnonzero(np.diff(np.concatenate([[0], (p >= FLOOR).astype(np.int8), [0]])))
    for a, b in zip(e[::2], e[1::2]):
        if b - a < 6: continue
        if p[a:b].max() < 1.7 * np.percentile(p[max(0, a - 60):b + 60], 20): continue
        h = max(FLOOR, np.sort(p[a:b])[-max(3, (b - a) // 4)] * .5); s = np.flatnonzero(p[a:b] >= h) + a
        for q in np.split(s, np.flatnonzero(np.diff(s) > 7) + 1):
            l, r = q[0], q[-1]
            if r - l < 4: continue                          # v2.5.3 : une barre collee au bord de l'image compte, son bord est celui de l'image
            out.append((l - (p[l] - h) / max(1e-3, p[l] - p[l - 1]) if l else 0., r + (p[r] - h) / max(1e-3, p[r] - p[r + 1]) if r < W - 1 else W - 1.))
    return out
rows = [blobs(p.astype(np.float32)) for p in P]
B = np.array([x for r in rows for x in r]); w = B[:, 1] - B[:, 0]; c = B.mean(1)
# --- bords de reference de chaque touche, appris sur le morceau
kg = grille(); ref = {}; ww = kg['ww']; learned = set()
def typ(kind):                      # largeur typique par type de touche, d'apres la POSITION (zone centrale, grille fiable)
    cx = np.array([k[1] for k in kg['keys']]); ty = np.array([k[0] for k in kg['keys']]); j = np.abs(c[:, None] - cx[None, :]).argmin(1)
    m = (ty[j] == kind) & (abs(c - W / 2) < 300) & (w > .25 * ww) & (w < 1.5 * ww) & (abs(c - cx[j]) < 5)
    h, e = np.histogram(w[m], bins=np.arange(.25 * ww, 1.5 * ww + .5, .5)); s = np.convolve(h, np.ones(5), 'same'); return float(e[s.argmax()] + .25), int(s.max())
(mw, sw_), (mb, sb_) = typ('w'), typ('b')
def corps():                        # vrai si la barre garde le meme centre et la meme largeur (1 px pres) sur 5 lignes de suite
    out = []; Z = [[((a + b) / 2, b - a) for a, b in r] for r in rows]; n = len(Z)
    for i, z in enumerate(Z):
        for x, l in z: out.append(2 <= i < n - 2 and all(any(abs(x - u) < 1 and abs(l - k) < 1 for u, k in Z[i + d]) for d in (-2, -1, 1, 2)))
    return np.array(out, bool)
CO_ = corps(); print('corps de barre %d / %d' % (CO_.sum(), len(CO_)))
def large():                       # v3.0 : largeur des noires, corps de barre seulement, jusqu'a 0,3 touche de la frontiere de deux blanches, partout dans l'image
    cx = np.array([k[1] for k in kg['keys'] if k[0] == 'b']); d = np.abs(c[:, None] - cx[None, :]).min(1); m = CO_ & (d < .3 * ww) & (w > .25 * ww) & (w < .85 * mw)
    h, e = np.histogram(w[m], bins=np.arange(.25 * ww, 1.5 * ww + .5, .5)); s = np.convolve(h, np.ones(5), 'same'); return float(e[s.argmax()] + .25), int(s.max())
SMIN = int(os.environ.get('SMIN', '60')); lb_, slb_ = large()
print('largeur des noires %.2f (%d lignes), recherche large %.2f (%d lignes)' % (mb, sb_, lb_, slb_))
if sb_ < SMIN <= slb_: print('largeur des noires : %.2f mal etayee, remplacee par %.2f' % (mb, lb_)); mb = lb_
cw, cb = c[(abs(w - mw) < 2.5) & CO_], c[(abs(w - mb) < 2.5) & CO_]
K = [(ty, cx, pm) for ty, cx, pm in kg['keys'] if pm >= casc.MINPITCH]
coef = np.zeros(1); mid = W / 2; co = {pc: 0. for pc in range(12)}
derive = lambda x: np.polyval(coef, (x - mid) / mid)
# reperes : derive lisse de la grille + decalage propre a chaque note (Do, Do#...), commun aux octaves ; du centre vers les cotes
for reach, deg, tol in ((300, 0, 10), (300, 1, 6), (400, 2, 5), (500, 3, 5), (640, 3, 5), (640, 3, 5), (640, 3, 5)):
    X, Y, G, C = [], [], [], []
    for ty, cx, pm in K:
        if abs(cx - mid) >= reach or pm < 24: continue
        e = cw if ty == 'w' else cb; m = abs(e - (cx + derive(cx) + co[pm % 12])) < tol
        if ty == 'w':                       # une barre centree sur une noire voisine est une noire elargie par le halo, pas une blanche
            for t2, c2, p2 in K:
                if t2 == 'b' and abs(p2 - pm) == 1: m &= abs(e - (c2 + derive(c2) + co[p2 % 12])) > 5
        if m.sum() >= 8: X.append((cx - mid) / mid); Y.append(float(np.median(e[m])) - cx); G.append(min(m.sum(), 200) ** .5); C.append(pm % 12)
    X, Y, G, C = map(np.array, (X, Y, G, C))
    for pc in set(range(12)) - set(C.tolist()): co[pc] = 0.       # plus de mesures valables : retour a la grille (v2.5.1)
    for _ in range(6):
        for pc in set(C.tolist()): co[pc] = float(np.average((Y - np.polyval(coef, X))[C == pc], weights=G[C == pc]))
        if len(X) > deg + 3: coef = np.polyfit(X, Y - np.array([co[q] for q in C]), deg, w=G)
sup_ = {}; ded_ = {}; cen_ = {}; LI_ = np.repeat(np.arange(len(rows)), [len(r) for r in rows])
for ty, cx, pm in K:
    x = cx + derive(cx) + co[pm % 12]; width = mw if ty == 'w' else mb; e = cw if ty == 'w' else cb
    if x < width / 2 - 3 or x > W - width / 2 + 3: continue     # v2.5.3 : la touche du bord est lue si sa barre tient dans l'image
    m = (abs(w - width) < 2.5) & (abs(c - x) < 3.5); mc = m & CO_
    sup_[pm] = (int(mc.sum()), int(m.sum())); m = mc if mc.sum() >= 8 else m; ded_[pm] = (x - width / 2, x + width / 2); cen_[pm] = cx
    if m.sum() >= 8: ref[pm] = (float(np.median(B[m, 0])), float(np.median(B[m, 1]))); learned.add(pm)
    else: ref[pm] = (x - width / 2, x + width / 2)
ref = {p: (max(0., a), min(W - 1., b)) for p, (a, b) in ref.items()}
for p in [p for p in ref if p < 24]:
    print('grave', nm(p), 'appris' if p in learned else 'deduit', sup_[p])
    if p not in learned: del ref[p]
if os.environ.get('NR_', '1') == '1':
    for p in sorted(ref):
        if p % 12 not in BL or p in learned: continue
        x_ = cen_[p] + float(derive(cen_[p])); m = np.flatnonzero((abs(w - mb) < 2) & (abs(c - x_) < .3 * ww)); best = None
        for g in np.split(m, np.flatnonzero((np.diff(LI_[m]) > 1) | (abs(np.diff(c[m])) > .6)) + 1):      # une seule barre : lignes qui se suivent, meme centre
            if len(g) >= 8 and np.ptp(c[g]) < 1.5 and (best is None or len(g) > len(best)): best = g
        if best is not None: k = (float(np.median(B[best, 0])), float(np.median(B[best, 1]))); print('noire rare', nm(p), np.round(ref[p], 1), '->', np.round(k, 1), len(best), 'lignes'); ref[p] = k
# v2.5.2 : deux touches voisines ne peuvent pas etre apprises au meme endroit. Ecart appris < moitie de l'ecart prevu par la grille :
#   la moins etayee redevient deduite. Cas Flower : La#4 appris sur les bouts arrondis des Si4.
for p in sorted(ref):
    q = p + 1
    if p in learned and q in learned and sum(ref[q]) / 2 - sum(ref[p]) / 2 < .5 * (cen_[q] - cen_[p]):
        r_ = p if sup_[p] < sup_[q] else q; learned.discard(r_); ref[r_] = ded_[r_]; print('repere rejete', nm(r_), sup_[r_], 'contre', sup_[p + q - r_], '(lignes de corps, lignes)')
for p in [int(x) for x in os.environ.get('TESTREP', '').split(',') if x]: print('test : repere', nm(p), np.round(ref[p], 1), '->', np.round(ded_[p], 1)); ref[p] = ded_[p]; learned.discard(p)     # essai : repere appris remplace par la grille
shapes = [((p,), a, b) for p, (a, b) in ref.items()]
for p in ref:
    for q in (p - 1, p + 1):
        if p % 12 not in BL and q in ref and q % 12 in BL: shapes.append(((p, q), min(ref[p][0], ref[q][0]), max(ref[p][1], ref[q][1])))
WH = [p for p in sorted(ref) if p % 12 not in BL]
shapes += [((p, q), ref[p][0], ref[q][1]) for p, q in zip(WH, WH[1:]) if q - p <= 2]
have = {tuple(sorted(x[0])) for x in shapes}
shapes += [((p, q), ref[p][0], ref[q][1]) for p in ref for q in range(p + 2, p + 5)
           if q in ref and (p, q) not in have and 0 < ref[q][0] - ref[p][1] <= 10]
shapes = [x for x in shapes if len(x[0]) == 1 or all(p in learned for p in x[0])]
SL = np.array([s[1] for s in shapes]); SR = np.array([s[2] for s in shapes]); pen = np.array([0. if len(s[0]) == 1 else 1. for s in shapes])
HS = [x for x in shapes if all(p in learned for p in x[0]) and (len(x[0]) == 1 or not any(p % 12 in BL for p in x[0]))]
HC = np.array([(x[1] + x[2]) / 2 for x in HS]); HW = np.array([x[2] - x[1] for x in HS])
def halo(l, r):                     # centre a 1 px pres, debord des deux cotes, 6 px au plus ; reperes appris seulement
    g = (r - l - HW) / 2; e = abs(HC - (l + r) / 2) + g / 10; e[(abs(HC - (l + r) / 2) > 1.) | (g <= 0) | (g > 6)] = 99
    j = int(e.argmin()); return HS[j][0] if e[j] < 99 else None
nh = [0, 0, 0]
UC = np.array([(ref[p][0] + ref[p][1]) / 2 for p in sorted(learned)]); UW = np.array([ref[p][1] - ref[p][0] for p in sorted(learned)]); UP = sorted(learned)
def etroite(l, r):
    j = int(abs(UC - (l + r) / 2).argmin()); return (UP[j],) if abs(UC[j] - (l + r) / 2) <= 1.5 and .45 * UW[j] <= r - l < UW[j] else None
def explain(l, r, strict=False):
    dl, dr = abs(SL - l), abs(SR - r); e = dl + dr + pen; e[(dl > TOL) | (dr > TOL)] = 99
    j = int(e.argmin()); s = shapes[j][0] if e[j] < 99 else None
    if not HALO or strict or (s and (len(s) == 1 or max(dl[j], dr[j]) <= 1.5)): return s     # accord net : prioritaire
    h = halo(l, r)
    if h: nh[1 if s else 0] += 1
    if h or s: return h or s
    h = etroite(l, r); nh[2] += h is not None
    return h
# --- v2.7.2 : accord de deux blanches voisines dont une seule est apprise (Carol, Fa3 jamais joue seul). Criteres d'Astra
DW = []
for p, q in zip(WH, WH[1:]):
    if q - p <= 2 and (p in learned) != (q in learned):
        lw = [ref[x][1] - ref[x][0] for x in sorted(learned, key=lambda x: abs(x - p)) if x % 12 not in BL][:5]
        if lw: DW.append((p, q, ref[p][0], ref[q][1], (ref[q][0] + ref[q][1] - ref[p][0] - ref[p][1]) / 2 + float(np.median(lw))))
def paire(i, l, r):                 # geometrie : les deux bords exterieurs, puis la largeur totale ; profil : coeur plat et bord net sur la moitie externe de la touche deduite
    for p, q, a, b, lg in DW:
        if abs(l - a) > TOL or abs(r - b) > TOL or abs(r - l - lg) > TOL: continue
        g = P[i, int(round(l)):int(round(r)) + 1].astype(np.float32); n = len(g) // 2; dg = p not in learned
        if not dg: g = g[::-1]
        x = int(round(l)) - 3 if dg else int(round(r)) + 3; dehors = float(P[i, x]) if 0 <= x < W else 0.
        co_ = g[3:3 + n // 2]; ni = float(np.median(g[n + 4:-4])); m = float(np.median(co_)); k = max(2, len(co_) // 3)
        return p, q, bool(co_.min() >= .75 * ni and abs(co_[:k].mean() - co_[-k:].mean()) <= .15 * ni and dehors <= .35 * m)
    return None
cand = {}
# --- lecture ligne par ligne
on = {p: np.zeros(NR, bool) for p in ref}; un = {p: np.zeros(NR, bool) for p in ref}; unk = 0; REJ = []
for i, bl in enumerate(rows):
    j = 0; ok = [explain(*b) for b in bl]
    while j < len(bl):
        if ok[j] is None and j + 1 < len(bl):              # deux fragments d'une meme blanche (creux large)
            s = explain(bl[j][0], bl[j + 1][1], True)
            if s and len(s) == 1 and s[0] % 12 not in BL: on[s[0]][i] = True; j += 2; continue
        if ok[j] is None:
            unk += 1; REJ.append((i,) + tuple(bl[j])); d_ = paire(i, *bl[j]) if DW else None
            if d_: cand.setdefault(d_[:2], []).append((i, d_[2]))
        else:
            for p in ok[j]:
                on[p][i] = True
                if len(ok[j]) == 2: un[p][i] = True
        j += 1
journal = []
for (p, q), L in sorted(cand.items()):                              # 10 lignes de suite au moins, profil bon sur 70 % : accord ; sinon le rejet reste, et il est note
    k = np.array([x[0] for x in L]); bon = np.array([x[1] for x in L])
    for s_ in np.split(np.arange(len(k)), np.flatnonzero(np.diff(k) > 3) + 1):
        if len(s_) < 10: continue
        ok_ = bon[s_].mean() >= .7; journal.append(dict(t=round(float(tm[k[s_[0]]]), 3), accord=nm(p) + '+' + nm(q), deduite=nm(p if p not in learned else q), lignes=len(s_), profil=round(float(bon[s_].mean()), 2), garde=bool(ok_)))
        if ok_:
            for x in (p, q): on[x][k[s_]] = True; un[x][k[s_]] = True
            unk -= len(s_)
if DW: print('accords avec une touche deduite : %d gardes, %d ambigus' % (sum(x['garde'] for x in journal), sum(not x['garde'] for x in journal)), journal[:12])
if journal and OUT: json.dump(journal, open(OUT + '_accords.json', 'w'), indent=1)
# --- niveaux gauche / centre / droite par touche
def zonesb(p):                      # memes zones sur la mediane brute, pour les silences courts seulement
    a, b = ref[p]; a, b = int(round(a)), int(round(b)); m = (a + b) // 2
    return np.stack([R[:, a:a + 4].mean(1), R[:, m - 3:m + 4].mean(1), R[:, b - 3:b + 1].mean(1)]).astype(np.float32)
def zones(p):
    a, b = ref[p]; a, b = int(round(a)), int(round(b)); m = (a + b) // 2
    return np.stack([P[:, a:a + 4].mean(1), P[:, m - 3:m + 4].mean(1), P[:, b - 3:b + 1].mean(1)])
def runs(x):
    e = np.flatnonzero(np.diff(np.concatenate([[0], x.astype(np.int8), [0]]))); return [list(q) for q in zip(e[::2], e[1::2])]
def lettre(p, i, j, pl):              # v2.7 : une lettre plus claire que la barre, a 14 lignes au plus : le creux i-j peut etre le contour d'une etiquette
    if MOT < .1: return False
    a, b = int(round(ref[p][0])), int(round(ref[p][1])) + 1
    return (P[max(0, i - 14):min(NR, j + 14), a:b].max(1) > pl.max() + LET).sum() >= 4
def motif(p):                       # nettete du dessin commun au bas des barres d'une touche : moyenne des barres alignees, sans les profils de ligne et de colonne
    a, b = int(round(ref[p][0])) + 2, int(round(ref[p][1])) - 1; L = []
    for r in runs(on[p]):
        if L and r[0] - L[-1][1] <= 8: L[-1][1] = r[1]
        else: L.append(list(r))
    L = [i for i, j in L if j - i >= 60 and i > 8 and i + 40 < NR][:40]
    if len(L) < 4: return None
    q = np.stack([P[i - 6:i + 36, a:b].astype(np.float32) for i in L]); q /= np.maximum(1, np.median(q[:, 20:], axis=(1, 2)))[:, None, None]
    cz = lambda u: u - u.mean(-1, keepdims=True) - u.mean(-2, keepdims=True) + u.mean((-1, -2), keepdims=True)
    M = q[0, 6:36]
    for tour in range(2):
        S = []
        for u in q: v_ = [u[d:d + 30] for d in range(13)]; S.append(v_[int(np.argmax([(cz(w_) * cz(M)).sum() / max(1e-6, np.sqrt((cz(w_) ** 2).sum())) for w_ in v_]))])
        M = np.mean(S, 0)
    return float(cz(M).std())
MO = [x for x in (motif(p) for p in sorted(learned)) if x is not None]; MOT = float(np.median(MO)) if MO else 0.; print('dessin repete sur les barres : %.3f (%d touches)' % (MOT, len(MO)))
LET = float(os.environ.get('LET', '20')); SIL = float(os.environ.get('SIL', '.3'))         # silence pres d'une etiquette : retour a 30 % au lieu de 50 %
FIN = os.environ.get('FIN', '1') == '1'; PMIN = float(os.environ.get('PMIN', '.04')); COURT = []; FAIB = []; REF1 = []; UN = os.environ.get('UN', '1') == '1'; CMIN = float(os.environ.get('CMIN', '45'))
notes = []; stat = collections.Counter(); trace = []; FOND = os.environ.get('FOND', '1') == '1'
BI = np.repeat(np.arange(NR), [len(r) for r in rows]); RAY = int(2 * v)       # fond cherche a +/- 2 s
def libre(p):                       # lignes ou aucune barre ne touche la largeur de la touche
    z = np.ones(NR, bool); z[BI[(B[:, 0] < ref[p][1] + 2) & (B[:, 1] > ref[p][0] - 2)]] = False; return z
for p in sorted(ref):
    Z = zones(p).astype(np.float32); L = [r for r in runs(on[p])]; fr = libre(p); gen = np.median(Z[:, fr], 1) if fr.sum() > 20 else np.percentile(Z, 10, axis=1)
    def fond(i, j, ex=None):        # fond median des lignes libres proches, SANS le creux examine
        if not FOND: return np.zeros(3, np.float32)
        k0, k1 = max(0, i - RAY), min(NR, j + RAY); m = fr[k0:k1].copy()
        if ex: m[max(0, ex[0] - k0):max(0, ex[1] - k0)] = False
        return np.median(Z[:, k0:k1][:, m], 1) if m.sum() >= 20 else gen
    if not L: continue
    nb = np.zeros(NR, bool)                                # ligne expliquee par une voisine seule qui recouvre la touche
    for q in (p - 1, p + 1):
        if q in ref and min(ref[p][1], ref[q][1]) - max(ref[p][0], ref[q][0]) > 5: nb |= on[q] & ~on[p]
    cv = np.zeros((3, NR), bool)                           # bord recouvert par la barre d'une voisine lue sur cette ligne : il ne dit rien du silence de la touche
    for q in range(p - 2, p + 3):
        if q != p and q in ref:
            if ref[q][0] < ref[p][0] and ref[q][1] > ref[p][0] + 1: cv[0] |= on[q]
            if ref[q][1] > ref[p][1] and ref[q][0] < ref[p][1] - 1: cv[2] |= on[q]
    cv[:, cv[0] & cv[2]] = False                           # deux bords recouverts : pas de conclusion
    Zb = zonesb(p) if FIN and MOT < .1 else None           # jamais avec des etiquettes : leur contour imite un silence court
    M = [L[0]]
    for a, b in L[1:]:
        pa, pb = M[-1]; g = slice(pb, a); hole = False
        pl = np.minimum(np.median(Z[:, max(pa, pb - 30):pb], 1), np.median(Z[:, a:min(b, a + 30)], 1))
        f0 = fond(pb, a, (pb, a)); f0 = np.minimum(f0, pl); dark = (Z[:, g] < (f0 + .5 * (pl - f0))[:, None]).all(0)
        if dark.sum() >= 3 and lettre(p, pb, a, pl): dark = (Z[:, g] < (f0 + SIL * (pl - f0))[:, None]).all(0); stat['pres etiquette'] += 1; SEUIL = 2
        else: SEUIL = 3
        if a - pb > 60 or dark.sum() >= SEUIL or nb[g].sum() >= max(3, .5 * (a - pb)): hole = True
        if hole: M.append([a, b])
        else: M[-1][1] = b; stat['recolle'] += 1
    for a, b in M:
        if b - a < MINL: continue
        # coupe / rognage la ou toute la largeur est sous la moitie du niveau local
        z = Z[:, a:b]; n = b - a; good = np.ones(n, bool); f1 = fond(a, b); sombre = np.zeros(n, bool); cote = np.zeros((2, n), bool)
        for i in range(n):
            u = z[:, max(0, i - 40):i + 41]; pl = np.percentile(u, 75, axis=1)
            f2 = np.minimum(f1, pl)
            if Zb is not None: cote[:, i] = (Zb[:, a + i] < f2 + .5 * (pl - f2))[[0, 2]]; sombre[i] = ((Zb[:, a + i] < f2 + .5 * (pl - f2)) | cv[:, a + i]).all()
            good[i] = not (z[:, i] < f2 + .5 * (pl - f2)).all()
            if not good[i] and lettre(p, a + i, a + i + 1, pl): good[i] = not (z[:, i] < f2 + SIL * (pl - f2)).all()
        rr = [r for r in runs(good)]; mm = []
        for r in rr:
            if mm and r[0] - mm[-1][1] < 3: mm[-1][1] = r[1]
            else: mm.append(r)
        if Zb is not None:                                 # v2.8 : silence de 2 lignes au moins sur la mediane brute, entre deux morceaux d'au moins PMIN secondes
            nn = []
            for s, e in mm:
                k0 = s
                for i, j in runs(sombre[s:e]):
                    i += s; j += s
                    if j - i < 2 or min(i - k0, e - j) < max(MINL, PMIN * v): continue
                    vis = cv[:, a + i:a + j].mean(1) < .5; bas = Zb[:, a + i:a + j].min(1)           # une vraie barre des deux cotes : assez plus claire que le silence, sur les zones visibles
                    ct = min(float((np.median(Zb[:, a + max(k0, i - 10):a + i - 2], 1) - bas)[vis].min()), float((np.median(Zb[:, a + j + 2:a + min(e, j + 10)], 1) - bas)[vis].min()))
                    if ct < CMIN: stat['silence sans barre nette'] += 1; FAIB.append((round(float(tm[a + i]), 3), p, round(ct))); continue
                    nn.append([k0, i]); k0 = j; stat['silence court'] += 1; COURT.append((round(float(tm[a + i]), 3), int(j - i), p, [round(float(x)) for x in Zb[:, a + i:a + j].min(1)], [round(float(x)) for x in cv[:, a + i:a + j].mean(1)], round(ct)))
                nn.append([k0, e])
            mm = nn
            if UN:
                nn = []
                for s, e in mm:
                    k0 = s
                    for i, j in runs(sombre[s:e]):
                        i += s; j += s
                        if j - i != 1 or min(i - k0, e - j) < max(MINL, PMIN * v) or cv[:, a + i].any(): continue
                        if not all(c_[max(s, i - 1):i + 2].sum() >= 2 for c_ in cote): REF1.append((round(float(tm[a + i]), 3), p, 'bords')); continue
                        bas = Zb[:, a + i]; ct = min(float((np.median(Zb[:, a + max(k0, i - 10):a + i - 2], 1) - bas).min()), float((np.median(Zb[:, a + j + 2:a + min(e, j + 10)], 1) - bas).min()))
                        if ct < CMIN: FAIB.append((round(float(tm[a + i]), 3), p, round(ct))); continue
                        nn.append([k0, i]); k0 = j; stat['silence d une ligne'] += 1; COURT.append((round(float(tm[a + i]), 3), 1, p, [round(float(x)) for x in bas], [0, 0, 0], round(ct)))
                    nn.append([k0, e])
                mm = nn
        stat['coupe'] += max(0, len(mm) - 1)
        for s, e in mm:
            cov = on[p][a + s:a + e].mean()
            trace.append((round(float(tm[a + s]), 3), int(e - s), p, round(float(cov), 2)))
            if e - s < MINL: stat['moins de 4 lignes'] += 1; continue
            if cov < .4: stat['mal couvert'] += 1; continue
            notes.append((round(float(tm[a + s]), 3), round((e - s) / v, 3), p, round(float(un[p][a + s:a + e].mean()), 2)))
notes.sort()
def lignes(t0, t1): return range(int(np.searchsorted(tm, t0)), max(int(np.searchsorted(tm, t0)) + 1, int(np.searchsorted(tm, t1))))
def bords(rg, x):                    # bords exterieurs (mediane) de la barre qui contient x
    e = [b for i in rg for b in rows[i] if b[0] < x < b[1]]
    return np.median(np.array(e), axis=0) if len(e) >= 2 else None
ctrl = []; garde = []
for n in notes:
    t0, d, p = n[0], float(n[1]), n[2]; t1 = t0 + d; verdict = None
    if p % 12 in BL:
        V = [m for m in notes if abs(m[2] - p) == 1 and m[2] % 12 not in BL and m[0] < t1 + .03 and m[0] + m[1] > t0 - .03]
        S = [m for m in V if min(t1, m[0] + m[1]) - max(t0, m[0]) > .2 * d]
        if S:
            duo = [(a, b) for a in V for b in V if a[2] != b[2] and a[0] < b[0] and a[0] + a[1] < b[0] + b[1]
                   and t0 >= b[0] - .03 and t1 <= a[0] + a[1] + .06]
            y = max(S, key=lambda m: m[1]); q = y[2]; cote = 1 if p > q else 0; sg = 1 if cote else -1
            att = sg * (ref[p][cote] - ref[q][cote]); x = (ref[q][0] + ref[q][1]) / 2; info = dict(attendu=round(float(att), 1))
            if duo: verdict = 'retiree : transition entre deux blanches'
            else:
                pend = bords(lignes(t0, t1), x); tous = lignes(y[0] + .012, y[0] + float(y[1]) - .012); dans = set(lignes(t0 - .012, t1 + .012))
                hors = [i for i in tous if i not in dans and abs(i - (lignes(t0, t1)[0])) < 90]; seul = bords(hors, x)
                if pend is not None and seul is not None and len(hors) >= 4:
                    a_ = sg * (pend[cote] - seul[cote]); o_ = -sg * (pend[1 - cote] - seul[1 - cote]); info.update(bouge=round(float(a_), 1), oppose=round(float(o_), 1))
                    if a_ < .5 * att: verdict = 'retiree : bord de la blanche immobile'
                    elif o_ > .5 * a_: verdict = 'retiree : elargissement des deux cotes (halo)'
                    else: verdict = 'gardee : bord propre visible' if d >= .06 and att >= 5 else 'douteuse, gardee'
                else: verdict = 'gardee : bords des deux touches' if att >= 5 and d >= .06 else 'douteuse, gardee : pas de reference locale'
            ctrl.append(dict(t=t0, ms=round(1000 * d), noire=nm(p), avec=[nm(m[2]) for m in V], verdict=verdict, **info))
    if not (verdict and verdict.startswith('retiree')): garde.append(n)
notes = [n for n in garde if n[0] >= DEBUT]; json.dump(ctrl, open(OUT + '_controle.json', 'w'), ensure_ascii=False)
print('controle des noires :', collections.Counter(x['verdict'] for x in ctrl))
def orphelines():                    # v3.0 : barres nettes (centre et largeur stables, 40 ms et 8 lignes au moins) qui ne donnent aucune note
    T_ = []; ouv = []
    for i, l, r in REJ:
        c_, w_ = (l + r) / 2, r - l; ouv = [q for q in ouv if i - q[-1][0] <= 2]
        q = min((q for q in ouv if q[-1][0] < i and abs(q[-1][1] - c_) < 1 and abs(q[-1][2] - w_) < 1.5), key=lambda q: abs(q[-1][1] - c_), default=None)
        if q is None: q = []; ouv.append(q); T_.append(q)
        q.append((i, c_, w_))
    X_ = []
    for q in T_:
        if len(q) < max(8, PMIN * v): continue
        x, l = float(np.median([a[1] for a in q])), float(np.median([a[2] for a in q])); t0, t1 = float(tm[q[0][0]]), float(tm[q[-1][0]])
        if not .3 * ww < l < 1.6 * mw or any(ref[p][0] - 2 < x < ref[p][1] + 2 and min(t1, t + d) - max(t0, t) > .3 * (t1 - t0) for t, d, p, _ in notes): continue
        plat = [float(u.min() / max(1, np.median(u))) for u in (P[i, int(a - b / 2) + 3:int(a + b / 2) - 1].astype(np.float32) for i, a, b in q) if len(u) > 2]
        if not plat or np.median(plat) < .7: continue      # une barre est unie d'un bord a l'autre, une fumee non
        X_.append((round(x, 1), round(l, 1), round(t0, 2), round(1000 * (t1 - t0))))
    G_ = []; reste = sorted(X_)
    while reste:                                           # meme endroit ET meme largeur, a 1,5 px pres : le groupe le plus fourni d'abord
        g = max(([z for z in reste if abs(z[0] - a[0]) <= 1.5 and abs(z[1] - a[1]) <= 1.5] for a in reste), key=len); G_.append(g); reste = [z for z in reste if z not in g]
    out = []
    for g in G_:
        x = float(np.median([z[0] for z in g])); u = []
        for z in sorted(g, key=lambda z: z[2]):            # une touche ne porte pas deux barres a la fois
            if not u or z[2] >= u[-1][0] + u[-1][1] / 1000: u.append((z[2], z[3]))
        out.append(dict(note=min(kg['keys'], key=lambda k: abs(k[1] - x))[2], x=round(x, 1), largeur=round(float(np.median([z[1] for z in g])), 1), barres=u))
    return out
ORP = orphelines(); json.dump(ORP, open(OUT + '_orphelines.json', 'w')); print('barres sans note :', sum(len(g['barres']) for g in ORP), '| endroits avec 3 ou plus :', [(nm(g['note']), g['x'], g['largeur'], len(g['barres']), g['barres'][:4]) for g in ORP if len(g['barres']) >= 3])
json.dump(notes, open(OUT + '_notes.json', 'w')); json.dump(dict(coupes=COURT, refusees=FAIB, une_ligne_bords=REF1), open(OUT + '_courts.json', 'w'))
ev = []
for t, d, p, _ in notes: ev += [(int(t * 960), 1, p), (int((t + d) * 960), 0, p)]
ev.sort(key=lambda e: (e[0], e[1]))
def vlq(x):
    o = [x & 0x7F]; x >>= 7
    while x: o.insert(0, (x & 0x7F) | 0x80); x >>= 7
    return bytes(o)
trk = b'\x00\xff\x51\x03\x07\xa1\x20\x00\xff\x03\x0bGrand Piano\x00\xc0\x00'; last = 0     # instrument : grand piano
for t, typ, p in ev: trk += vlq(t - last) + bytes([0x90, p, 80 if typ else 0]); last = t
trk += b'\x00\xff\x2f\x00'
open(OUT + '.mid', 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480) + b'MTrk' + struct.pack('>I', len(trk)) + trk)
print('largeurs %.1f / %.1f' % (mw, mb), '| halo : lignes', nh[0], 'dont prises a un accord flou', nh[1], '| etroites', nh[2])
print('notes', len(notes), '| touches apprises', len(learned), 'deduites', len(ref) - len(learned), '| lignes inexpliquees', unk, '/', len(B), '|', dict(stat))
