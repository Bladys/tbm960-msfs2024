# -*- coding: utf-8 -*-
"""peintre.py : rendu rapide des sieges textures sans Blender (cartes 4K de sortie/texture, travail/noeuds.npz) : ciel, sol clair, soleil doux avec ombres, reflets. python peintre.py nom ox oy oz cx cy cz champ [L H] ; positions dans H (pouces)."""
import sys, json, math, time, re; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np
from PIL import Image
from noyau import raster
import occlusion as OC
Image.MAX_IMAGE_PIXELS = None; Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/"; T = Z + "travail/"


def scene(cotes=(1, -1)):
    A = np.load(T + "noeuds.npz"); J = json.load(open(T + "noeuds.json")); P, U, N = [], [], []
    for j in J:
        n = j["nom"]; v = A[n + "|v"] + np.array(j["pivot"]); fi, fn = A[n + "|fi"], A[n + "|fn"]; uv, no = A[n + "|uv"], A[n + "|n"]; st = np.r_[0, np.cumsum(fn)][:-1]; k3 = np.stack([st, st + 1, st + 2], 1); q = fn == 4; k4 = np.stack([st[q], st[q] + 2, st[q] + 3], 1); k = np.vstack([k3, k4])
        for c in cotes:
            if c not in j["cotes"]: continue
            s = np.array([c, 1, 1.0]); p = (v / 25.4 + np.array([12.3, 0, -140.0])) * s; kk = k if c > 0 else k[:, ::-1]; P.append(p[fi[kk]]); U.append(uv[kk]); N.append((no * s)[kk])
    return np.concatenate(P), np.concatenate(U), np.concatenate(N)


def lit(I, u, v):
    """Lecture lineaire d'une carte (v vers le haut)."""
    H, W = I.shape[:2]; x, y = u * W - .5, (1 - v) * H - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - x0)[:, None], (y - y0)[:, None]; g = lambda i, j: I[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)].astype(np.float32); return (g(x0, y0) * (1 - a) + g(x0 + 1, y0) * a) * (1 - b) + (g(x0, y0 + 1) * (1 - a) + g(x0 + 1, y0 + 1) * a) * b


