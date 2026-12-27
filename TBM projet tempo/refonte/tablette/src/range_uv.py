# -*- coding: utf-8 -*-
"""Range serre les ilots du depliage de la tablette (uv_tablette.npz), sans Blender : chaque ilot prend, parmi quatre orientations, la place libre qui touche le plus ses voisins, trous des anneaux compris.
python range_uv.py <dossier travail> [grille=1024] [vise=.80] [fils=4] [apercu=<image.png>]"""
import os, pickle, sys, time
import numpy as np
from scipy import fft as FT, ndimage as ND
T = sys.argv[1]; O = dict(a.split("=", 1) for a in sys.argv[2:]); G = int(O.get("grille", 1024)); VISE = float(O.get("vise", .80)); FILS = int(O.get("fils", 4)); T0 = time.time(); Z = pickle.load(open(os.path.join(T, "a_cuire.pkl"), "rb")); TX, CP, RANG = Z["planche"]; N3 = ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"); f = os.path.join(T, "uv_tablette.npz"); U = dict(np.load(f)); SUR = 4      # sous-points par case


def composantes(q, a):
    """numero d'ilot par triangle : deux triangles qui partagent un point UV sont du meme ilot"""
    k = np.round(q.reshape(-1, 2) * TX * 8).astype(np.int64); _, inv = np.unique(np.c_[np.full(len(k), a), k], axis=0, return_inverse=True); inv = inv.reshape(-1, 3); p = np.arange(inv.max() + 1)
    def tete(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for t in inv:
        r = tete(t[0])
        for j in t[1:]: p[tete(j)] = r
    return np.array([tete(t[0]) for t in inv])


def densites(n):
    """finesse voulue par triangle : la tranche et le tour du verre se lisent a 50 cm ; le dos uni et le dedans des ventouses se voient de plus loin, a travers la vitre"""
    nom = np.array(Z["noms"])[Z["basse"][n][3]]; mat = [list(Z["pal"])[int(a)] for a in Z["basse"][n][2][:, 0, 0] * TX // CP]; d = np.ones(len(nom))
    d[["skirt" in x for x in nom]] = .62; d[["Shell" in x or "Crossbar" in x or "Bridge" in x for x in nom]] = .85; d[[x == "coque" for x in nom]] = 1.14; d[[x == "coque" and m.startswith("Back") for x, m in zip(nom, mat)]] = .80; return d


cr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; I = []                                                       # (noeud, triangles, uv en pixels centres)
for a, n in enumerate(N3):
    q = U[n + "_U"].astype(float); c = composantes(q, a); V = U[n + "_V"]; b3 = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1); D = densites(n)
    for k in np.unique(c): t = np.nonzero(c == k)[0]; p = q[t] * TX; b2 = np.abs(cr(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])).sum(); I.append([n, t, p * np.sqrt(b3[t].sum() / max(b2, 1e-12)) * 3000 * np.average(D[t], weights=b3[t] + 1e-15)])      # meme echelle partout, 3 px/mm au depart
aire = lambda p: np.abs(cr(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])).sum() / 2
for e in I:                                                  # chaque ilot est redresse sur son plus petit rectangle
    p = e[2].reshape(-1, 2); c = p.mean(0); b = None
    for d in np.radians(np.arange(0, 90, 3.)):
        R = np.array([[np.cos(d), -np.sin(d)], [np.sin(d), np.cos(d)]]); w = np.ptp((p - c) @ R.T, axis=0).prod(); b = (w, R) if b is None or w < b[0] * .995 else b
    q = (p - c) @ b[1].T; e[2] = (q - q.min(0)).reshape(-1, 3, 2)
AI = np.array([aire(e[2]) for e in I]); ordre = np.argsort(-np.array([np.ptp(e[2].reshape(-1, 2), axis=0).max() * 3 + np.sqrt(a) for e, a in zip(I, AI)])); print("%d ilots, %.0f %% de la planche avant rangement ; %.0f s" % (len(I), 100 * AI.sum() / TX ** 2, time.time() - T0), flush=True); CEL = TX / G


def masque(p, marge=1.0):
    """cases touchees par l'ilot, elargi de <marge> pixels"""
    h, w = (np.ceil((np.ptp(p.reshape(-1, 2), axis=0)[::-1] + 2 * marge) / CEL).astype(int) + 1); g = np.zeros((h * SUR, w * SUR), bool); e = CEL / SUR; m = marge / e
    for t in p:
        t = t / e + m; x0, y0 = np.floor(t.min(0) - m - 1).astype(int); x1, y1 = np.ceil(t.max(0) + m + 1).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, w * SUR), min(y1, h * SUR); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); s = np.sign(cr(t[1] - t[0], t[2] - t[0])) or 1; ok = np.ones(X.shape, bool)
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]; l = np.hypot(*(b - a)) + 1e-9; ok &= s * ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / l >= -m - .5
        g[y0:y1, x0:x1] |= ok
    g = g.reshape(h, SUR, w, SUR).any((1, 3)); return g[: np.nonzero(g.any(1))[0].max() + 1, : np.nonzero(g.any(0))[0].max() + 1]


