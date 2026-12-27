# -*- coding: utf-8 -*-
"""coupe_porte.py y,y,... [av|ar|haut] [e=60] : coupes perpendiculaires au contour de la porte : pieces de la porte refaite (porte_coin.npz) et ma coque (nappes.npz). Une vignette par hauteur y (av, ar) ou par x (haut)."""
import sys, json, numpy as np; sys.dont_write_bytecode = True
from PIL import Image, ImageDraw
import haut, porte
from noyau import *
COUL = {"PP_HABILLAGE_CLAIR": "darkorange", "PP_HABILLAGE_GRIS": "black", "PP_CADRE": "gray", "PP_CADRE_JOINT": "silver", "PP_CAISSON": "brown", "PP_JOINT_TUBE": "purple", "PP_SEUIL": "olive", "PP_FERRURES_CADRE": "green", "PP_GACHES": "gold", "PP_GARNITURE_HAUT": "blue", "PP_BORDS_EMBRASURE": "navy", "PP_PENE_AV": "red", "PP_PENE_HAUT": "red", "joint": "black"}
def coque_():
    if "calcul" in sys.argv:
        import noyau as K; haut.tout(); porte.tout(); o = {}
        for n in K.NAPPES:
            if n.noeud in ("COQ_PAROI_G", "COQ_PLAFOND"): v, q = (n.fine[0], n.fine[1]) if getattr(n, "fine", None) else n.maille(False)[:2]; q = np.asarray(q); o[n.noeud + "/" + n.ile] = np.concatenate([v[q[:, [0, 1, 2]]], v[q[:, [0, 2, 3]]]])
        return o
    with np.load("nappes.npz") as z: d = {k: z[k] for k in z.files}
    I = json.loads(bytes(d["info"]).decode()); o = {}
    for k, n in enumerate(I):
        if "%d_b_v" % k not in d or n["noeud"] in ("COQ_ARRIERE_PROVISOIRE",): continue
        v, q = d["%d_b_v" % k], d["%d_b_q" % k]; o[n["noeud"] + "/" + n["ile"]] = np.concatenate([v[q[:, [0, 1, 2]]], v[q[:, [0, 2, 3]]]])
    return o
def coupe(T, c, n):
    h = (T - c) @ n; g = (h.min(1) < 0) & (h.max(1) > 0); T, h = T[g], h[g]; S = []
    for t, k in zip(T, h):
        P = [t[i] + (t[j] - t[i]) * k[i] / (k[i] - k[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if (k[i] < 0) != (k[j] < 0)]
        if len(P) == 2: S.append(P)
    return np.array(S)
def main(A):
    ys = [float(x) for x in A[0].split(",")]; ou = next((a for a in A[1:] if a in ("av", "ar", "haut")), "av"); e = float(next((a[2:] for a in A if a.startswith("e=")), 60)); z = np.load("porte_coin.npz"); R = {k[:-2]: z[k][z[k[:-2] + "|t"]] for k in z.files if k.endswith("|v")}; M = coque_(); B = porte.B_PP; U = np.linspace(0, 7, 7001); P = peau(*B(U, 0).T, 0); L, H = 620, 520; W = Image.new("RGB", (L * min(3, len(ys)), H * ((len(ys) + 2) // 3)), "white"); d = ImageDraw.Draw(W)
    for k, y in enumerate(ys):
        g = np.nonzero(P[:, 2] > -121)[0] if ou == "av" else (np.nonzero((P[:, 2] < -138) & (P[:, 1] < 27.5))[0] if ou == "ar" else np.nonzero(P[:, 1] > 14)[0]); q = P[g, 1] if ou != "haut" else P[g, 2]; i = int(g[np.abs(q - y).argmin()]); c = P[i]; t = unit(P[min(i + 6, 7000)] - P[max(i - 6, 0)]); n = norm_peau(*B(U[i:i + 1], 0).T)[0]; w = peau(*B(U[i:i + 1], .5).T, 0)[0] - c; w = unit(w - (w @ n) * n); ox, oy = (k % 3) * L, (k // 3) * H; f = lambda X: (ox + L * .35 + (X - c) @ w * e, oy + 40 - (X - c) @ n * e)
        for D_ in (R, M):
            for nom, T in D_.items():
                if nom in ("PP_CORDON", "PP_BAGUE_PICOTS"): continue
                T = T[(np.abs(T - c).max(2).min(1) < 9)]
                if not len(T): continue
                S = coupe(T, c, t)
                if not len(S): continue
                col = "black" if "joint_levre" in nom else COUL.get(nom, "blue" if "entourage" in nom else ("deepskyblue" if "pb" in nom else ("red" if "CASQUETTE" in nom else ("magenta" if nom.startswith("POR_") else "green")))); G = [f(s) for s in S]; dedans = [(x, y_) for x, y_ in G if ox < x.mean() < ox + L and oy < y_.mean() < oy + H]
                for x, y_ in dedans: d.line([(x[0], y_[0]), (x[1], y_[1])], fill=col, width=2)
                if dedans and D_ is M: x, y_ = dedans[len(dedans) // 2]; d.text((x[0] + 4, y_[0] - 12), nom.split("/")[1], fill=col)
        for j in range(-2, 7): d.line([(ox + L * .35 + j * e, oy + 32), (ox + L * .35 + j * e, oy + 40)], fill="gray"); d.text((ox + L * .35 + j * e - 3, oy + 20), str(j), fill="gray")
        for j in range(0, 8): d.line([(ox, oy + 40 + j * e), (ox + 8, oy + 40 + j * e)], fill="gray"); d.text((ox + 10, oy + 34 + j * e), str(-j), fill="gray")
        d.text((ox + 200, oy + 4), "%s %.2f  point (%.1f %.1f %.1f)  U %.3f" % (ou, y, *c, U[i]), fill="black"); d.rectangle([ox, oy, ox + L - 1, oy + H - 1], outline="gray")
    W.save("images/coupe_porte.png")
if __name__ == "__main__": main(sys.argv[1:])
