"""Ajuste des polygones a coins arrondis sur les contours releves (plan (-a, y) pour les flancs) ; ecrit contours_ajustes.json : nom -> sommets (a, y) et rayons."""
import json, sys, numpy as np
from scipy.optimize import least_squares
sys.path[:0] = [".", "../src"]
def arrondi(S, R, pas=.15):
    """polygone ferme (n,2) + rayons -> ligne fermee echantillonnee."""
    S = np.asarray(S, float); n = len(S); P = []
    for i in range(n):
        p, q, r = S[i - 1], S[i], S[(i + 1) % n]; u = (p - q) / np.linalg.norm(p - q); v = (r - q) / np.linalg.norm(r - q); c = np.clip(u @ v, -1, 1); ang = np.arccos(c); t = abs(R[i]) / np.tan(ang / 2); w = (u + v); w /= np.linalg.norm(w); ce = q + w * abs(R[i]) / np.sin(ang / 2); a, b = q + u * t, q + v * t
        t0 = np.arctan2(*(a - ce)[::-1]); d = np.arctan2(*(b - ce)[::-1]) - t0; d = (d + np.pi) % (2 * np.pi) - np.pi; k = max(3, int(abs(d) * abs(R[i]) / pas) + 2); g = t0 + d * np.linspace(0, 1, k); P.append(ce + abs(R[i]) * np.stack([np.cos(g), np.sin(g)], 1))
    return np.concatenate(P)
def dist(Q, L):
    """distance de points a une ligne fermee."""
    A, B = L, np.roll(L, -1, 0); D = B - A; l = (D ** 2).sum(1) + 1e-12; t = np.clip(((Q[:, None] - A) * D).sum(2) / l, 0, 1); return np.linalg.norm(Q[:, None] - (A + t[..., None] * D), axis=2).min(1)
def ajuste(Q, S0, R0, k=.02):
    """k : rappel leger des rayons vers leur valeur initiale."""
    S0 = np.asarray(S0, float); R0 = np.asarray(R0, float); n = len(S0)
    f = lambda q: np.r_[dist(Q, arrondi(q[:2 * n].reshape(n, 2), q[2 * n:])), k * (q[2 * n:] - R0)]
    s = least_squares(f, np.r_[S0.ravel(), R0], loss="soft_l1", f_scale=.15); q = s.x; d = dist(Q, arrondi(q[:2 * n].reshape(n, 2), q[2 * n:])); return q[:2 * n].reshape(n, 2), np.abs(q[2 * n:]), d
if __name__ == "__main__":
    from contours import C, image
    import surface_fuselage as S
    from calque import sur_surface
    lire = lambda *N: np.concatenate([(lambda X: X[np.isfinite(X[:, 0])])(sur_surface(image(n)[0], image(n)[1], S.rayon)) for n in N])
    CAS = {"soute": (["soute_n330"], [(-75.8, 8), (-92, 8), (-91.6, -14), (-75.8, -14)], [2.2, 2.2, 3, 3]), "panneau_droit": (["panneau_droit"], [(-75.8, 7), (-92, 7), (-91.8, -12.5), (-75.6, -12.5)], [2.5] * 4),
        "issue": (["issue"], [(-173, 31.5), (-192, 31.5), (-192.4, 7.2), (-173, 7.2)], [3.5] * 4), "pilote": (["pilote_a", "pilote_b"], [(-114.3, 15), (-132, 28.7), (-145, 28.7), (-146.9, 13), (-142.3, 0), (-128, -11), (-115.8, -11)], [3, 3, 3, 4, 5, 6, 3]),
        "vitre_pilote": (["pilote_vitre"], [(-117.5, 13), (-133, 26.2), (-143, 26.0), (-143.8, 14.2), (-119, 10.3)], [1.5, 2, 2, 1.3, 1.6]), "vitre_droite": (["vitre_droite"], [(-116.0, 13), (-133, 27.4), (-143, 26.6), (-143.8, 14.2), (-117, 9.9)], [1.5, 2, 2, 1.3, 1.6]),
        "F1": (["F1"], [(-154.4, 27.3), (-165.5, 27.3), (-165.3, 14.5), (-154.3, 14.5)], [2.6] * 4), "F2": (["F2"], [(-178.8, 26.6), (-189.6, 26.6), (-189.5, 13.7), (-178.6, 13.7)], [2.6] * 4), "F3": (["F3"], [(-209.3, 25.7), (-220.4, 25.7), (-220.2, 12.9), (-209.1, 12.9)], [2.6] * 4)}
    J = {}
    for n, (src, S0, R0) in CAS.items():
        X = lire(*src); Q = X[:, [2, 1]]; V, R, d = ajuste(Q, S0, R0); J[n] = dict(cote=1 if X[:, 0].mean() > 0 else -1, sommets=np.round(V, 3).tolist(), rayons=np.round(R, 3).tolist(), rms=float(np.sqrt((d ** 2).mean())), max=float(d.max())); print("%-14s rms %.2f max %.2f po | %s | r %s" % (n, J[n]["rms"], J[n]["max"], "  ".join("%.2f/%.2f" % tuple(v) for v in V), np.round(R, 1)))
    json.dump(J, open("contours_ajustes.json", "w"), indent=1)
