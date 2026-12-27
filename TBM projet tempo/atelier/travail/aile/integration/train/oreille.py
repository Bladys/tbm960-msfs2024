# jeu entre la bielle de porte et l'oreille de l'equerre pendant le repli
import sys, math, numpy as np
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train"); from boucle import *
from scipy.spatial import ConvexHull
J_ = G.de_ferme("porte_jambe"); UA = (0, 0, 1.0); EP_J = .80
def repere(p, z, x):
    z = np.asarray(z, float); z = z / np.linalg.norm(z); x = np.asarray(x, float); x = x - (x @ z) * z; x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
def plan_porte(y, a, d): q = G.applique(np.linalg.inv(J_), (83.4, y, a)); s, n = G.peau(q[0], q[2], "b", -d)[0], -G.norm(q[0], q[2], "b")[0]; return J_ @ repere(s, n, UA)
M = plan_porte(-32.0, -156.6, EP_J - .01); BP = np.asarray(G.BIELLE_PORTE0, float); BF = np.asarray(G.BIELLE_FUT0, float); c = (np.linalg.inv(M) @ np.r_[BP, 1])[:3]; print("BP dans le repere de l'equerre", c, "a de X=-.68 et -.86 a cette hauteur :", [(M @ np.array([x, c[1], c[2], 1]))[2] for x in (-.86, -.68)], "BP a", BP[2])
def disque(cy, cz, r, n=40): t = np.linspace(0, 2 * np.pi, n); return np.stack([cy + r * np.cos(t), cz + r * np.sin(t)], 1)
def essai(x0, x1, r):
    P = np.concatenate([disque(c[1], c[2], r), disque(c[1] - .62, .10, .08), disque(c[1] + .22, .10, .08)]); H = ConvexHull(P); S = P[H.vertices]; S = np.concatenate([np.linspace(a, b, 12) for a, b in zip(S, np.roll(S, -1, 0))]); out = []
    for t in (0, .36, .45, .55, .65, .75, .82, .88, 1.0):
        g = G.etat({**E, "train": t}); B = g["BIELLE_PORTE"]; D = g["PORTE_JAMBE"]; Md = D @ M; p0, p1 = G.applique(B, np.array([BP, BF])); u = (p1 - p0) / np.linalg.norm(p1 - p0); m = 9
        for x in np.linspace(x0, x1, 5):
            Q = G.applique(Md, np.column_stack([np.full(len(S), x), S])); w = Q - p0; s = w @ u; d = np.linalg.norm(w - s[:, None] * u, axis=1); ra = np.interp(s, [0, .30, .64, .645, .76], [.30, .20, .19, .235, .235]); k = s > .30; m = min(m, (d - ra)[k].min() if k.any() else 9)
            cyl = np.abs(w @ G.applique(B, np.array([[0, 0, 0], [0, 0, 1.0]]))[1] * 0) if False else 0
        out.append(round(float(m), 3))
    return out
for a in ((-.74, -.566, .30), (-.73, -.566, .30), (-.73, -.566, .28), (-.72, -.566, .29)): print(a, essai(*a))
