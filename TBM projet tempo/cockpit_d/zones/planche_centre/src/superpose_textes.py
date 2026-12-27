# -*- coding: utf-8 -*-
"""superpose_textes.py : contour des gravures (textes, traits, pictogrammes) projete sur les photos d'origine. Meme usage que superpose.py -> travail/ref/t_<photo>_<vue>.jpg"""
import superpose as S, sys
from superpose import *


def fait(k, vue, larg=1900):
    plan, u0, u1, v0, v1 = S.VUES[vue]; c = CAM[k]; A_ = photo(k); g = np.array([(u, v) for u in np.linspace(u0, u1, 20) for v in np.linspace(v0, v1, 8)]); q = proj(c, H2P(pt(plan, -g[:, 0] / 25.4, g[:, 1], 0))); q = q[(q[:, 0] > -200) & (q[:, 0] < A_.shape[1] + 200) & (q[:, 1] > -200) & (q[:, 1] < A_.shape[0] + 200)]
    if not len(q): print(k, vue, "hors de la photo"); return
    a0, b0 = np.maximum(np.floor(q.min(0)), 0).astype(int); a1, b1 = np.minimum(np.ceil(q.max(0)), (A_.shape[1], A_.shape[0])).astype(int); s = min(larg / (a1 - a0), 1400 / (b1 - b0)); w, h = int((a1 - a0) * s), int((b1 - b0) * s)
    im = Image.fromarray(A_[b0:b1, a0:a1].clip(0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS); m = np.asarray(im, np.float32); g_ = 105 / max(np.median(m), 1); im = Image.fromarray((255 * np.clip(m / 255 * min(g_, 4), 0, 1) ** .9).astype(np.uint8)); al = np.zeros((h, w), np.float32); AT = ES.ATLAS[0]; H_, W_ = AT.shape[:2]
    for o in ES.OBJ:
        if not o.name.endswith(("_GRAV", "_GRAVURES")): continue
        X = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]; p = (proj(c, H2P(X)) - (a0, b0)) * s
        for f, uv in zip(o.piece.f, o.piece.uv):
            for i in range(1, len(f) - 1):
                j = [0, i, i + 1]; t = p[[f[q_] for q_ in j]]; U = np.array([uv[q_] for q_ in j], float); x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int) + 1; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
                if x0 >= x1 or y0 >= y1: continue
                D = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
                if abs(D) < 1e-9: continue
                Xx, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); l1 = ((Xx - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / D; l2 = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (Xx - t[0, 0]) * (t[1, 1] - t[0, 1])) / D; e = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
                if not e.any(): continue
                q_ = U[0] + l1[e][:, None] * (U[1] - U[0]) + l2[e][:, None] * (U[2] - U[0]); al[y0:y1, x0:x1][e] = np.maximum(al[y0:y1, x0:x1][e], AT[np.clip(((1 - q_[:, 1]) * H_).astype(int), 0, H_ - 1), np.clip((q_[:, 0] * W_).astype(int), 0, W_ - 1), 3])
    M = al > .5 * max(al.max(), 1e-6); b = M & ~(np.roll(M, 1, 0) & np.roll(M, -1, 0) & np.roll(M, 1, 1) & np.roll(M, -1, 1)); a = np.asarray(im).copy(); a[b] = (0, 255, 120); m = np.vstack([np.asarray(im), a]) if h < 700 else a; Image.fromarray(m).save(Z + "t_%s_%s.jpg" % (k, vue), quality=90); print("t_%s_%s.jpg" % (k, vue), m.shape, int(M.sum()), flush=True)


if __name__ == "__main__":
    CN.HAUTES = False; CN.construit(); ES.graves(CN); S.VUES["gmcg"] = ("bandeau", -122, 25, -28, 28); S.VUES["gmcd"] = ("bandeau", 15, 160, -28, 28); S.VUES["etiq"] = ("bandeau", -110, 50, 18, 52)
    for q in sys.argv[1:]: fait(*q.split(":"))
