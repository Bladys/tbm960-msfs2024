# -*- coding: utf-8 -*-
"""Etiquettes de la garniture pilote : ce que dit la planche, et distance entre l'etiquette et la garniture (negative = enfoncee)."""
from pointe import *
from scipy.spatial import cKDTree
S = charge(["COCKPIT"], {}, garde=lambda n, m, V: np.ones(len(V), bool) if n == "POR_013" else np.zeros(len(V), bool)); g = [s for s in S if s["dec"]][0]; c = [s for s in S if not s["dec"]][0]
A = tex(g["albd"]); print("planche", A.shape); uv = g["UV"].reshape(-1, 3, 2); u0 = uv.reshape(-1, 2); from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
X = np.round(g["V"].reshape(-1, 3) / 1e-4).astype(int); u, inv = np.unique(X, axis=0, return_inverse=True); T3 = inv.reshape(-1, 3); n, l = connected_components(coo_matrix((np.ones(2 * len(T3)), (np.r_[T3[:, 0], T3[:, 1]], np.r_[T3[:, 1], T3[:, 2]])), shape=(len(u), len(u))), False); L = l[T3[:, 0]]; ims = []
def tir(P0, N0):
    """distance signee de P0 a la garniture le long de N0 (vers la cabine) : premiere face rencontree dans +-30 mm."""
    a, b, d = c["V"][:, 0], c["V"][:, 1] - c["V"][:, 0], c["V"][:, 2] - c["V"][:, 0]; h = np.cross(N0, d); det = (b * h).sum(1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = P0 - a; uu = f * (s * h).sum(1); q = np.cross(s, b); vv = f * (q @ N0); t = f * (d * q).sum(1); m = ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (np.abs(t) < .03); t = t[m]; return t[np.argmin(np.abs(t))] if len(t) else np.nan
for k in range(n):
    q = L == k; V = g["V"][q]; U = uv[q]; lo, hi = U.reshape(-1, 2).min(0), U.reshape(-1, 2).max(0); nn = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]).sum(0); nn /= np.linalg.norm(nn); W = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); W /= W.sum(1, keepdims=True); P0 = np.einsum("ab,nbc->nac", W, V).reshape(-1, 3); t = np.array([tir(p, nn) for p in P0]); h, w = A.shape[:2]; r = A[int(lo[1] * h):int(np.ceil(hi[1] * h)), int(lo[0] * w):int(np.ceil(hi[0] * w))]
    print("etiquette %d : %d t, centre ferme %s, taille %s mm, zone %s px, alpha mini %d moyen %.0f ; garniture au-dessus de l'etiquette (mm, + = etiquette enfoncee) : min %.2f max %.2f, part enfoncee %.0f %%" % (k, q.sum(), V.reshape(-1, 3).mean(0).round(3).tolist(), ((V.reshape(-1, 3).max(0) - V.reshape(-1, 3).min(0)) * 1000).round(0).tolist(), r.shape[:2], r[..., 3].min(), r[..., 3].mean(), np.nanmin(t) * 1000, np.nanmax(t) * 1000, 100 * np.nanmean(t > 0)))
    im = Image.fromarray(r).convert("RGBA"); fond = Image.new("RGBA", im.size, (150, 150, 160, 255)); fond.alpha_composite(im); fond.thumbnail((520, 520)); ims.append(fond.convert("RGB"))
W_ = Image.new("RGB", (sum(i.size[0] for i in ims) + 10 * len(ims), max(i.size[1] for i in ims)), (40, 40, 40)); x = 0
for i in ims: W_.paste(i, (x, 0)); x += i.size[0] + 10
W_.save(ICI + "etiquettes_pilote.png")
