from plans import *
import incruste as I
Z = I.Z; v = Z["CABINE_PLAFOND|v"]; i = Z["CABINE_PLAFOND|i"].reshape(-1, 3); print("CABINE_PLAFOND", v.min(0).round(1), v.max(0).round(1), len(i))
c = CAMS["F"]; o = H(c[:3])[0]; print("camera F dans H", o.round(2))
def coupe(px, noms=("CABINE_PLAFOND", "CABINE_GARNI_HAUT_G", "CABINE_GARNI_HAUT_D", "CABINE_COFFRET_PLAFOND")):
    d = H(c[:3] + rayon(c, [px])[0])[0] - o; b = None
    for n in noms:
        v = Z[n + "|v"].astype(float); f = Z[n + "|i"].reshape(-1, 3); A, B, C_ = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; e1, e2 = B - A, C_ - A; h = np.cross(d, e2); a = (e1 * h).sum(1); m = np.abs(a) > 1e-9; s = (o - A); u = np.where(m, (s * h).sum(1) / np.where(m, a, 1), -1); q = np.cross(s, e1); w_ = np.where(m, (q @ d) / np.where(m, a, 1), -1); t = np.where(m, (e2 * q).sum(1) / np.where(m, a, 1), -1); ok = (u >= 0) & (w_ >= 0) & (u + w_ <= 1) & (t > 5)
        if ok.any():
            k = t[ok].min()
            if b is None or k < b[0]: b = (k, n)
    return None if b is None else ((o + b[0] * d).round(2).tolist(), b[1])
for n, p in (("bouche/HP g centre", (1523, 1718)), ("bouche/HP d centre", (2995, 1659)), ("spot g", (1855, 2130)), ("spot d", (2745, 2122)), ("niche arriere", (2160, 90)), ("bord ar coffret", (2210, 2022))): print(n, p, coupe(p))
for n in ("CABINE_PLAFONNIERS", "CABINE_BOUCHES_AIR", "CABINE_COFFRET_PLAFOND"): v = Z[n + "|v"]; print(n, v.min(0).round(2), v.max(0).round(2))