def tourne(p, r):
    """quart de tour r fois, ramene au coin"""
    q = p.reshape(-1, 2)
    for _ in range(r): q = np.stack([-q[:, 1], q[:, 0]], 1)
    return (q - q.min(0)).reshape(-1, 3, 2)


def range_(s):
    OC = np.zeros((G, G), bool); OC[: int(np.ceil((RANG + 2) / CEL))] = True; P = {}; yy, xx = np.mgrid[0:G, 0:G]; pente = (yy + .35 * xx) / G * .10
    for j, i in enumerate(ordre):
        E = OC.astype(np.float32); C = np.ones((G + 2, G + 2), np.float32); C[1:-1, 1:-1] = E; M = [masque(tourne(I[i][2] * s, r)) for r in range(4)]; g = max(max(m.shape) for m in M); taille = FT.next_fast_len(G + g + 4); FO, FC = FT.rfft2(E, (taille, taille), workers=FILS), FT.rfft2(C, (taille, taille), workers=FILS); mieux = None
        for r, m in enumerate(M):
            h, w = m.shape
            if h > G or w > G: continue
            v = FT.irfft2(FO * np.conj(FT.rfft2(m.astype(np.float32), (taille, taille), workers=FILS)), (taille, taille), workers=FILS)[: G - h + 1, : G - w + 1]; libre = v < .5
            if not libre.any(): continue
            b = ND.binary_dilation(np.pad(m, 1), np.ones((3, 3), bool)); b[1:-1, 1:-1] &= ~m; t = FT.irfft2(FC * np.conj(FT.rfft2(b.astype(np.float32), (taille, taille), workers=FILS)), (taille, taille), workers=FILS)[: G - h + 1, : G - w + 1] / b.sum(); t = np.where(libre, t - pente[: G - h + 1, : G - w + 1], -9); k = np.unravel_index(np.argmax(t), t.shape)
            if mieux is None or t[k] > mieux[0]: mieux = (t[k], r, k, m)
        if mieux is None: return None, j
        _, r, (y, x), m = mieux; OC[y:y + m.shape[0], x:x + m.shape[1]] |= m; P[i] = (r, x * CEL, y * CEL)
    return P, len(ordre)


s = np.sqrt(VISE * (TX * (TX - RANG)) / AI.sum()); marge = 1.0
while True:
    P, j = range_(s); print("  echelle %.3f, remplie a %.1f %% : %s ; %.0f s" % (s, 100 * AI.sum() * s * s / TX ** 2, "tient" if P else "arrete a l'ilot %d (%.2f %% de l'aire restait)" % (j, 100 * AI[ordre[j:]].sum() / AI.sum()), time.time() - T0), flush=True)
    if P: break
    s *= np.clip(1 - .33 * AI[ordre[j:]].sum() / AI.sum(), .965, .992)
for i, (r, x, y) in P.items(): n, t, p = I[i]; U[n + "_U"][t] = (tourne(p * s, r) + (x + marge, y + marge)) / TX
a3 = a2 = 0.0
for n in N3:
    V, u = U[n + "_V"], U[n + "_U"]; b3 = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; b2 = np.abs(cr(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0])) / 2; a3 += b3.sum(); a2 += b2.sum(); ok = b3 > 1e-8; print("  %-12s %.2f px/mm (mediane)" % (n, np.median(np.sqrt(b2[ok] / b3[ok])) * TX / 1000)); assert u.min() >= 0 and u.max() <= 1, (n, u.min(), u.max())
np.savez(f, **U); print("rangement : planche remplie a %.0f %%, %.2f px/mm en %d ; %.0f s" % (100 * a2, np.sqrt(a2 / a3) * TX / 1000, TX, time.time() - T0))
if "apercu" in O:
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1400, 1400), (20, 20, 22)); d = ImageDraw.Draw(im); g = np.random.default_rng(3); nom = Z["noms"]; col = {}
    for n in N3:
        for t, k in zip(U[n + "_U"], Z["basse"][n][3]): d.polygon([tuple(p * 1400) for p in t], fill=col.setdefault(k, tuple(int(x) for x in g.integers(70, 240, 3))))
    im.save(O["apercu"])
