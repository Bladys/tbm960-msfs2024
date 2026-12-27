# -*- coding: utf-8 -*-
"""jour.py : le jour entre le bandeau et la casquette. Rayons depuis plusieurs yeux, juste au-dessus du bord haut du bandeau ; les faces vues de dos ne comptent pas (le jeu ne les dessine pas).
Lit coque/travail/nappes.npz (lecture seule) et mes formes basses. Rend, par oeil, la longueur de bord par ou l'on voit au travers et la largeur de la fente."""
import sys, json, numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
ARG = sys.argv[1:]; sys.argv = ["x"]
import essai as ES, construit as CN
f_ = next((a[7:] for a in ARG if a.startswith("nappes=")), "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz")
z = np.load(f_); I = json.loads(z["info"].tobytes().decode()); T, N = [], []
for k, n in enumerate(I):
    if "%d_b_v" % k not in z.files: continue
    V, Q = z["%d_b_v" % k].astype(float), z["%d_b_q" % k]
    if V[:, 2].max() < -128 or V[:, 1].max() < 14: continue
    q = np.array([(a, b, c) for g in Q.tolist() for h in [list(dict.fromkeys(g))] for a, b, c in [(h[0], h[i], h[i + 1]) for i in range(1, len(h) - 1)]]); T.append(V[q]); N += [n["noeud"]] * len(q)
nc = sum(len(t) for t in T); CN.HAUTES = False; CN.construit()
for o in ES.OBJ:
    if o.ou != "BAS" or o.name.endswith(("_LUM", "_VERRE", "_GRAV")) or "_LUM_" in o.name: continue
    V = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]
    if V[:, 1].max() < 17.5 or not o.name.startswith(("PLANCHE_", "DRO_012", "CEN_001_FIXE", "GAU_007")): continue
    q = np.array([(g[0], g[i], g[i + 1]) for g in o.piece.f for i in range(1, len(g) - 1)]); T.append(V[q]); N += [o.name] * len(q)
T = np.concatenate(T).astype(np.float32); N = np.array(N); g_ = (T[:, :, 1].max(1) > 12) & (T[:, :, 2].max(1) > -124); T, N = T[g_], N[g_]; E1, E2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; print("triangles", len(T), "dont coque", nc)
C = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/sortie/contours.json", encoding="utf-8")); A = np.array(C["bandeau_haut_pli"])[1:]
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; S = np.arange(0, s[-1], 2 / 25.4); P = np.stack([np.interp(S, s, A[:, i]) for i in range(3)], 1); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0], 0 * t[:, 0]], 1); n *= np.sign(n[:, 1:2]); n /= np.linalg.norm(n, axis=1)[:, None]
DS = np.arange(-.2, 3.01, .2); YEUX = {"oeil du pilote": (11.4, 25.2, -135), "pilote plus bas": (11.4, 22.5, -135), "pilote avance": (11.4, 25.2, -128), "pilote penche a gauche": (15.4, 25.0, -134), "pilote penche a droite": (6.0, 25.2, -134), "au milieu": (0, 26.0, -140), "copilote": (-11.4, 25.2, -135), "haut": (11.4, 28.0, -137)}
if __name__ == "__main__":
    choix = next((a[5:].split(",") for a in ARG if a.startswith("yeux=")), None)
    for nom, o in YEUX.items():
        if choix and not any(c in nom for c in choix): continue
        o = np.array(o, np.float32); R = (P[:, None] + n[:, None] * (DS / 25.4)[None, :, None]).reshape(-1, 3).astype(np.float32) - o; touche = np.zeros(len(R), int) - 1; tm = np.full(len(R), 1e9)
        so = o - T[:, 0]; q = np.cross(so, E1); e2q = (E2 * q).sum(1)
        for i in range(0, len(R), 250):
            d = R[i:i + 250]; p = np.cross(d[:, None], E2[None]); det = (E1[None] * p).sum(-1); ok = det > 1e-12      # det > 0 : face vue de devant
            iv = np.where(ok, 1 / np.where(ok, det, 1), 0); u = (so[None] * p).sum(-1) * iv; v = (d[:, None] * q[None]).sum(-1) * iv; w = e2q[None] * iv; h = ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (w > 1e-4); w = np.where(h, w, 1e9); j = w.argmin(1); m = w[np.arange(len(d)), j]; touche[i:i + 250] = np.where(m < 1e8, j, -1); tm[i:i + 250] = m
        J = (touche < 0).reshape(len(P), len(DS)); larg = J.sum(1) * .2; l = J.any(1); g = np.unique(N[touche[touche >= 0]]) ; loin = ((touche >= 0) & (tm > 1.02)).reshape(J.shape)
        seg = []; k = 0
        while k < len(l):
            if l[k]:
                a = k
                while k + 1 < len(l) and l[k + 1]: k += 1
                seg.append("x %.1f a %.1f (%.1f mm)" % (P[a, 0], P[k, 0], larg[a:k + 1].max()))
            k += 1
        print("%-24s jour sur %4d mm de bord, fente de %.1f mm au plus ; derriere le bord on voit : %s" % (nom, 2 * l.sum(), larg.max(), {a: int((N[touche[loin.ravel()]] == a).sum()) for a in np.unique(N[touche[loin.ravel()]])})); print("      " + " ; ".join(seg[:14]))