def rendu(oeil, cible, champ=46, L=1200, H=1200, nom="p", cotes=(1, -1), sur=2, S=None, C=None, soleil=(.35, .75, .55), n_ombre=14):
    t0 = time.time(); P, U, N = S or scene(cotes); C = C or [np.asarray(Image.open(Z + "sortie/texture/CKP_SIEGES_%s.png" % k).convert("RGB")) for k in ("ALBD", "COMP", "NORM")]; o = np.array(oeil, float); f = np.array(cible, float) - o; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); h = np.cross(r, f); W_, H_ = L * sur, H * sur; q = P - o; z = q @ f; x, y = q @ r, q @ h; vu = (z > .5).all(1); P, U, N, z, x, y = (a[vu] for a in (P, U, N, z, x, y)); foc = W_ / 2 / math.tan(math.radians(champ) / 2); sx, sy = W_ / 2 + x / z * foc, H_ / 2 - y / z * foc; m = (sx.max(1) > 0) & (sx.min(1) < W_) & (sy.max(1) > 0) & (sy.min(1) < H_); P, U, N, z, sx, sy = (a[m] for a in (P, U, N, z, sx, sy))
    pix, tr, b1, b2 = raster(np.stack([sx, sy], -1).reshape(-1, 2), np.arange(len(sx) * 3).reshape(-1, 3), H_, W_); iz = 1 / z; w = iz[tr, 0] * (1 - b1 - b2) + iz[tr, 1] * b1 + iz[tr, 2] * b2; B = np.full(H_ * W_, 0.0); np.maximum.at(B, pix, w); k = w >= B[pix] * (1 - 1e-7); pix, tr, b1, b2, w = (a[k] for a in (pix, tr, b1, b2, w)); _, i = np.unique(pix, return_index=True); pix, tr, b1, b2, w = (a[i] for a in (pix, tr, b1, b2, w)); c = np.stack([iz[tr, 0] * (1 - b1 - b2), iz[tr, 1] * b1, iz[tr, 2] * b2], 1) / w[:, None]
    e = lambda A: (A[tr] * c[..., None]).sum(1); p, uv, n = e(P), e(U), e(N); n /= np.linalg.norm(n, axis=1, keepdims=True); d1, d2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; u1, u2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; dt = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]; dt = np.where(np.abs(dt) < 1e-14, 1e-14, dt)[:, None]; tu, tv = (d1 * u2[:, 1:] - d2 * u1[:, 1:]) / dt, (d2 * u1[:, :1] - d1 * u2[:, :1]) / dt; tu, tv = tu[tr], tv[tr]; tu -= n * (tu * n).sum(1, keepdims=True); tu /= np.maximum(np.linalg.norm(tu, axis=1, keepdims=True), 1e-9); bt = np.cross(n, tu); bt *= np.sign((bt * tv).sum(1, keepdims=True) + 1e-12)
    alb, orm, nm = (lit(I, uv[:, 0], uv[:, 1]) for I in C); alb = np.where(alb < 10.3, alb / 255 / 12.92, ((alb / 255 + .055) / 1.055) ** 2.4); nm = nm / 127.5 - 1; nn = tu * nm[:, :1] - bt * nm[:, 1:2] + n * nm[:, 2:]; nn /= np.linalg.norm(nn, axis=1, keepdims=True); V = o - p; V /= np.linalg.norm(V, axis=1, keepdims=True); ao, ru, me = orm[:, 0] / 255, np.maximum(orm[:, 1] / 255, .08), orm[:, 2] / 255
    TT, _, _ = S or scene(cotes); g = np.random.default_rng(1); so = np.array(soleil, float); so /= np.linalg.norm(so); F0 = .04 * (1 - me)[:, None] + alb * me[:, None]; col = np.zeros((len(p), 3)); tl = TT.astype(np.float32)
    ciel = lambda D, r: (np.clip(D[:, 1] * .5 + .5, 0, 1)[:, None] * np.array([.93, .97, 1.04]) + np.clip(.5 - D[:, 1] * .5, 0, 1)[:, None] * np.array([.42, .40, .38])) * .72
    col += alb * (1 - me)[:, None] * ciel(nn, 1) * ao[:, None]; R_ = 2 * (nn * V).sum(1, keepdims=True) * nn - V; nv = np.clip((nn * V).sum(1), .02, 1); fr = F0 + (np.maximum(1 - ru[:, None], F0) - F0) * (1 - nv[:, None]) ** 5; bande = 1 + 1.1 * np.exp(-((R_[:, 1] - .72) / (.10 + .5 * ru)) ** 2) / (1 + 2 * ru); col += fr * ciel(R_, ru) * (np.clip(ao + .1, 0, 1) * bande)[:, None]
    for _ in range(n_ombre):
        l = so + g.normal(size=3) * .10; l /= np.linalg.norm(l); nl = (nn * l).sum(1); ng = (n * l).sum(1); a = np.cross(l, (0, 0, 1.0)); a /= np.linalg.norm(a); b = np.cross(l, a); M = np.stack([a, b, l], 1); t2 = tl @ M; lo, hi = t2.reshape(-1, 3).min(0)[:2] - .2, t2.reshape(-1, 3).max(0)[:2] + .2; res = float((hi - lo).max()) / 1500; w2, h2 = np.ceil((hi - lo) / res).astype(int) + 1; Zb = OC.profondeur((t2[..., :2] - lo) / res, t2[..., 2], h2, w2).reshape(h2, w2); q = p @ M; s = Zb[np.clip(((q[:, 1] - lo[1]) / res).astype(int), 0, h2 - 1), np.clip(((q[:, 0] - lo[0]) / res).astype(int), 0, w2 - 1)] <= q[:, 2] + .05 + res * 3 / np.maximum(ng, .15); hh = l + V; hh /= np.linalg.norm(hh, axis=1, keepdims=True); nh = np.clip((nn * hh).sum(1), 0, 1); a2 = ru ** 4; D_ = a2 / (np.pi * (nh ** 2 * (a2 - 1) + 1) ** 2); sp = D_ * .25 / np.maximum(nv * .8 + .2, .1); col += ((alb * (1 - me)[:, None] + F0 * np.minimum(sp, 40)[:, None]) * (np.clip(nl, 0, 1) * s * (ng > 0) * (1.55 / n_ombre))[:, None]) * np.array([1.05, 1.0, .93])
    I = np.empty((H_ * W_, 3)); I[:] = (.50, .53, .55); I[pix] = col; I = I.reshape(H, sur, W_ // sur, sur, 3).mean((1, 3)); I = I * 1.02; I = np.clip((I * (2.51 * I + .03)) / (I * (2.43 * I + .59) + .14), 0, 1) ** (1 / 2.2) if False else np.clip(I / (1 + .18 * np.maximum(I - .6, 0)), 0, 1) ** (1 / 2.2); Image.fromarray((I * 255).astype(np.uint8)).save(T + "pe_%s.jpg" % nom, quality=94); print("ecrit pe_%s.jpg  %.0f s" % (nom, time.time() - t0), flush=True)


VUES = dict(avant=((-14, 16, -92), (6.5, 2, -139), 34), arriere=((-2, 26, -172), (9, 6, -140), 44), oeil=((11.4, 25.2, -135), (-11, 4, -133), 62), ensemble=((-1, 34, -84), (0, 2, -141), 46), chauffe=((4, 4, -112), (9.5, -8, -125), 30), boucle=((8, 12, -122), (12.3, -4.4, -136.1), 26), masque=((2, 24, -132), (-17.5, 27, -150), 40), dessous=((-2, -9, -108), (11, -12, -134), 44), droite=((-2, 26, -118), (-13, 8, -142), 46), tete=((2, 30, -122), (11.5, 23, -146), 34))
if __name__ == "__main__":
    S = scene(); C = [np.asarray(Image.open(Z + "sortie/texture/CKP_SIEGES_%s.png" % k).convert("RGB")) for k in ("ALBD", "COMP", "NORM")]
    for v in sys.argv[1:] or ["avant"]: rendu(*VUES[v], nom=v, S=S, C=C)
