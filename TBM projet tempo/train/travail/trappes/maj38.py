# -*- coding: utf-8 -*-
"""Mastic de la levre gauche en deux passes : bourrelet du pied de rampe et trainee le long du bord, qui laissent entre eux une langue blanche et se rejoignent a a -53."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
i=s.index("def cordon(c):"); j=s.index("# ------------------------------------------------------------------ quincaillerie")
s=s[:i]+'''def ruban(P, fin, u0):
    """Cordon ferme pose sur une surface : sections (bout, sommet, bout, dessous) ; u0 : place dans la texture."""
    Q, N, M = np.array(P).reshape(-1, 3), len(P), len(P[0]); F = [(M * i + k, M * i + (k + 1) % M, M * i + M + (k + 1) % M, M * i + M + k) for i in range(N - 1) for k in range(M)] + [tuple(range(M))[::-1], tuple(M * N - M + k for k in range(M))]
    s = np.cumsum([0] + [math.dist(P[i][1], P[i + 1][1]) for i in range(N - 1)]); y = [np.r_[0, np.cumsum([math.dist(p[k], p[(k + 1) % M]) for k in range(M)])] for p in P]
    UV = [[(u0 + s[i], y[i][k]), (u0 + s[i], y[i][k + 1]), (u0 + s[i + 1], y[i + 1][k + 1]), (u0 + s[i + 1], y[i + 1][k])] for i in range(N - 1) for k in range(M)] + [[(u0 + 60 + t + .1 * math.cos(2 * math.pi * k / M), .1 * math.sin(2 * math.pi * k / M)) for k in range(M)] for t in (0, 1)]
    vol = sum(np.dot(Q[f[0]], np.cross(Q[f[i]], Q[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); return Piece().ajoute(Q, F if vol > 0 else [f[::-1] for f in F], UV if vol > 0 else [q[::-1] for q in UV], fin)


def cordon(c):
    """Mastic creme etale a la main sur la levre de la porte gauche : un bourrelet au pied de la rampe basse, une trainee mince le long du bord libre ; les deux partent du coin avant, laissent entre eux une langue blanche et se rejoignent a 8 pouces de l'avant [P]. A droite la photo ne montre aucune teinte de mastic : rien."""
    e = lambda a: xch(-a); P = [[pt(c, e(a) - d + u, LEVRE + v, -a) for u, v in ((-.05, .001), (0, .017), (.06, .001), (0, -.03))] for a, d in ((45.33, .44), (45.45, .66), (45.80, .90))]          # devant la rampe, sur la levre nue
    A = [46.32, 46.65, 47.3, 48.2, 49.4, 51.0, 53.0, 55.4, 58.2, 61.6, 65.6, 70.5, 75.6, 80.2]; l = [.10, .17, .22, .24, .17, .21, .16, .19, .13, .15, .11, .12, .09, .03]
    R = [46.25, 46.92, 52.4, 56.5, 60.2, 62.6, 66.44, 71.8, 78.4, 80.7]; g = [(e(a) - q[4], (q[2] - LEVRE) / (q[5] - q[4])) for a in R for q in (profil_porte(c, -a),)]          # files de la porte : le bourrelet se pose sur ses facettes
    for n, (a, w) in enumerate(zip(A, l)):
        u0, r = (float(np.interp(a, R, [q[k] for q in g])) for k in (0, 1)); m, w1 = .012 * (-1) ** n * (w > .1), max(w * .45, .052); f = .05 * r * (.06 - m) / .12
        P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .003), (u0 + .01 + m, LEVRE + f + .012 + .07 * w), (u0 + max(w * .8, .072) + m, LEVRE + .002), (u0, LEVRE - .03))]]
    T = [(45.30, .47, .39), (45.52, .44, .22), (45.85, .37, .16), (46.4, .42, .19), (47.2, .38, .11), (48.1, .50, .17), (49.3, .47, .10), (50.8, .62, .18), (52.8, .83, .12), (55.2, .80, .20), (58.0, .80, .31), (61.2, .66, .52)]          # trainee : (abscisse, bouts comptes depuis le bord libre)
    B = [[pt(c, e(a) - d, LEVRE + v, -a) for d, v in ((d1, .001), (d0 + .42 * (d1 - d0), .013 + .006 * (n % 2)), (d0, .001), ((d0 + d1) / 2, -.03))] for n, (a, d1, d0) in enumerate(T)]
    return lisse((ruban(P, "mastic_creme", 9000) + ruban(B, "mastic_creme", 9100)).T(ouvre(c)), 60)


'''+s[j:]
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
