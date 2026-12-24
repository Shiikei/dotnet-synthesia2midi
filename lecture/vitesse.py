# vitesse.py (2026-12-22, v2.6 etape 1) : mesure la vitesse de chute des barres, sans rien savoir du clavier
#   python3 vitesse.py <video> [-v] [--sauts]
#   vp = px/image a donner a cascade (VP) ; fiable = au moins 8 passages sur 12 d'accord a 0,4 %
#   --sauts : lit toute la video (30 a 60 s de calcul) et cherche les images manquantes. Doctor Doom : 1 image manque toutes les 24.
import sys, json, subprocess, collections, numpy as np
from video import travail, fini, lire
NX = 160; DUR = 2.0; NS = 12
def probe(F):
    j = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','json',F],capture_output=True,text=True).stdout)
    s = j['streams'][0]; a, b = map(int, s['r_frame_rate'].split('/')); return 1280, travail(F)[0], a / b, float(j['format']['duration'])
def flux(F, h, y0, *pos): return ['ffmpeg','-v','error',*pos,'-i',F,'-vf',travail(F)[1]+'format=gray,crop=iw:%d:0:%d,scale=%d:%d:flags=area' % (h, y0, NX, h),'-vsync','0','-f','rawvideo','-']
def bords(a, med):                   # bords horizontaux de ce qui bouge, parties fixes retirees
    d = a - med; d = d[:, 2:] - d[:, :-2]; d[abs(d) < 6] = 0; return np.clip(d, -40, 40, out=d)
def correl(a, fps):                  # c[k][s] : ressemblance entre images distantes de k, decalees de s px vers le bas
    a = a.astype(np.float32); d = bords(a, np.median(a, axis=0)); n, h, _ = d.shape; e = float((d ** 2).sum())
    if e < 1e5: return None
    f = np.fft.rfft(d, 2 * h, axis=1).astype(np.complex64); K = min(n - 5, int(.95 * fps)); out = np.zeros((K + 1, h), np.float32)
    for k in range(K + 1):
        c = np.fft.irfft((np.conj(f[:n - k]) * f[k:]).sum((0, 2)), 2 * h)[:h]
        out[k] = c / (n - k) / (e / n) * h / np.maximum(h - np.arange(h), .2 * h)
    return out
def interp(c, s):
    i = np.floor(s).astype(int); g = s - i; ok = i + 1 < len(c); i = np.minimum(i, len(c) - 2); return np.where(ok, c[i] * (1 - g) + c[i + 1] * g, 0)
def grossier(cs, fps):               # px/s, commun a tous les passages
    v = np.exp(np.arange(np.log(50), np.log(800), .004)); J = np.zeros(len(v))
    for c in cs:
        for k in range(1, int(.30 * fps) + 1): J += interp(c[k], k * v / fps)
    J /= len(cs) * int(.30 * fps); j = int(J.argmax()); r = abs(np.log(v / v[j])) > .08; return v[j], J[j], float(J[r].max()), float(v[r][J[r].argmax()])
def fin(c, v, fps, seuil):           # affine avec des ecarts de plus en plus grands ; droite passant par zero
    h = c.shape[1]
    for lim in (.3, .5, .7, .95):
        pts = []
        for k in range(max(2, int(.08 * fps)), min(len(c) - 1, int(lim * fps)) + 1):
            s = k * v / fps; i0 = int(round(s))
            if i0 + 4 > .8 * h: break
            w = c[k][i0 - 3:i0 + 4]; i = int(w.argmax())
            if i in (0, 6) or w[i] < seuil: continue
            a, b, d = w[i - 1], w[i], w[i + 1]; pts.append((k, i0 - 3 + i + .5 * (a - d) / (a - 2 * b + d), b))
        if len(pts) < 5: return None
        k, s, w = np.array(pts).T; r = s / k * fps; W = w * k * k; o = np.argsort(r); cw = np.cumsum(W[o]); v = r[o][np.searchsorted(cw, cw[-1] / 2)]
        g = abs(s - k * v / fps) < 1.; v = float((w * k * s)[g].sum() / (w * k * k)[g].sum() * fps)
    return v, len(pts), float(np.std((s - k * v / fps)[g])), float(np.mean(w))
