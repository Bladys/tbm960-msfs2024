# -*- coding: utf-8 -*-
"""Apercu rapide sans Blender : peau ombree par points, vue par les cameras des photos, a cote de la photo."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
import numpy as np
from PIL import Image
import forme_volant as FV
from crop import FIC, Z
def dessine(nuages, im, k, b, larg=900, lum=(-.35, .8, -.6), g=.6):
    """nuages : liste de (P mm repere local vrai, N, couleur) ; b : cadre en px de la photo"""
    s = larg / (b[2] - b[0]); H = int((b[3] - b[1]) * s); I = np.zeros((H, larg, 3)); Zb = np.full((H, larg), 1e9); X_, q_, c_, n_ = [], [], [], []
    for P, N, col in nuages:
        X = FV.en_H(P * ([1, 1, 1] if im != "N" else [k, 1, 1]), im, k); X1 = FV.en_H((P + N) * ([1, 1, 1] if im != "N" else [k, 1, 1]), im, k); n = X1 - X; n /= np.linalg.norm(n, axis=1)[:, None]; v = FV.CAMS[im] - X; v /= np.linalg.norm(v, axis=1)[:, None]; ok = (n * v).sum(1) > 0
        if im == "N": L = -FV.unitN(lum)
        else: L = np.array(lum) / np.linalg.norm(lum)
        h = L + v; h /= np.linalg.norm(h, axis=1)[:, None]; sh = .10 + .55 * np.clip(n @ L, 0, 1) + .6 * np.clip((n * h).sum(1), 0, 1) ** 40 + .18 * np.clip(n[:, 1] * (1 if im != "N" else -1), 0, 1); q = (FV.pH2(im, X) - b[:2]) * s; X_.append(np.linalg.norm(X - FV.CAMS[im], axis=1)[ok]); q_.append(q[ok]); c_.append((sh[:, None] * np.array(col))[ok])
    d, q, c = np.concatenate(X_), np.concatenate(q_), np.concatenate(c_); o = np.argsort(-d); q, c = q[o], c[o]
    for dx in (0, 1):
        for dy in (0, 1): x, y = (q[:, 0] + dx * .6).astype(int), (q[:, 1] + dy * .6).astype(int); ok = (x >= 0) & (x < larg) & (y >= 0) & (y < H); I[y[ok], x[ok]] = c[ok]
    return Image.fromarray((np.clip(I, 0, 1) ** g * 255).astype(np.uint8))
def photo(im, b, larg=900, g=.6):
    c = Image.open(FIC[im]).convert("RGB").crop(b); s = larg / (b[2] - b[0]); c = c.resize((larg, int((b[3] - b[1]) * s)), Image.LANCZOS); return Image.fromarray((np.clip(np.asarray(c) / 255., 0, 1) ** g * 255).astype(np.uint8))
FV.unitN = lambda l: np.array([l[0], l[1], l[2]]) / np.linalg.norm(l)
def dense(P, N, lignes=slice(None), kt=3, ka=3):
    P, N = P[lignes], N[lignes]; f = lambda A, k: np.concatenate([A[:-1] * (1 - i / k) + A[1:] * i / k for i in range(k)]); g = lambda A, k: np.concatenate([A * (1 - i / k) + np.roll(A, -1, 1) * i / k for i in range(k)], 1); return g(f(P, kt), ka), g(f(N, kt), ka)
if __name__ == "__main__":
    z = np.load(FV.V + "travail/peau_base.npz"); P0, N0 = z["P"].astype(float), z["N"].astype(float); td = z["td"]; S = []; Pt, Nt = dense(P0, N0, slice(np.searchsorted(td, 8.6), None), 4, 3); Pb, Nb = dense(P0, N0, slice(0, np.searchsorted(td, 8.7)), 2, 2)
    for sx in (1, -1):
        for P, N in ((Pt, Nt), (Pb, Nb)): S.append(((P * [sx, 1, 1]).reshape(-1, 3), (N * [sx, 1, 1]).reshape(-1, 3), (.62, .64, .68)))
    L = []; V_ = (("E", 1, (2850, 1400, 3480, 1840)), ("N", -1, (800, 110, 1080, 420)), ("E", 1, (1840, 1270, 2420, 1800)), ("E", -1, (3850, 1840, 4600, 2550)), ("D", 1, (1200, 1860, 2090, 2370)))
    for im, k, b in V_:
        a, c = photo(im, b, 620), dessine(S, im, k, b, 620); w = Image.new("RGB", (1240, a.size[1])); w.paste(a, (0, 0)); w.paste(c, (620, 0)); L.append(w)
    for i in range(0, len(L), 2): q = L[i:i + 2]; w = Image.new("RGB", (1240, sum(x.size[1] for x in q))); w.paste(q[0], (0, 0)); [w.paste(x, (0, q[0].size[1])) for x in q[1:]]; w.save(Z + "ap%d.png" % (i // 2)); print(w.size)
