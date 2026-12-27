# -*- coding: utf-8 -*-
"""tubes chromes des amortisseurs : metal et rugosite lus dans nos images, livree et base ; et couleur"""
from pbr import *
Image.MAX_IMAGE_PIXELS = None
S = charge_pbr(["TRAIN", "TRAIN_GAUCHE"], sauf=("ROUE_FLOUE", "ROUE_DETAIL", "TRAIN_PUITS_MESH")); C = {}
def im(u):
    n = os.path.basename(u)
    if n not in C: f = P + "texture.RAYSTUDIO_N530VX/" + n; f = f if os.path.exists(f) else P + "texture/" + n; t = Image.open(f).convert("RGB"); t = t.resize((2048, 2048), Image.BOX) if t.size[0] > 2048 else t; C[n] = np.asarray(t) / 255.
    return C[n]
for s in S:
    if s["noeud"] not in ("TRAIN_COULISSANT_MESH", "COULISSE_G_MESH", "TRAIN_VERIN_TIGE_MESH", "VERIN_TIGE_G_MESH", "TRAIN_AMORT_TIGE_MESH") or not s["comp"]: continue
    a = .5 * np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1); c = s["UV"].mean(1) % 1; t, k = im(s["comp"]), im(s["alb"]); i, j = (c[:, 1] * (t.shape[0] - 1)).astype(int), (c[:, 0] * (t.shape[1] - 1)).astype(int); v = t[i, j]; i, j = (c[:, 1] * (k.shape[0] - 1)).astype(int), (c[:, 0] * (k.shape[1] - 1)).astype(int); w = k[i, j]
    g = v[:, 2] > .85
    if g.sum() < 10: continue
    o = np.argsort(v[g, 1]); q = np.cumsum(a[g][o]) / a[g].sum(); r = v[g, 1][o]; print("%-24s metal > 0,85 : %5d triangles %.3f m2 | rugosite 10 %% %.2f, mediane %.2f, 90 %% %.2f | couleur moyenne %s" % (s["noeud"], g.sum(), a[g].sum(), r[np.searchsorted(q, .1)], r[np.searchsorted(q, .5)], r[min(np.searchsorted(q, .9), len(r) - 1)], np.round((w[g] * a[g, None]).sum(0) / a[g].sum(), 2)))
    # surface vraiment polie : rugosite sous 0,2
    p = g & (v[:, 1] < .2); print("%-24s dont polie (rugosite < 0,2) %.3f m2, hauteurs y %.2f a %.2f" % ("", a[p].sum(), s["V"][p][..., 1].min() if p.any() else 0, s["V"][p][..., 1].max() if p.any() else 0))
