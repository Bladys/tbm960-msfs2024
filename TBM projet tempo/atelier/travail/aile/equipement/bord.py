# -*- coding: utf-8 -*-
"""Bord libre de l'oreille : courbe de 6 points de contrôle (spline), ajustée sur quatre photos ; puis plan de la facette, hauteur sur la peau, coins du collier."""
from lignes import *
from scipy.interpolate import CubicSpline
def courbe_(Q, n=60): t = np.linspace(0, 1, len(Q)); return CubicSpline(t, Q)(np.linspace(0, 1, n))
def dist(P, C):      # distance de chaque pixel releve a la ligne projetee
    A, B = C[:-1], C[1:]; D = B - A; r = []
    for q in np.asarray(P, float): t = np.clip(((q - A) * D).sum(1) / np.maximum((D * D).sum(1), 1e-9), 0, 1); w = q - (A + t[:, None] * D); k = np.argmin((w ** 2).sum(1)); n = np.array([-D[k, 1], D[k, 0]]); r.append(w[k] @ n / max(np.linalg.norm(n), 1e-9))
    return np.array(r)
PIN = {"B": dict(hegm=H_([(572,1385)])[0], n694=(2974.5, 2042.5), a980=(3332, 763)), "A": dict(hegm=H_([(992,303)])[0], eb554=corrige((1560 + 505 / 4.5, 1150 + 170 / 4.5)), n694=(2998.6, 1982.4), a980=(3296.4, 725))}
SG2 = dict(hegm=5.0, eb554=2.0, n694=1.0, a980=1.0)
def err(v, tout=False):
    Q = v.reshape(-1, 3); C = courbe_(Q); e = {k: dist(L, np.array([pix(k, q) for q in C])) for k, L in BORD.items()}; f = {n: {k: pix(k, C[0] if n == "B" else C[-1]) - np.array(o) for k, o in d.items()} for n, d in PIN.items()}
    if tout: return C, e, f
    lis = np.diff(Q, 2, axis=0).ravel() / .25; return np.concatenate([x / SG2[k] for k, x in e.items()] + [x / SG2[k] for d in f.values() for k, x in d.items()] + [lis])
Q0 = np.array([LOC(np.array(p)) for p in [(184.6,-2.2,-129.95),(184.2,-1.5,-130.7),(183.85,-.7,-131.7),(183.4,.15,-132.9),(183.05,.8,-134.0),(183.1,1.36,-134.8)]])
if __name__ == "__main__":
    s = least_squares(err, Q0.ravel(), loss="soft_l1", f_scale=2.0); C, e, f = err(s.x, True); print("cout %.1f" % s.cost)
    for k, x in e.items(): print("  ecart au bord releve", k, x.round(1).tolist(), "px ; echelle", dict(hegm=112, eb554=12.1, n694=11.7, a980=8.5)[k], "px/in")
    for n, d in f.items(): print("  coin", n, {k: x.round(1).tolist() for k, x in d.items()})
    L = C[::6]; G_ = GLO(L); print("bord libre local (X Y Z) | H | hauteur sur la peau")
    for l, g in zip(L, G_): print("   (%.2f %.2f %.2f) | (%.2f %.2f %.2f) | %.2f" % (*l, *g, haut(g)[1]))
    np.save("bord_oreille.npy", C)
    P = np.array([(5.73,1.6,-1.55),(5.43,2.4,-2.04),(4.78,3.55,-3.1),(3.68,4.68,-4.6),(2.3,5.48,-6.2)]); W = np.vstack([C[::4], P]); m = W.mean(0); u, sv, vt = np.linalg.svd(W - m); n = vt[2] * np.sign(vt[2][1]); print("plan moyen de la facette n", n.round(3), "d", round(float(n @ m), 3), "ecarts bord", ((C[::6] - m) @ n).round(2).tolist(), "pli", ((P - m) @ n).round(2).tolist())
    print("coins du collier sur hegm (cylindre 5.95)")
    for q in [(275,1300),(292,1335),(345,1410),(310,1460)]: print("   affiche", q, cyl("hegm", H_([q])[0], 5.95).round(2))
    print("coin C (fin du bord arriere) sur hegm, sur la peau :", (LOC(coupe(CA["hegm"], H_([(600,378)]), dans_aile, 60, 260))).round(2), coupe(CA["hegm"], H_([(600,378)]), dans_aile, 60, 260).round(2))
    print("croissant sombre (flanc de la langue) sur hegm, sur la peau :"); print(coupe(CA["hegm"], H_([(600,378),(625,340),(660,302),(700,285),(760,272)]), dans_aile, 60, 260).round(2))
    print("vis grise sur la peau (hegm)", coupe(CA["hegm"], H_([(905,582)]), dans_aile, 60, 260).round(2), "ligne de joint", coupe(CA["hegm"], H_([(850,543),(1000,532),(1150,523)]), dans_aile, 60, 260).round(2).tolist())
    print("bord de langue sur a980, sur la peau (x miroir)"); q = coupe(CA["a980"], A_([(450,408),(420,372),(380,335),(340,315),(300,303),(260,298),(225,295),(222,288)]), dans_aile, 300, 1200, 20000); print(q.round(2))
