# -*- coding: utf-8 -*-
"""libre.py : premiere piece rencontree vers l'exterieur (x) depuis le milieu du poste, sur une grille (y, a) : pieces qui restent (ouvrants, structure, peau) et anciennes garnitures."""
import json, numpy as np
from coupe import charge
def zmin(uv, z, H, W):
    """tampon de profondeur orthographique : uv (n, 3, 2) en cases (colonne, ligne), z (n, 3) ; rend la plus petite profondeur et le triangle"""
    Z = np.full(H * W, np.inf); K = np.full(H * W, -1); lo = np.ceil(uv.min(1) - 1e-6).astype(int); hi = np.floor(uv.max(1) + 1e-6).astype(int); lo = np.maximum(lo, 0); hi = np.minimum(hi, [W - 1, H - 1]); s = hi - lo + 1; ok = (s > 0).all(1); d = (uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]); ok &= np.abs(d) > 1e-9; I = np.nonzero(ok)[0]; t = s[I].max(1); c = np.ceil(np.log2(np.maximum(t, 1))).astype(int)
    for k in np.unique(c):
        n = 2 ** k; J = I[c == k]; oy, ox = np.mgrid[0:n, 0:n]; lot = max(1, 4000000 // (n * n))
        for q in range(0, len(J), lot):
            j = J[q:q + lot]; x = lo[j, 0][:, None] + ox.ravel()[None]; y = lo[j, 1][:, None] + oy.ravel()[None]; a, b, e = uv[j, 0][:, None], uv[j, 1][:, None], uv[j, 2][:, None]; D = d[j][:, None]; w1 = ((x - a[..., 0]) * (e[..., 1] - a[..., 1]) - (e[..., 0] - a[..., 0]) * (y - a[..., 1])) / D; w2 = ((b[..., 0] - a[..., 0]) * (y - a[..., 1]) - (x - a[..., 0]) * (b[..., 1] - a[..., 1])) / D; m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6) & (x < W) & (y < H); zz = z[j, 0][:, None] * (1 - w1 - w2) + z[j, 1][:, None] * w1 + z[j, 2][:, None] * w2; p = (y * W + x)[m]; zz = zz[m]; tt = np.broadcast_to(j[:, None], m.shape)[m]; o = np.argsort(-zz, kind="stable"); p, zz, tt = p[o], zz[o], tt[o]; A = np.full(H * W, np.inf); B = np.full(H * W, -1); A[p] = zz; B[p] = tt; g = A < Z; Z[g] = A[g]; K[g] = B[g]
    return Z.reshape(H, W), K.reshape(H, W)
def carte_x(E, noms, cote, y, a):
    T = np.concatenate([E[n][0][E[n][1]] for n in noms]); T = T[(T[..., 0] * cote).min(1) > 6]; pas = y[1] - y[0]; uv = np.stack([(T[..., 2] - a[0]) / pas, (T[..., 1] - y[0]) / pas], -1); Z, K = zmin(uv, T[..., 0] * cote, len(y), len(a)); return np.where(np.isfinite(Z), Z, np.nan)
def montre(t, X, y, a, ys=range(30, -17, -2), as_=range(-160, -95, 4)):
    print(t); print("y\\a   " + " ".join("%6d" % v for v in as_))
    for yy in ys: i = np.abs(y - yy).argmin(); print("%5d " % yy + " ".join("%6.2f" % X[i, np.abs(a - v).argmin()] for v in as_))
if __name__ == "__main__":
    E = charge(); INFO = json.load(open("ext_info.json", encoding="utf-8")); pas = .25; y = np.arange(-16, 32.01, pas); a = np.arange(-162, -94, pas)
    reste = [n for n in E if "TBM960_CABINE" not in INFO[n]["mat"] and not n.startswith("CABINE") and n not in ("VITRE_DROITE", "VITRE_PB_D", "VITRE_PB_G", "VITRE_PILOTE", "VITRE_HUBLOT_F1", "VITRE_HUBLOT_R1", "PP_PHARE_VERRE", "PP_PHARE_DIODES", "PP_LEVIER_EXT")]; murs = ["CABINE_ACCOUDOIR_DROIT", "CABINE_GARNI_HAUT_D", "CABINE_GARNI_HAUT_G", "CABINE_MUR_BAS_D", "CABINE_MUR_BAS_G", "CABINE_PAROIS_POSTE", "CABINE_PLAFOND", "CABINE_COFFRET_PLAFOND", "CABINE_ARCHE", "VITRE_DROITE_CADRE_INT", "VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT"]; vieux = murs + ["PP_GARNITURE_BAS", "PP_GARNITURE_HAUT", "PP_ACCOUDOIR", "PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS", "PP_BORDS_EMBRASURE"]
    o = dict(y=y, a=a)
    for c, k in ((1, "G"), (-1, "D")): o["reste" + k] = carte_x(E, reste, c, y, a); o["vieux" + k] = carte_x(E, vieux, c, y, a)
    np.savez("libre.npz", **o)
    for k in ("resteG", "resteD", "vieuxD"): montre(k, o[k], y, a)
