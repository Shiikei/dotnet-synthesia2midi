# Methode "cascade" : on recale les images sur la vitesse de chute, on empile, on prend la mediane.
# Les barres (qui tombent a vitesse constante) restent, les effets (particules, feu, halos fixes) disparaissent.
import subprocess, sys, os, json, statistics as st
import numpy as np
F = os.environ['F']; FPS = float(os.environ['FPS']); VP = float(os.environ['VP'])   # px/image
YBOT = int(os.environ.get('YBOT', '365')); OUT = os.environ.get('OUT', '/tmp/casc')
STEP = int(os.environ.get('STEP', '2')); TH = float(os.environ.get('TH', '80'))
KEYS = os.environ['KEYS']; W, H = 1280, 720
N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def grab(t0, dur, step=1):
    vf = 'format=gray,crop=%d:%d:0:0' % (W, YBOT)
    if step > 1: vf = 'select=not(mod(n\\,%d)),' % step + vf
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur), '-i', F, '-vf', vf, '-vsync', '0',
                        '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = W * YBOT
    return np.frombuffer(p[:len(p) // n * n], dtype=np.uint8).reshape(-1, YBOT, W)

def keygrid():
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
    ks = [round((d - d2[0]) / ww) for d in d2]; n = len(ks); mk = sum(ks) / n; md = sum(d2) / n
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

def shift(a, b, lo, hi):
    # decalage vertical s (b(y+s) ~ a(y)), sous-pixel par parabole ; colonnes sous-echantillonnees
    a = a[:, ::4].astype(np.float32); b = b[:, ::4].astype(np.float32); c = []
    for s in range(lo, hi + 1):
        c.append(np.abs(a[:YBOT - s] - b[s:]).mean())
    c = np.array(c); i = int(c.argmin())
    if 0 < i < len(c) - 1:
        d = c[i - 1] - 2 * c[i] + c[i + 1]
        return lo + i + (0.5 * (c[i - 1] - c[i + 1]) / d if d > 0 else 0)
    return lo + i

def cascade(T):
    half = YBOT / (VP * FPS) + 0.15
    fr = grab(T - half, 2 * half, STEP)
    ref = grab(T, 0.02)[0]
    r = int(np.abs(fr.astype(np.int16) - ref.astype(np.int16)).mean(axis=(1, 2)).argmin())
    e = VP * STEP; lo, hi = max(0, int(e * 0.5)), int(e * 1.6) + 1
    B = np.median(fr[::2], axis=0).astype(np.int16)          # fond fixe (halos, decor) a retirer avant la mesure
    res = [np.clip(f.astype(np.int16) - B, 0, 255).astype(np.uint8) for f in fr]
    d = [shift(res[i - 1], res[i], lo, hi) for i in range(1, len(fr))]
    dm = float(np.median(d))
    if os.environ.get('FIXV'): print('  vitesse mesuree %.2f, imposee %.2f' % (dm, e)); dm = e; d = [e] * len(d)
    if abs(dm - e) > 0.15 * e: print('  vitesse mesuree %.2f incoherente, on garde %.2f' % (dm, e)); dm = e
    d = [x if abs(x - dm) < 1.0 else dm for x in d]   # rejette les sauts aberrants
    del res
    S = np.concatenate([[0], np.cumsum(d)]); S -= S[r]
    # pile recalee : image i, ligne y -> ligne y+S[i] dans l'image i
    M = np.zeros((YBOT, W), np.float32); NB = np.zeros(YBOT, int)
    ys = np.arange(YBOT)
    for y0 in range(0, YBOT, 40):
        yy = ys[y0:y0 + 40]; stack = np.full((len(fr), len(yy), W), np.nan, np.float32)
        for i in range(len(fr)):
            src = yy + S[i]; ok = (src >= 0) & (src <= YBOT - 1)
            if not ok.any(): continue
            s0 = np.floor(src[ok]).astype(int); fpart = (src[ok] - s0)[:, None]; s1 = np.minimum(s0 + 1, YBOT - 1)
            stack[i, ok] = fr[i][s0] * (1 - fpart) + fr[i][s1] * fpart
        M[y0:y0 + 40] = np.nanmedian(stack, axis=0); NB[y0:y0 + 40] = (~np.isnan(stack[:, :, 0])).sum(0)
    return M, ref, dm / STEP, len(fr), int(NB.min())

def segments(M, th):
    # par ligne : segments allumes (profil lisse >= th), coupes aux creux -> (y, centre, largeur)
    k = np.ones(5) / 5; out = []
    P = np.apply_along_axis(lambda r: np.convolve(r, k, mode='same'), 1, M)
    for y in range(YBOT):
        p = P[y]; lit = np.concatenate([[0], (p >= th).astype(np.int8), [0]])
        ed = np.flatnonzero(np.diff(lit))
        for a, b in zip(ed[::2], ed[1::2]):
            seg = p[a:b]; cuts = [0]
            for i in range(1, len(seg) - 1):
                if seg[i] <= seg[i - 1] and seg[i] < seg[i + 1]:
                    if seg[i] < 0.8 * min(seg[cuts[-1]:i].max(), seg[i:].max()): cuts.append(i)
            cuts.append(len(seg))
            for u, v in zip(cuts, cuts[1:]):
                if v - u < 3: continue
                wgt = seg[u:v] - th + 1
                out.append((y, a + u + (np.arange(v - u) * wgt).sum() / wgt.sum(), v - u))
    return out

MINPITCH = int(os.environ.get('MINPITCH', '24'))   # A0..B0 ignores : les numeros de mesure y defilent

def rows_on(M, kg, th=None, wsplit=None):
    th = TH if th is None else th
    ww = kg['ww']; keys = kg['keys']; cxs = np.array([k[1] for k in keys])
    ok = np.array([k[2] >= MINPITCH for k in keys]); isw = np.array([k[0] == 'w' for k in keys])
    on = np.zeros((len(keys), YBOT), bool)
    for y, c, w in segments(M, th):
        if wsplit:      # largeurs blanches / noires distinctes : on choisit d'abord le type
            m = ok & (isw if w >= wsplit else ~isw); tol = 0.55 * ww
        else:
            m = ok; tol = 0.35 * ww
        d = np.where(m, np.abs(cxs - c), 1e9); j = int(d.argmin())
        if d[j] < tol: on[j, y] = True
    return on

def detect(M, kg):
    on = rows_on(M, kg); keys = kg['keys']; notes = []
    for j, (typ, cx, pm) in enumerate(keys):
        r = on[j].copy()
        for y in range(1, YBOT - 1):              # bouche les trous d'1 px
            if not r[y] and r[y - 1] and r[y + 1]: r[y] = True
        y = 0
        while y < YBOT:
            if r[y]:
                y1 = y
                while y < YBOT and r[y]: y += 1
                if y - y1 >= 4: notes.append((N[pm % 12] + str(pm // 12 - 1), round(cx), y1, y - 1))
            else: y += 1
    return notes

if __name__ == '__main__':
    kg = keygrid(); res = {}
    for T in [float(x) for x in sys.argv[1:]]:
        M, ref, vmes, nf, nbmin = cascade(T)
        Image = None
        np.save('%s_%g.npy' % (OUT, T), M.astype(np.uint8))
        open('%s_%g.pgm' % (OUT, T), 'wb').write(b'P5 %d %d 255\n' % (W, YBOT) + M.astype(np.uint8).tobytes())
        notes = detect(M, kg); res[str(int(T))] = notes
        print('T', T, 'images', nf, 'vitesse mesuree %.3f px/img' % vmes, 'obs min', nbmin, 'notes', len(notes), flush=True)
    json.dump(res, open(OUT + '_notes.json', 'w'))
    print('fini')
