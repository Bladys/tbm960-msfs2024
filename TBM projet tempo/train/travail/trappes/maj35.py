# -*- coding: utf-8 -*-
"""Coin bas de la crete avant avance de 0,28 vers le nez (deux portes), mastic etale sur la levre gauche."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r('''            if k == 1 and i == nl - 1: uk = .13                                                            # petit pan coupe au coin arriere
''','''            if k == 1 and i == nl - 1: uk = .13                                                            # petit pan coupe au coin arriere
            if i in (3, 4) and k in (9, 10): ak += AVANCE[k - 9]; coin_[k - 9] = uk
''')
r('''sommets, G, gl = [], {}, {}                # G[(file, colonne)]''','''sommets, G, gl, coin_ = [], {}, {}, [0, 0]                # G[(file, colonne)]''')
r('''    base = len(sommets); sommets += [np.array([y, a2 - x * pente[1], v2 + x * pente[0]]) - q * np.array([0, pente[0], pente[1]]) for x, y, q in pts]''','''    av_ = lambda x, y: x / sl * float(np.interp(y, [3.65] + coin_, [0, *AVANCE]))                       # la rampe suit la crete, qui avance pres du coin bas
    base = len(sommets); sommets += [np.array([y, a2 - x * pente[1] + av_(x, y), v2 + x * pente[0]]) - q * np.array([0, pente[0], pente[1]]) for x, y, q in pts]''')
r('''CREUX_PHARE = [52.4,''','''AVANCE = (.24, .28)                                                             # le coin bas de la crete avant avance vers le nez, sur les deux portes [P]
CREUX_PHARE = [52.4,''')
i=s.index("def cordon(c):"); j=s.index("# ------------------------------------------------------------------ quincaillerie")
s=s[:i]+'''def cordon(c):
    """Mastic creme etale a la main sur la levre de la porte gauche : bourrelet au pied de la rampe basse et voile mince qui contourne le coin avant, couvre la levre presque jusqu'au bord, puis se retire vers l'arriere [P]. A droite la photo ne montre aucune teinte de mastic : rien."""
    P = []; O = lambda a: float(np.interp(a, [45.36, 45.55, 45.85, 46.2, 46.65, 47.3, 48.2, 49.4, 51.0, 53.0, 55.4, 58.2, 61.6, 65.6], [.37, .24, .17, .14, .19, .12, .17, .11, .18, .12, .19, .30, .46, .70]))          # distance du bord libre au bout du voile
    for a, d in ((45.36, .56), (45.55, .76), (45.85, .93)):                                              # devant la rampe : le voile seul, sur la levre
        e = xch(-a); P += [[pt(c, u, LEVRE + v, -a) for u, v in ((e - d, .001), (e - d + .07, .017), (e - .5 * (d + O(a)), .010), (e - O(a) - .08, .019), (e - O(a), .001), (e - .5 * (d + O(a)), -.03))]]
    A = [46.32, 46.65, 47.3, 48.2, 49.4, 51.0, 53.0, 55.4, 58.2, 61.6, 65.6, 70.5, 75.6, 80.2]; l = [.10, .17, .22, .24, .17, .21, .16, .19, .13, .15, .11, .12, .09, .03]
    R = [46.25, 46.92, 52.4, 56.5, 60.2, 62.6, 66.44, 71.8, 78.4, 80.7]; g = [(xch(-a) - q[4], (q[2] - LEVRE) / (q[5] - q[4])) for a in R for q in (profil_porte(c, -a),)]          # files de la porte : le bourrelet se pose sur ses facettes
    for n, (a, w) in enumerate(zip(A, l)):
        u0, r = (float(np.interp(a, R, [q[k] for q in g])) for k in (0, 1)); m, w1 = .012 * (-1) ** n * (w > .1), max(w * .45, .052); f = .05 * r * (.06 - m) / .12; b = u0 + max(w * .8, .072) + m; e = max(b, xch(-a) - O(a)) if a < 65 else b; t = min(1.0, (e - b) / .2)          # b : bout du bourrelet, e : bout du voile
        P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .003), (u0 + .01 + m, LEVRE + f + .012 + .07 * w), (b - .02 * (1 - t), LEVRE + .004 + .006 * t), (e - .01 - .08 * t, LEVRE + .003 + (.014 + .005 * (-1) ** n) * t), (e, LEVRE + .001), (u0, LEVRE - .03))]]
    Q, N, M = np.array(P).reshape(-1, 3), len(P), 6; F = [(M * i + k, M * i + (k + 1) % M, M * i + M + (k + 1) % M, M * i + M + k) for i in range(N - 1) for k in range(M)] + [tuple(range(M))[::-1], tuple(M * N - M + k for k in range(M))]
    vol = sum(np.dot(Q[f[0]], np.cross(Q[f[i]], Q[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); F = F if vol > 0 else [f[::-1] for f in F]; s = np.cumsum([0] + [math.dist(P[i][1], P[i + 1][1]) for i in range(N - 1)]); y = [np.r_[0, np.cumsum([math.dist(p[k], p[(k + 1) % M]) for k in range(M)])] for p in P]
    UV = [[(9000 + s[i], y[i][k]), (9000 + s[i], y[i][k + 1]), (9000 + s[i + 1], y[i + 1][k + 1]), (9000 + s[i + 1], y[i + 1][k])] for i in range(N - 1) for k in range(M)] + [[(9050 + t + .1 * math.cos(math.radians(60 * k)), .1 * math.sin(math.radians(60 * k))) for k in range(M)] for t in (0, 1)]
    return lisse(Piece().ajoute(Q, F, UV if vol > 0 else [q[::-1] for q in UV], "mastic_creme").T(ouvre(c)), 60)


'''+s[j:]
r('"Cordon de mastic crème au pied de la rampe de la trappe %s" % cote','"Mastic crème étalé au pied de la rampe et sur la lèvre de la trappe %s" % cote')
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
