# -*- coding: utf-8 -*-
"""Cale une photo du vrai 960 sur le modele : cale(points 3D, pixels, taille, oeil, vise, haut)."""
from cale_portes import *


def cale(X, Y, L, H, oeil, vise, haut=(0, 1., 0), champ0=.2, poids=.6, f=2.):
    X, Y = np.array(X, float), np.array(Y, float); best = None
    for do in ((0, 0, 0), (0, 1., 0), (0, -.7, 0), (0, 0, 1.5), (0, 0, -1.5), (-1.5, 0, 0)):
        K0 = vers(np.array(oeil, float) + do, vise, haut, 1.).astype(float); a0, r0 = K0[3:6], K0[6:9]
        def K_(x): R, o, l = cam(x); return np.r_[o, R @ a0, R @ r0, l]
        def e(x):
            K = K_(x); d = (X - K[:3]) @ K[3:6]; q = projette(K, X, L, H) - Y; q = np.where((d > .05)[:, None], q, 3000.); return np.r_[(q / H).ravel() * 100, poids * (x[6] - np.log(champ0)), .3 * (K[:3] - oeil) / np.linalg.norm(np.array(oeil) - vise)]
        s = least_squares(e, np.r_[K0[:3], 1e-3, 0, 0, np.log(champ0)], loss="soft_l1", f_scale=f, max_nfev=300)
        if best is None or s.cost < best[0]: best = (s.cost, K_(s.x))
    K = best[1]; print("cout %.2f" % best[0], "oeil", K[:3].round(2), "axe", K[3:6].round(3), "champ %.3f" % K[9], "ecarts", (projette(K, X, L, H) - Y).round(0).tolist()); return K.astype(np.float32)


if __name__ == "__main__":
    f = T + "fuselage/recherche/portes/hahf_pilote.jpg"; im0 = Image.open(f); L, H = im0.size; i = .0254
    X = [va(E, (.541, .587, -3.724)), va(E, (.62, .302, -3.711)), va(E, (.566, -.0635, -3.584)), (.566, -.0635, -3.584), (24.65 * i, -14.45 * i, -128.76 * i), (25.75 * i, -12.04 * i, -135.14 * i), (25.75 * i, -11.69 * i, -142.04 * i), (25.75 * i, -11.53 * i, -148.63 * i)]
    Y = [(228, 500), (172, 798), (305, 1158), (997, 1042), (743, 1316), (897, 1256), (1057, 1249), (1211, 1243)]
    K = cale(X, Y, L, H, (9., .6, -3.6), (.6, .0, -3.3)); S = charge(["FUSELAGE", "COCKPIT", "CAPOT", "AILE_GAUCHE", "TRAIN_GAUCHE"]); w = 1000; h = round(w * H / L)
    im, Q = rend(S, K, w, h, None, soleil=(.75, .6, .3), force=1.1); im = im.crop((0, 0, w, round(h * .68))); r = im0.resize((w, h), Image.LANCZOS).crop((0, 0, w, round(h * .68)))
    cote(im, r, ICI + "cote_vrai960_porte_pilote.png", ("nous (rendu, tablette retiree)", "vrai TBM 960 F-HAHF (photo Wikimedia)"))
