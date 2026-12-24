# contact.py (v2.6 etape 3) : instant ou la touche s'allume, compare aux attaques lues -> decalage constant a appliquer au MIDI
#   python3 contact.py <video> <midi> <keys.json> <haut du clavier en px> <px par seconde>
import sys, json, subprocess, numpy as np
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from noter import midi
from video import fini
W = 1280; NF = 3; DUR = 32.
def fenetre(F, fps, T0, S, X, y0, h):        # signal moyen (Y, U, V) des touches jouees, -0,35 a +0,35 s autour du contact attendu
    n0 = int(round(T0 * fps)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.5f' % max(0, (n0 - .4) / fps), '-t', '%.3f' % DUR, '-i', F, '-vf', 'scale=1280:-2,crop=iw:%d:0:%d,format=yuv444p' % (h, y0), '-vsync', '0', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    R = [[] for _ in S]; k = 0
    while True:
        b = p.stdout.read(3 * W * h)
        if len(b) < 3 * W * h: fini(p, 'contact'); break
        a = np.frombuffer(b, np.uint8).reshape(3, h, W).mean(1); t = (n0 + k) / fps; k += 1
        for j, (c, x) in enumerate(zip(S, X)):
            if abs(t - c) <= .42: R[j].append((t - c, a[:, x - 3:x + 4].mean(1)))
    g = np.arange(-.35, .351, .005); Z = []
    for r in R:
        if len(r) >= .8 * fps * .84 and r[0][0] < -.35 + 1.5 / fps and r[-1][0] > .35 - 1.5 / fps: tt = [q[0] for q in r]; Z.append([np.interp(g, tt, [q[1][c] for q in r]) for c in range(3)])
    return g, np.array(Z)
def front(g, Z):                             # passage a mi-hauteur du signal moyen, sur la composante la plus nette
    S = Z.mean(0); a = (g > -.32) & (g < -.13); i = np.flatnonzero((g > -.12) & (g < .15)); L = []
    for c in range(3):
        s = S[c] - np.median(S[c][a]); br = np.median(abs(s[a])) + .3; sg = 1 if s[i].max() > -s[i].min() else -1; s = s * sg; L.append((s[i].max() / br, c, s))
    q, c, s = max(L, key=lambda x: x[0]); m = .5 * s[i].max()
    k = next((j for j in i if s[j] >= m and s[j + 2] >= m), None)
    if k is None or q < 5: return None
    return float(g[k - 1] + (m - s[k - 1]) / (s[k] - s[k - 1]) * (g[k] - g[k - 1])), float(q), 'YUV'[c]
def mesure(F, M, K, haut, v):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate:format=duration', '-of', 'json', F], capture_output=True, text=True).stdout)
    a, b = map(int, j['streams'][0]['r_frame_rate'].split('/')); fps = a / b; dur = float(j['format']['duration']); K = {k[2]: k[1] for k in json.load(open(K))['keys']}; fin = {}; N = []
    for t, d, p in sorted(midi(M)):
        if d >= .1 and t - fin.get(p, -9) > .3 and 20 < K.get(p, 0) < W - 20: N.append((t, p))
        fin[p] = max(fin.get(p, -9), t + d)
    att = (haut - 365) / v; R = []; tous = []
    for f in (.06, .42, .78):
        T0 = f * dur; S = [(t + att, int(round(K[p]))) for t, p in N if T0 + .5 < t + att < T0 + DUR - .5]
        if len(S) > 250: S = [S[i] for i in np.linspace(0, len(S) - 1, 250).astype(int)]
        if len(S) < 5: R.append(None); continue
        g, Z = fenetre(F, fps, T0, [s[0] for s in S], [s[1] for s in S], haut + 5, 20)
        if len(Z) < 5: R.append(None); continue
        r = front(g, Z); tous.append(Z); R.append(None if r is None else (round(1000 * (r[0] + att), 1), len(Z), round(r[1]), r[2]))
    r = front(g, np.concatenate(tous)) if tous else None; ok = [x[0] for x in R if x]
    if r is None: return dict(decalage_ms=round(1000 * att, 1), source='haut du clavier (aucun allumage net)', passages=R)
    e = 1000 * r[0]; return dict(decalage_ms=round(e + 1000 * att, 1), contact_px=round(365 + (r[0] + att) * v, 1), source='allumage', passages=R, dispersion_ms=round(max(ok) - min(ok), 1) if len(ok) > 1 else None, ecart_avec_haut_ms=round(-e, 1), fiable=bool(len(ok) >= 2 and max(ok) - min(ok) < 20 and abs(e) < 40))
if __name__ == '__main__': print(json.dumps(mesure(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]))))
