# clavier.py (2026-12-22, v2.6 etape 2) : trouve seul le clavier et ecrit la grille des touches (fichier KEYS de cascade)
#   python3 clavier.py <video> [KEYS.json]
#   Principe : peigne regulier cale au centre sur les separations des blanches, suivi de proche en proche vers les bords
#   (separations cachees par une main : tolerees), puis motif 2-3 des noires pour nommer les touches.
#   complet = 52 blanches a partir d'un La : octaves certaines. Sinon le do le plus proche du centre est suppose etre le do central.
import sys, json, subprocess, numpy as np
NOIRE = (0, 1, 3, 4, 5)
def contraste(r):                    # separation = trait sombre et fin entre deux zones plus claires
    r = np.convolve(np.pad(r.astype(float), 8, 'edge'), [.25, .5, .25], 'same'); n = len(r); i = np.arange(8, n - 8)
    g = np.minimum((r[i - 5] + r[i - 4] + r[i - 3]) / 3, (r[i + 3] + r[i + 4] + r[i + 5]) / 3)
    return np.clip((g - np.minimum(np.minimum(r[i - 1], r[i]), r[i + 1])) / (g + 12), 0, .5)
def pas(c, W):                       # largeur d'une blanche : repliement du centre de l'image
    a = W // 4; x = np.arange(a, 3 * a); z = np.maximum(np.maximum(c[a - 1:3 * a - 1], c[a:3 * a]), c[a + 1:3 * a + 1]); m = z.mean(); L = []
    for w in np.arange(W / 107., W / 14., .1):
        b = ((x % w) / w * int(w)).astype(int); f = np.bincount(b, c[a:3 * a], minlength=int(w)) / np.maximum(np.bincount(b, minlength=int(w)), 1); f = f + np.roll(f, 1) + np.roll(f, -1); j = int(f.argmax())
        L.append((w, f[j], (j + .5) * w / int(w)))
    L = np.array(L); g = L[:, 1] - 3 * c[a:3 * a].mean(); k = np.flatnonzero(g >= .75 * g.max())[0]; e = min(len(L), k + 16); k += int(g[k:e].argmax()); return L[k, 0], L[k, 2], g[k]
def peigne(c, W):                    # le pas trouve peut valoir 2 ou 3 touches : on essaie aussi la moitie et le tiers
    w0, ph, g = pas(c, W); r = None
    if g < .04: return None
    for k in (1, 2, 3):
        q = suivre(c, W, w0 / k, ph) if w0 / k > W / 107. else None
        if q and q['net'] > 2 * q['parasite'] and q['trouvees'] > .7: return q
        r = r or q
    return r
def suivre(c, W, w0, ph):
    k0 = int(round((W / 2 - ph) / w0)); x = ph + k0 * w0; P = {}; T = {}
    def cherche(x):
        d = max(2, .16 * w0); a, b = int(max(0, np.ceil(x - d))), int(min(W - 1, x + d))
        if b <= a: return None
        j = a + int(c[a:b + 1].argmax()); return j, c[j]
    ref = []
    for s in (1, -1):
        w = w0; p = x if s == 1 else P.get(0, x) - w0; k = 0 if s == 1 else -1; H = []
        while -.3 * w < p < W + .3 * w:
            r = cherche(p); ok = r is not None and r[1] > .35 * (np.median(ref) if len(ref) > 5 else .1) and r[1] > .03
            q = r[0] if ok else p
            if ok: ref.append(r[1]); H.append((k, q))
            P[k] = q; T[k] = ok
            if len(H) >= 6: u = np.array(H[-12:], float); w = .5 * w + .5 * float(np.clip(np.polyfit(u[:, 0], u[:, 1], 1)[0] * s * s, .94 * w0, 1.06 * w0))
            p = q + s * w; k += s
    K = np.array(sorted(k for k in T if T[k]), float)
    if len(K) < 12: return None
    X = np.array([P[int(k)] for k in K]); f = np.polyfit(K, X, 3)
    for _ in range(3): e = abs(X - np.polyval(f, K)); g_ = e < max(1., 2.5 * np.median(e)); f = np.polyfit(K[g_], X[g_], 3)
    tous = np.arange(min(P), max(P) + 1); sep = np.polyval(f, tous); d = (sep > 3) & (sep < W - 3)
    if d.sum() < 12 or np.diff(sep[d]).min() < .7 * w0: return None
    bon = {int(k) for k, q in zip(K, g_) if q}
    tr = float(np.mean([int(k) in bon for k in tous[d]])); entre = [c[int(a + .3 * (b - a)):int(b - .3 * (b - a)) + 1].max() for a, b in zip(sep[d][:-1], sep[d][1:])]
    return dict(sep=sep, w=float(np.median(np.diff(sep))), trouvees=tr, residu=float(e[g_].mean()), net=float(np.median(ref)), parasite=float(np.median(entre)), n=len(K))