def mesure(F, detail=False):
    W, H, fps, dur = probe(F); y0 = int(.03 * H); h = int(.45 * H) - y0; C = []
    for T in np.linspace(.06, .92, NS) * dur:
        p = lire(flux(F, h, y0, '-ss', '%.3f' % T, '-t', '%.3f' % DUR), 'vitesse'); n = len(p) // (h * NX)
        if n < .6 * DUR * fps: continue
        c = correl(np.frombuffer(p[:n * h * NX], np.uint8).reshape(n, h, NX), fps)
        if c is not None: C.append((T, c))
    if not C: return dict(vp=None, fiable=False, raison='rien ne bouge dans le haut de l image')
    vg, j, j2, v2 = grossier([c for _, c in C], fps); L = []
    for T, c in C:
        r = fin(c, vg, fps, min(.15, .4 * j))
        if r: L.append((T,) + r)
    if detail:
        for x in L: print('   %.0f s : %.4f px/img (points %d, residu %.2f px, ressemblance %.2f)' % (x[0], x[1] / fps, x[2], x[3], x[4]))
    if len(L) < 4: return dict(vp=None, fiable=False, raison='trop peu de passages lisibles (%d)' % len(L))
    v = np.array([x[1] for x in L]); w = np.array([x[4] / (x[3] + .1) for x in L]); m = np.median(v); g = abs(v - m) < .004 * m; vf = float((v * w)[g].sum() / w[g].sum())
    return dict(vp=round(vf / fps, 4), fps=round(fps, 5), px_s=round(vf, 2), fiable=bool(g.sum() >= 8), passages='%d/%d' % (g.sum(), NS), dispersion=round(float(np.std(v[g])) / fps, 4), pic=round(float(j), 2), rival=round(j2, 2))
def sauts(F, v):                     # pas de chaque image en multiples de v : 2 = une image manque, 0 = image doublee ; croise les ecarts de 2 a 5 images
    W, H, fps, dur = probe(F); y0 = int(.03 * H); h = int(.45 * H) - y0; B = int(2 * fps); G = {}; reste = None; n = 0
    p = subprocess.Popen(flux(F, h, y0), stdout=subprocess.PIPE)
    def sc(x, y, s):
        i = int(np.floor(s)); g = s - i; f = lambda i: float((x[:len(x) - i] * y[i:]).sum()); return f(i) * (1 - g) + f(i + 1) * g
    while True:
        b = p.stdout.read(B * h * NX); k = len(b) // (h * NX)
        if len(b) < B * h * NX: fini(p, 'sauts')
        if k < 3: break
        a = np.frombuffer(b[:k * h * NX], np.uint8).reshape(k, h, NX).astype(np.float32); d = bords(a, np.median(a, axis=0)); b0 = n
        if reste is not None: d = np.concatenate([reste, d]); b0 = n - len(reste)
        e = (d ** 2).sum((1, 2))
        for i in range(len(d)):
            for q in (2, 3, 4, 5):
                j = i + q
                if j >= len(d) or b0 + j < n: continue
                E = max((e[i] * e[j]) ** .5, 1.); G[(b0 + i, q)] = [sc(d[i], d[j], (q - 1 + m) * v) / E if E > 3e4 else 0. for m in (0, 1, 2)]
        n += k; reste = d[-5:].copy()
    S = np.zeros((n, 3)); C = np.zeros(n)
    for (i, q), s in G.items(): S[i:i + q] += s; C[i:i + q] += 1
    S /= np.maximum(C, 1)[:, None]; M = np.ones(n, int)
    for m in (0, 2):
        c = S[:, m] - S[:, 1]
        for g in range(n):
            if c[g] > .02 and S[g, m] > 1.3 * max(S[g, 1], 0) and c[g] >= c[max(0, g - 3):g + 4].max(): M[g] = m
    d = np.diff(np.flatnonzero(M == 2)); r = collections.Counter(d.tolist()).most_common(1); out = dict(images=n, manquantes=int((M == 2).sum()), doublees=int((M == 0).sum()), rythme=None)
    if r and len(d) >= 20 and r[0][1] > .5 * len(d): P = int(r[0][0]); out.update(rythme=P, vp_moyen=round(v * (P + 1) / P, 4), alerte='il manque 1 image toutes les %d' % P)
    return out
if __name__ == '__main__':
    r = mesure(sys.argv[1], '-v' in sys.argv)
    if '--sauts' in sys.argv and r['vp']: r.update(sauts(sys.argv[1], r['vp']))
    print(json.dumps(r))
