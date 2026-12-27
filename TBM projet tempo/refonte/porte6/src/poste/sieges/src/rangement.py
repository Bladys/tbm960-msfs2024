# -*- coding: utf-8 -*-
"""rangement.py : range les ilots uniques dans la texture 4096, sans Blender. Chaque ilot est une forme pleine (grille de cases de 4 pixels) posee au plus bas ou elle entre, dans quatre orientations ; l'echelle commune est la plus grande qui tienne.
Rend ilot -> (A 2x2, t) : mm du depliage -> texture 0..1 (v vers le haut)."""
import json, math, os, time
import numpy as np
from scipy.fft import rfft2, irfft2, next_fast_len
from scipy.ndimage import binary_dilation
from noyau import raster
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"
TX, CASE = 4096, 4; G = TX // CASE; BORD = 1              # cases ; une case de marge au bord de la texture


def uniques(N):
    """ilot -> (triangles (n,3,2) en mm, densite) ; un seul lot par ilot."""
    vus, O = {}, {}
    for n in N:
        for l in n.lots:
            for f, uv, il, d in zip(l["f"], l["uv"], l["il"], l["d"]):
                k = (id(n), id(l))
                if vus.setdefault(il, k) != k: continue
                u = np.asarray(uv, float); O.setdefault(il, ([], d))[0].extend([u[[0, i, i + 1]] for i in range(1, len(u) - 1)])
    return {il: (np.array(t), d) for il, (t, d) in O.items()}


def _hull(P):
    P = np.unique(np.round(P, 6), axis=0); P = P[np.lexsort((P[:, 1], P[:, 0]))]
    if len(P) < 3: return P
    def demi(Q):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    return np.array(demi(P)[:-1] + demi(P[::-1])[:-1])


def redresse(T_):
    """Angle qui donne le plus petit rectangle ; 0 si le gain est mince."""
    H = _hull(T_.reshape(-1, 2)); best = (np.prod(np.ptp(H, axis=0)), 0.0)
    for a, b in zip(H, np.roll(H, -1, 0)):
        d = b - a
        if np.hypot(*d) < 1e-6: continue
        t = -math.atan2(d[1], d[0]); t = (t + math.pi / 4) % (math.pi / 2) - math.pi / 4; c, s = math.cos(t), math.sin(t); ar = np.prod(np.ptp(H @ np.array([[c, s], [-s, c]]), axis=0))
        if ar < best[0] * .97: best = (ar, t)
    return best[1]


def forme(tri, ech, marge=1):
    """Cases touchees par l'ilot (tri en mm deja tourne, ech px/mm), elargies de marge cases."""
    p = tri.reshape(-1, 2) * ech / CASE; o = p.min(0); p = p - o; w, h = np.ceil(p.max(0) + 1e-6).astype(int) + 1; k = 3; q = p * k; px, *_ = raster(q, np.arange(len(q)).reshape(-1, 3), h * k, w * k); M = np.zeros(h * k * w * k, bool); M[px] = True; M = M.reshape(h, k, w, k).any((1, 3)); t = p.reshape(-1, 3, 2)
    for i in range(3):
        a, b = t[:, i], t[:, (i + 1) % 3]; n = max(2, int(np.ceil(np.abs(b - a).max() * 2.2))); s = np.linspace(0, 1, n)[:, None, None]; e = (a + (b - a) * s).reshape(-1, 2).astype(int); M[np.minimum(e[:, 1], h - 1), np.minimum(e[:, 0], w - 1)] = True
    M = np.pad(M, marge); M = binary_dilation(M, np.ones((3, 3), bool), iterations=marge) if marge else M; return M, o * CASE - marge * CASE