def noires(r, sep, W):               # motif : 7 positions possibles ; marge entre la meilleure et la suivante, rapportee au niveau des blanches
    w = np.median(np.diff(sep)); v = np.array([r[max(0, int(s - .25 * w)):max(1, min(W, int(s + .25 * w)))].mean() if s < W else np.nan for s in sep[1:-1]])
    m = np.array([[(i + p) % 7 in NOIRE for i in range(len(v))] for p in range(7)]); g = np.isfinite(v); S = np.array([np.mean(v[~q & g]) - np.mean(v[q & g]) for q in m]); o = np.argsort(S)[::-1]
    b = np.percentile(r, 75); return int(o[0]), float((S[o[0]] - S[o[1]]) / max(20., b))
def bandes(z, trou):
    out = []; d = None
    for y in range(len(z) + 1):
        if y < len(z) and z[y]:
            if d is None: d = y
            u = y
        elif d is not None and (y == len(z) or y - u > trou): out.append((d, u)); d = None
    return out
def clavier(M, C=None, droit=True):              # M : image mediane ; C : image claire (75e centile, mains effacees) ; 1280 px de large
    C = M if C is None else C; H, W = M.shape; y0 = int(.3 * H); Y = list(range(int(.35 * H), H - 5, 4)); Q = [peigne(contraste(C[y:y + 5].mean(0)), W) for y in Y]
    ok = [q is not None and q['trouvees'] > .7 and q['residu'] < 1.6 and q['net'] > 2 * q['parasite'] for q in Q]; res = []
    for a, b in bandes(ok, 2):
        if b - a < 2: continue
        i = max((i for i in range(a, b + 1) if ok[i]), key=lambda i: Q[i]['trouvees'] - .3 * Q[i]['residu'] - .5 * Q[i]['parasite'] / Q[i]['net']); q = Q[i]
        N = [noires(M[y:y + 2].mean(0), q['sep'], W) for y in range(y0, Y[b])]; P = np.array([n[0] for n in N]); mg = np.array([n[1] for n in N]); g = mg > .2
        if not g.any(): continue
        p = int(np.bincount(P[g], minlength=7).argmax()); Z = [z for z in bandes(g & (P == p), 3) if z[1] - z[0] >= .03 * H]
        if Z: z = max(Z, key=lambda z: z[1] - z[0]); res.append((q['trouvees'] - .3 * q['residu'], Y[i] + 2, (Y[a], Y[b] + 4), (z[0] + y0, z[1] + y0), p, float(np.median(mg[z[0]:z[1] + 1])), q))
    if not res: return None
    _, yw, B, Z, p, marge, q = max(res, key=lambda r: r[0]); s = q['sep']; keys = []
    if droit: i_ = np.arange(len(s)); d_ = (s > 3) & (s < W - 3); s = np.polyval(np.polyfit(i_[d_], s[d_], 1), i_)      # grille reguliere, comme les barres
    yb = (Z[0] + Z[1]) // 2
    # sep[1:-1][i] est une noire si (i + p) % 7 dans NOIRE ; la blanche a gauche de sep[1] a donc le numero p (0 = do)
    n = len(s) - 1
    for i in range(n):
        x = (s[i] + s[i + 1]) / 2
        if -.2 * q['w'] < x < W + .2 * q['w']: keys.append(['w', float(x), (i + p) % 7])
        if i < n - 1 and (i + p) % 7 in NOIRE and 0 < s[i + 1] < W: keys.append(['b', float(s[i + 1]), -1])
    while keys[0][0] == 'b': keys.pop(0)
    while keys[-1][0] == 'b': keys.pop()
    cs = [i for i, k in enumerate(keys) if k[2] == 0]; ci = min(cs, key=lambda i: abs(keys[i][1] - W / 2)); nb = [k for k in keys if k[0] == 'w' and 0 <= k[1] <= W]
    out = dict(yb=round((yb + .5) / H, 4), yw=round((yw + .5) / H, 4), haut=Z[0], noires=Z, blanches=B, largeur=round(q['w'], 3), touches=len(keys), touches_blanches=len(nb), complet=bool(len(nb) == 52 and nb[0][2] == 5),
               trouvees=round(q['trouvees'], 2), residu_px=round(q['residu'], 2), marge_noires=round(marge, 2), rivaux=sum(abs((r[3][0] + r[3][1]) // 2 - yb) > .05 * H for r in res))
    out['keys'] = [[k[0], round(k[1], 2), 60 + i - ci] for i, k in enumerate(keys)]; return out
def images(F, n=41):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', F], capture_output=True, text=True).stdout)
    s = j['streams'][0]; d = float(j['format']['duration']); H = int(round(s['height'] * 1280 / s['width'] / 2) * 2); L = []
    for T in np.linspace(.05, .93, n) * d:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.2f' % T, '-i', F, '-frames:v', '1', '-vf', 'scale=1280:%d,format=gray' % H, '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(p) == 1280 * H: L.append(np.frombuffer(p, np.uint8).reshape(H, 1280))
    a = np.sort(np.array(L), axis=0); return a[len(a) // 2].astype(np.float32), a[int(.75 * len(a))].astype(np.float32)
if __name__ == '__main__':
    r = clavier(*images(sys.argv[1]), droit='--courbe' not in sys.argv)
    if r is None: print(json.dumps(dict(yb=None, raison='pas de clavier trouve'))); sys.exit(1)
    k = r.pop('keys'); print(json.dumps(r))
    if len(sys.argv) > 2: json.dump({'ww': r['largeur'], 'keys': k}, open(sys.argv[2], 'w'))
