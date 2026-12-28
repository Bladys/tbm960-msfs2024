# quel montage explique le mieux les trois photos du vrai 960 : montants paralleles a la generatrice (l'actuel), montants d'equerre sur la ligne du cadre (eventail), ou tole droite ?
import sys, time, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures"); sys.dont_write_bytecode = True
import panneau2 as Q
from scipy.optimize import least_squares
B = Q.B; v0 = B.v; X = np.linspace(-14, 14, 2801)
def prepare(cb, mode):
    P0 = np.stack([X, 30.209 - .00883 * X * X, -130.913 - cb * X * X], -1); d = np.stack([np.ones_like(X), -2 * .00883 * X, -2 * cb * X], -1); g = np.linalg.norm(d, axis=1)
    do = d - (d @ v0)[:, None] * v0; lo = np.linalg.norm(do, axis=1); long = lo if mode == "biais" else g
    A = np.r_[0, np.cumsum((long[1:] + long[:-1]) / 2 * np.diff(X))]; A = (A - np.interp(0, X, A)) * 25.4; eo = do / lo[:, None]; N = np.cross(-eo, v0); t = d / g[:, None]; V = np.cross(N, -t) if mode == "eventail" else np.broadcast_to(v0, t.shape)
    V = V * np.sign((V @ v0))[:, None]; return A, P0, V, N
def fait(cb, mode):
    A, P0, V, N = prepare(cb, mode)
    def S(a, s, n):
        a, s, n = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float), np.asarray(n, float)); f = lambda T: np.stack([np.interp(a, A, T[:, i]) for i in range(3)], -1); return f(P0) + (f(V) * s[..., None] + f(N) * n[..., None]) / 25.4
    return S
w0 = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/panneau2.npy"); nom = Q.noms; e = [nom.index("vis ELT " + k) for k in ("hg", "hd", "bd", "bg")]
def essai(mode, cb):
    Q.S = fait(cb, mode); Q.HA, Q.BA = Q.S(Q.AR, 59.4, 0), Q.S(Q.AR, 0.0, 0)
    s = least_squares(Q.residus, w0, loss="soft_l1", f_scale=1.5, x_scale=np.r_[np.tile([1, 1, 1, .1, .1, .1, .05], 3), np.ones(7) * 2, np.ones(2 * Q.nn) * 3, 3], max_nfev=14); pt = s.x[Q.nc + 7:Q.nc + 7 + 2 * Q.nn].reshape(-1, 2); C = [Q.S(*pt[i], 2.0) * 25.4 for i in e]; u = lambda a: a / np.linalg.norm(a)
    h, b, g, d = C[1] - C[0], C[2] - C[3], C[3] - C[0], C[2] - C[1]; m = lambda da, ds: u(Q.S(pt[e].mean(0)[0] + da, 30 + ds, 0) - Q.S(pt[e].mean(0)[0] - da, 30 - ds, 0)); an = lambda p, q: np.degrees(np.arccos(np.clip(u(p) @ u(q), -1, 1)))
    print("%-9s cb %.5f cout %.1f | platine balise : cotes %.1f %.1f %.1f %.1f (vrai 26.4 et 43.9), coin %.1f deg ; angle avec la ligne du cadre %.1f, avec le montant %.1f" % (mode, cb, s.cost, *[np.linalg.norm(q) for q in (h, b, g, d)], an(h, g), an(-(h + b), m(1, 0)), an(-(g + d), m(0, 1))), flush=True); return s
if __name__ == "__main__":
    m = sys.argv[1]; T = {}
    for cb in map(float, sys.argv[2:]): s = essai(m, cb); np.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie8/plafond/%s_%.5f.npy" % (m, cb), s.x)
