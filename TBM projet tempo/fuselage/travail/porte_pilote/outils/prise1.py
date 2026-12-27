"""prise de main derriere la poignee de maintien : separation des deux bords de la fente dans chaque vue -> (dv, dd) ; et coupe actuelle du champ en travers du montant"""
from croise3 import *
for q in (.2, 1.5, 2.8):
    P0 = Q.pt_qvd(q, -.75, -1.75); J = {}
    for c in ("980", "ho", "dh"):
        f = lambda q_, v, d: pcam(c, Q.pt_qvd(q_, v, d)[None])[0]; tq = f(q + .1, -.75, -1.75) - f(q - .1, -.75, -1.75); tq /= np.linalg.norm(tq); n = np.array([-tq[1], tq[0]]); J[c] = np.array([(f(q, -.65, -1.75) - f(q, -.85, -1.75)) @ n / .2, (f(q, -.75, -1.65) - f(q, -.75, -1.85)) @ n / .2])
    A = np.array([J["980"], J["ho"]]); print("q %.1f" % q, {k: v.round(1).tolist() for k, v in J.items()}, "H", P0.round(2))
    for t, h in ((3.7, 14.0), (2.7, 13.0), (3.7, 10.0)):
        for s in (1, -1): print("    fente t980 %.1f px, ho %.1f px -> dv %.2f dd %.2f" % (t * s, h, *np.linalg.solve(A, [t * s, h])))
v = np.arange(-1.9, 1.75, .1)
print("coupe a q = 1.5 : f_haut < 0 (#), encadrement non montre ; lignes : d ; colonnes v de -1.9 a 1.7")
for d in np.arange(-.6, -4.3, -.15):
    P = np.array([Q.pt_qvd(1.5, x, d) for x in v]); f = Q.f_haut(P); r = REL(P); print("d %5.2f  %s   w %.2f..%.2f" % (d, "".join("#" if a < 0 else "." for a in f), r[4][0], r[4][-1]))