def essai(I, ech, gros=70, bavard=False):
    """I : [(nom, tri tournes, densite)] tries. Rend les places ou None."""
    occ = np.zeros((G, G), np.float32); occ[:BORD] = 1; occ[-BORD:] = 1; occ[:, :BORD] = 1; occ[:, -BORD:] = 1; L = next_fast_len(G); O = {}; plein = 0
    for r, (nom, tri, d) in enumerate(I):
        M, o = forme(tri, ech * d); best = None; plein += M.sum()
        if plein > G * G * .97: return None
        fft = r < gros and M.sum() > 60; Fo = rfft2(occ, (L, L), workers=4) if fft else None; S = None
        for q in range(4):
            m = np.rot90(M, q); h, w = m.shape
            if h > G or w > G: continue
            if fft: c = irfft2(Fo * np.conj(rfft2(m.astype(np.float32), (L, L), workers=4)), (L, L), workers=4)[:G - h + 1, :G - w + 1] < .5
            else:
                if q > 1: continue
                if S is None: S = np.pad(np.cumsum(np.cumsum(occ, 0, dtype=np.float64), 1), ((1, 0), (1, 0)))
                c = S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w] < .5
            j = c.any(1)
            if not j.any(): continue
            y = int(np.argmax(j)); x = int(np.argmax(c[y])); note = (y + h, x + w) if fft else (y + h, x)
            if best is None or note < best[0]: best = (note, q, x, y, m)
        if best is None:
            if bavard: print("   refuse a l'ilot", r, nom, M.shape)
            return None
        _, q, x, y, m = best; h, w = m.shape; occ[y:y + h, x:x + w] = np.maximum(occ[y:y + h, x:x + w], m); O[nom] = (q, x, y, M.shape, o)
    return O, float(occ.mean())


def range_tout(N, fichier=T + "rangement.json"):
    t0 = time.time(); U = uniques(N); I = []; R = {}
    for il, (t, d) in U.items(): a = redresse(t); c, s = math.cos(a), math.sin(a); R[il] = np.array([[c, -s], [s, c]]); I.append((il, t @ R[il].T, d))
    cle = lambda x: -max(np.ptp(x[1].reshape(-1, 2), axis=0)) * x[2] * (np.ptp(x[1].reshape(-1, 2), axis=0).min() * x[2]) ** .35; I.sort(key=cle); ar = sum(float(np.abs(np.cross(np.c_[t[:, 1] - t[:, 0], np.zeros(len(t))], np.c_[t[:, 2] - t[:, 0], np.zeros(len(t))])[:, 2]).sum()) / 2 * d * d for _, t, d in I); hi = math.sqrt(TX * TX / ar) * 1.25; lo = hi * .5; ok = None
    dep = float(os.environ.get("ECHELLE", 0)); nb = int(os.environ.get("ESSAIS", 9))      # ECHELLE=4.0 ESSAIS=4 : part d'une echelle connue, pour un PC charge
    for k in range(nb):
        e = (min(hi, ok[0] * 1.03) if dep and ok and hi > ok[0] * 1.06 else (lo + hi) / 2) if k else (dep or hi * .78); r = essai(I, e)
        if r: ok, lo = (e, r), e
        else: hi = e
        print("   echelle %.3f px/mm : %s  (%.0f s)" % (e, "tient, %.0f %% occupe" % (100 * r[1]) if r else "non", time.time() - t0), flush=True)
        if hi / lo < 1.006 and ok: break
    e, (P, occ) = ok; O = {}
    for il, tri, d in I:
        q, x, y, (h, w), o = P[il]; s = e * d; A = R[il] * s; t = -o                                  # px dans la forme non tournee, coin de la forme a l'origine
        for _ in range(q): A = np.array([[0, 1.0], [-1, 0]]) @ A; t = np.array([t[1], w * CASE - t[0]]); h, w = w, h      # rot90 : (x, y) -> (y, w - x)
        t = t + np.array([x, y]) * CASE; O[il] = (A / TX, t / TX)
    json.dump({k: [A.tolist(), t.tolist()] for k, (A, t) in O.items()}, open(fichier, "w")); print("ilots %d ; %.2f px/mm au poids 1 ; %.0f %% de la texture occupee marges comprises ; %.0f s" % (len(I), e, 100 * occ, time.time() - t0), flush=True); return O


def relit(fichier=T + "rangement.json"): return {k: (np.array(a), np.array(t)) for k, (a, t) in json.load(open(fichier)).items()}
