# -*- coding: utf-8 -*-
"""perce.py : pieces de l'exterieur qui restent et qui depassent de la garniture vers l'interieur. Pour chaque point : rayon vers l'exterieur (normale a la peau) ; s'il rencontre une face de la coque vue de face, le point est devant la garniture."""
import sys; from jours import *
import noyau
from noyau import *
def tris_coque(sauf=()):
    with np.load("nappes.npz") as z: d = {k: z[k] for k in z.files}
    I = json.loads(bytes(d["info"]).decode()); T, N = [], []
    for k, n in enumerate(I):
        if "%d_b_v" % k not in d or n["noeud"] == "COQ_ARRIERE_PROVISOIRE" or n["noeud"].startswith("SUP_032"): continue
        v, q = d["%d_b_v" % k], d["%d_b_q" % k]; t = np.concatenate([v[q[:, [0, 1, 2]]], v[q[:, [0, 2, 3]]]]); g = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9; T.append(t[g]); N += [n["noeud"] + "/" + n["ile"]] * int(g.sum())
    return np.concatenate(T), np.array(N)
def lance(T, o, d, tmin=0.0, tmax=3.0):
    """distance au premier triangle, pour chaque rayon ; -1 sinon"""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; r, w = np.full(len(o), -1.0), np.full(len(o), -1)
    for i in range(len(o)):
        g = (np.abs(a - o[i]).max(1) < 9); A, E1, E2 = a[g], e1[g], e2[g]
        if not len(A): continue
        p = np.cross(d[i], E2); det = (E1 * p).sum(1); det = np.where(np.abs(det) < 1e-12, 1e-12, det); s = o[i] - A; u = (s * p).sum(1) / det; q = np.cross(s, E1); v = (q @ d[i]) / det; t = (E2 * q).sum(1) / det; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > tmin) & (t < tmax)
        if ok.any(): k = np.where(ok, t, 1e9).argmin(); r[i], w[i] = t[k], np.nonzero(g)[0][k]
    return r, w
if __name__ == "__main__":
    T, NT = tris_coque(); z = np.load("ext_mesh.npz")
    for n in ("PP_CADRE", "PP_CAISSON", "PP_FERRURES_CADRE", "PP_FERRURES_PORTE", "PP_GACHES", "PP_PENE_AR", "PP_PENE_AV", "PP_PENE_BAS", "PP_PENE_HAUT", "PP_POCHES", "PP_SEUIL", "PP_JOINT_TUBE", "PP_CADRE_JOINT", "PP_POIGNEE_BOITE", "PP_BRAS", "VITRE_PILOTE_AERATEUR", "VITRE_DROITE_JOINT", "VITRE_PILOTE_JOINT", "VITRE_PB_JOINT", "VITRE_PB_COUVRE_JOINT", "VITRE_PB_MASTIC", "PEAU_AV_D", "PEAU_AV_G", "PEAU_AV_V", "VITRE_DROITE", "VITRE_PILOTE", "VITRE_PB_D", "VITRE_PB_G"):
        V, F = z[n + "|v"], z[n + "|t"]; P = np.concatenate([V, V[F].mean(1)]); P = P[(P[:, 2] > -152) & (P[:, 2] < -96) & (P[:, 1] > -15.5)]
        if len(P) > 6000: P = P[::len(P) // 6000 + 1]
        c = np.stack([np.sign(P[:, 0]) * 2.0, np.full(len(P), 11.0), P[:, 2]], 1); d = unit(P - c); r, w = lance(T, P, d); g = r > .004
        if g.any(): L = r[g]; q = P[g]; u, cn = np.unique(NT[w[g]], return_counts=True); print("%-22s %4d/%d depassent, max %.2f po, boite %s %s | %s" % (n, g.sum(), len(P), L.max(), q.min(0).round(1), q.max(0).round(1), dict(zip(u.tolist(), cn.tolist()))))
        else: print("%-22s rien" % n)
