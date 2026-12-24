# Note un MIDI contre des captures corrigees : justes / ratees / en trop
# python3 noter.py reference_<morceau>.json <fichier.mid> [-v]
# Une note : [nom, x, haut, bas] en px dans l'image a l'instant T ; C4 = 60. Attaque = bas de la barre, contact a y = 365.
import json, sys
N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; HAUT = 364
def midi(f):
    d = open(f, 'rb').read(); j = 22; T = 0; on = {}; V = []          # fichiers ecrits par cascade_v2_x : 960 ticks/s
    while j < len(d):
        v = 0
        while True:
            b = d[j]; j += 1; v = v * 128 + (b & 127)
            if b < 128: break
        T += v
        if d[j] == 255: j += 3 + d[j + 2]; continue
        if d[j] >> 4 in (12, 13): j += 2; continue             # choix d'instrument : un seul octet de donnee
        if d[j] >= 128: j += 1
        a, e = d[j], d[j + 1]; j += 2
        if e: on[a] = T
        elif a in on: q = on.pop(a); V.append((q / 960, (T - q) / 960, a))
    return V
def visible(n, mini):                # bouts de barre trop petits au bord de l'image : ignores
    t, b = max(n[2], 0), min(n[3], HAUT)
    if n[3] < 0 or n[2] > HAUT or b < t or ((t <= 0 or b >= HAUT) and b - t < mini): return None
    return (n[0], n[1], t, b)
def noter(ref, notes, detail=False):
    R = json.load(open(ref)); v = R['px_par_s']; tol = R['tolerance_px']; J = M = X = 0
    for T, L in R['captures'].items():
        T = float(T); V = [x for x in (visible(n, 6) for n in L) if x]
        D = [visible((N[p % 12] + str(p // 12 - 1), 0, 365 - v * (t + d - T), 365 - v * (t - T)), 5) for t, d, p in notes if p >= 24]
        D = [x for x in D if x]; P = []; a = set(); b = set()
        for i, d in enumerate(D):
            for j, t in enumerate(V):
                if d[0] == t[0]:
                    e = abs(d[3] - t[3])
                    if t[3] >= HAUT or d[3] >= HAUT: e = min(e, abs(d[2] - t[2]))
                    if e <= tol: P.append((e, i, j))
        for e, i, j in sorted(P):
            if i not in a and j not in b: a.add(i); b.add(j)
        r = [V[j] for j in range(len(V)) if j not in b]; x = [D[i] for i in range(len(D)) if i not in a and visible(D[i], 6)]
        J += len(a); M += len(r); X += len(x)
        if detail: print('  %gs : %d/%d' % (T, len(a), len(V)), 'ratees', [(q[0], round(q[2]), round(q[3])) for q in r], 'en trop', [(q[0], round(q[2]), round(q[3])) for q in x])
    print('%s : %d/%d justes, %d ratees, %d en trop' % (R['morceau'], J, J + M, M, X)); return J, M, X
if __name__ == '__main__': noter(sys.argv[1], midi(sys.argv[2]), '-v' in sys.argv)
