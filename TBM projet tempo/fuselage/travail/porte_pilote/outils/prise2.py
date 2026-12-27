"""les deux bords de l'ouverture de la poignee de maintien, ajustes a la fois sur t980, ho, dh : v(q), d(q)"""
from croise3 import *
from scipy.optimize import least_squares
DR = {"980": [(403.6,300),(410.7,316.1),(417.9,332.2),(425,350.1),(429.5,359.9)], "ho": [(368.7,389.9),(375.3,394.9),(380.3,400.7),(383.6,409.8),(386.1,421.4),(388.6,434.6),(391.9,446.2)], "dh": [(288.5,367.5),(293.3,372.7),(297,379.4),(298,388.4),(297,398.8),(295.5,409.3),(293.3,419.7)]}
GA = {"980": [(400,300.9),(407.2,316.1),(414.3,332.2),(421.5,349.2),(426.8,360.8)], "ho": [(363.7,391),(366.2,403.1),(370.4,416.4),(374.5,428.8),(378.6,439.6),(384.4,446.2)], "dh": [(288.5,367.5),(286.6,371.9),(282.8,383.9),(279.1,395.8),(276.9,407.8)]}
def ds(P, L):
    L = np.array(L, float); a, b = L[:-1], L[1:]; D = b - a; u = ((P[:, None] - a) * D).sum(2) / (D ** 2).sum(1); uc = np.clip(u, 0, 1); uc[:, 0] = np.minimum(u[:, 0], 1); uc[:, -1] = np.maximum(u[:, -1], 0) if len(D) > 1 else u[:, -1]; v = P[:, None] - (a + uc[..., None] * D); n = np.linalg.norm(v, axis=2); i = n.argmin(1); k = np.arange(len(P)); return np.sign(D[i, 0] * v[k, i, 1] - D[i, 1] * v[k, i, 0]) * n[k, i], u[k, i], i
q = np.linspace(0, 2.8, 8)
for nom, L in (("bord droit (poignee)", DR), ("bord gauche (paroi)", GA)):
    f = lambda x: np.array([Q.pt_qvd(a, v, d) for a, v, d in zip(q, x[:8], x[8:])])
    def res(x): P = f(x); return np.concatenate([ds(pcam(c, P), L[c])[0] / 2.0 for c in ("980", "ho", "dh")] + [np.diff(x[:8], 2) * 4, np.diff(x[8:], 2) * 4, (x[:8] + .7) * .1, (x[8:] + 1.9) * .1])
    s = least_squares(res, np.r_[np.full(8, -.7), np.full(8, -1.9)], loss="soft_l1"); P = f(s.x); R = REL(P); print(nom)
    for i in range(8): print("   q %.1f v %.2f d %.2f w %.2f | ecarts %s | px %s" % (q[i], s.x[i], s.x[8 + i], R[4, i], " ".join("%5.1f" % ds(pcam(c, P[i:i + 1]), L[c])[0][0] for c in ("980", "ho", "dh")), " ".join(str(pcam(c, P[i:i + 1])[0].round().tolist()) for c in ("980", "ho", "dh"))))
