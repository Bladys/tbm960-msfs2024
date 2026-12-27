# -*- coding: utf-8 -*-
"""Cale les cameras des images 930_2, 930_4, 930_8, 930_9 sur nos portes ouvertes (memes points : pastilles, crochets, poignees, ferrures) -> cameras.json"""
import json
from points import *
from scipy.optimize import least_squares
R_ = T + "pause_2412/retour_2512/"
M0, M1 = matrices("FUSELAGE", dict(PORTE_CABINE=6.67), "PORTE_CABINE"); D = M1 @ np.linalg.inv(M0); Q0, Q1 = matrices("FUSELAGE", dict(PORTE_PILOTE=5.33), "PORTE_PILOTE"); E = Q1 @ np.linalg.inv(Q0)
va = lambda M, p: M[:3, :3] @ np.array(p, float) + M[:3, 3]
S1 = charge(["FUSELAGE"], OUVERT, garde=lambda n, m, V: np.ones(len(V), bool) if n in ("PC_CROCHETS_MESH", "VERIN_CAB_AR_CORPS_MESH", "VERIN_CAB_AV_TIGE_MESH") else np.zeros(len(V), bool)); G = {s["noeud"]: s["V"].reshape(-1, 3) for s in S1}
c = G["PC_CROCHETS_MESH"]; o = np.argsort(c[:, 2]); z = c[o, 2]; co = np.nonzero(np.diff(z) > .05)[0] + 1; H3 = [q.mean(0) for q in np.split(c[o], co)][::-1]; print("crochets (avant, milieu, arriere)", np.round(H3, 3).tolist())
v = G["VERIN_CAB_AR_CORPS_MESH"]; bAR = v[v[:, 1] > v[:, 1].max() - .02].mean(0); v = G["VERIN_CAB_AV_TIGE_MESH"]; bAV = v[v[:, 1] > v[:, 1].max() - .02].mean(0); print("rotules sur la porte", bAR.round(3), bAV.round(3))
p1, p2, p3, p4, p5 = (0.596, 0.253, -5.12), (0.595, 0.252, -5.206), (0.573, 0.25, -5.739), (0.554, 0.249, -6.012), (0.515, 0.169, -6.007)
CAS = {
 "930_8_porte_cabine_dedans.png": dict(pts=[(va(D, p1), 962, 853), (va(D, p2), 984, 812), (va(D, p3), 1100, 551), (va(D, p4), 1187, 357), (va(D, p5), 1115, 343), (va(D, (.565, .267, -5.5575)), 1066, 640), (bAR, 1752, 455), (H3[0], 370, 741), (H3[2], 240, 345)], oeil=(1.0, -.2, -5.3), vise=(.95, 1.2, -5.6), haut=(0, 0, -1.)),
 "930_9_porte_cabine_bord_bas_et_carenage.png": dict(pts=[(va(D, p1), 420, 1143), (va(D, p2), 549, 1157), (va(D, p3), 1156, 1216), (va(D, p5), 1480, 1207), (va(D, p4), 1465, 1250), (va(D, (.565, .267, -5.5575)), 1000, 1195), (H3[0], 500, 545), (H3[1], 1046, 640), (H3[2], 1648, 755)], oeil=(1.0, .2, -5.5), vise=(1.3, 1.2, -5.55), haut=(1., 0, 0)),
 "930_4_porte_pilote_dedans_depuis_dehors.png": dict(pts=[(va(E, (.527, .585, -3.67)), 127, 297), (va(E, (.493, .605, -3.304)), 685, 202), (va(E, (.54, .439, -3.047)), 836, 453), (va(E, (.60, .142, -3.441)), 479, 931), (va(E, (.596, .148, -3.166)), 731, 773)], oeil=(1.6, .5, -4.0), vise=(1.1, .2, -2.7), haut=(0, 1., 0)),
 "930_2_porte_pilote_tranche_avant.png": dict(pts=[(va(E, (.527, .585, -3.67)), 150, 168), (va(E, (.54, .439, -3.047)), 170, 407), (va(E, (.566, -.0635, -3.584)), 155, 1008), (va(E, (.541, .587, -3.724)), 115, 183), (va(E, (.62, .302, -3.711)), 22, 612)], oeil=(2.6, .4, -3.2), vise=(1.1, .2, -2.7), haut=(0, 1., 0)),
}


def cam(x):
    o, w, l = x[:3], x[3:6], x[6]; t = np.linalg.norm(w); k = w / (t + 1e-12); Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + np.sin(t) * Kx + (1 - np.cos(t)) * Kx @ Kx; return R, o, np.exp(l)


if __name__ == "__main__":
    J = {}
    for f, c in CAS.items():
        L, H = Image.open(R_ + f).size; X = np.array([p[0] for p in c["pts"]]); Y = np.array([p[1:] for p in c["pts"]], float); best = None
        for do in ((0, 0, 0), (.3, 0, 0), (-.3, 0, 0), (0, .3, 0), (0, -.3, 0), (0, 0, .4), (0, 0, -.4), (.5, 0, .5), (-.4, .2, -.4)):
            for ch in (.25, .4, .65):
                K0 = vers(np.array(c["oeil"]) + do, c["vise"], c["haut"], 1.).astype(float); a0, r0 = K0[3:6], K0[6:9]
                def K_(x): R, o, l = cam(x); return np.r_[o, R @ a0, R @ r0, l]
                def e(x):
                    K = K_(x); d = (X - K[:3]) @ K[3:6]; q = projette(K, X, L, H) - Y; q = np.where((d > .05)[:, None], q, 3000.); return np.r_[(q / H).ravel() * 100, .6 * (x[6] - np.log(.45))]
                s = least_squares(e, np.r_[K0[:3], 1e-3, 0, 0, np.log(ch)], loss="soft_l1", f_scale=2., max_nfev=200)
                if best is None or s.cost < best[0]: best = (s.cost, K_(s.x))
        K = best[1]; r = projette(K, X, L, H) - Y; print(f, (L, H), "cout %.2f" % best[0], "oeil", K[:3].round(3), "axe", K[3:6].round(3), "champ %.3f" % K[9]); print("   ecarts en pixels :", r.round(0).tolist()); J[f] = dict(cam=[float(x) for x in K], taille=(L, H))
    json.dump(J, open(ICI + "cameras.json", "w"), indent=1)
