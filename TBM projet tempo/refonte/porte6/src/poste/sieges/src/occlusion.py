# -*- coding: utf-8 -*-
"""occlusion.py (Python de l'atelier, sans Blender) : occlusion ambiante des sieges, des rails et du masque. Pour chaque groupe de pixels, 144 directions ; dans chacune, une carte de profondeur parallele de tout ce qui peut faire de l'ombre. Ecrit travail/ao.npy (2048)."""
import sys, time, math
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender
import numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"


def triangles(N):
    V, k = [], []
    for n in N:
        for l in n.lots:
            for f in l["f"]:
                for j in range(1, len(f) - 1): V.append(l["v"][[f[0], f[j], f[j + 1]]])
    return np.array(V, np.float32)


def rect(o, a, b): o, a, b = map(np.asarray, (o, a, b)); return np.array([[o, o + a, o + a + b], [o, o + a + b, o + b]], np.float32)


def fibonacci(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; p = math.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - z * z); return np.stack([r * np.cos(p), r * np.sin(p), z], 1)


def profondeur(p, z, H, W):
    """Carte de profondeur (la plus grande valeur gagne) de triangles p (n,3,2) en pixels, z (n,3) : par lignes puis par pixels, sans rien tester en trop."""
    B = np.full(H * W, -1e9, np.float32); y = p[..., 1]; r0 = np.maximum(np.ceil(y.min(1) - .5), 0).astype(np.int64); r1 = np.minimum(np.floor(y.max(1) - .5), H - 1).astype(np.int64); n = np.maximum(r1 - r0 + 1, 0); d = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1]); n[np.abs(d) < 1e-9] = 0; t = np.repeat(np.arange(len(p)), n)
    if not len(t): return B
    k = np.arange(len(t)) - np.repeat(np.r_[0, np.cumsum(n)[:-1]], n); l = r0[t] + k; yc = l + .5; g = np.full(len(t), np.inf); h = np.full(len(t), -np.inf)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        ya, yb, xa, xb = y[t, a], y[t, b], p[t, a, 0], p[t, b, 0]; dy = yb - ya; ok = np.abs(dy) > 1e-9; w = np.where(ok, (yc - ya) / np.where(ok, dy, 1), -1); v = ok & (w >= -1e-7) & (w <= 1 + 1e-7); x = xa + w * (xb - xa); g = np.where(v, np.minimum(g, x), g); h = np.where(v, np.maximum(h, x), h)
    v = np.isfinite(g) & np.isfinite(h); g, h = np.where(v, g, 0), np.where(v, h, -5); i0 = np.maximum(np.ceil(g - .5), 0).astype(np.int64); i1 = np.minimum(np.floor(h - .5), W - 1).astype(np.int64); m = np.maximum(i1 - i0 + 1, 0); r = np.repeat(np.arange(len(t)), m)
    if not len(r): return B
    c = np.arange(len(r)) - np.repeat(np.r_[0, np.cumsum(m)[:-1]], m) + i0[r]; f = t[r]; dd = np.where(np.abs(d) < 1e-9, 1, d); gx = ((z[:, 1] - z[:, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (z[:, 2] - z[:, 0]) * (p[:, 1, 1] - p[:, 0, 1])) / dd; gy = ((z[:, 2] - z[:, 0]) * (p[:, 1, 0] - p[:, 0, 0]) - (z[:, 1] - z[:, 0]) * (p[:, 2, 0] - p[:, 0, 0])) / dd; o = z[:, 0] - gx * p[:, 0, 0] - gy * p[:, 0, 1]; np.maximum.at(B, l[r] * W + c, (o[f] + gx[f] * (c + .5) + gy[f] * yc[r]).astype(np.float32)); return B


def visible(P, N, TRI, nd=110, taille=700, bavard=""):
    """Part du ciel vue par chaque point (P mm, N unitaire), ponderee par le cosinus."""
    t0 = time.time(); num = np.zeros(len(P), np.float32); den = np.zeros(len(P), np.float32); g = np.random.default_rng(2)
    for d in fibonacci(nd):
        c = (N @ d.astype(np.float32)); k = np.nonzero(c > .02)[0]
        if not len(k): continue
        a = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); w = g.random() * math.pi; a, b = a * math.cos(w) + b * math.sin(w), b * math.cos(w) - a * math.sin(w); B = np.stack([a, b, d], 1).astype(np.float32); q = P[k] @ B; lo, hi = q[:, :2].min(0) - 1, q[:, :2].max(0) + 1; res = max(float((hi - lo).max()) / taille, .22); W, H = np.ceil((hi - lo) / res).astype(int) + 1; t = TRI @ B; m = (t[..., :2].max(1) > lo).all(1) & (t[..., :2].min(1) < hi).all(1) & (t[..., 2].max(1) > q[:, 2].min()); t = t[m]; z = profondeur(((t[..., :2] - lo) / res).astype(np.float64), t[..., 2].astype(np.float64), H, W) if len(t) else np.full(H * W, -1e9, np.float32)
        x = np.clip(((q[:, 0] - lo[0]) / res).astype(np.int64), 0, W - 1); y = np.clip(((q[:, 1] - lo[1]) / res).astype(np.int64), 0, H - 1); biais = .5 + res * (.8 + 1.6 * np.minimum(np.sqrt(1 - np.minimum(c[k], 1) ** 2) / np.maximum(c[k], .12), 6)); v = z[y * W + x] <= q[:, 2] + biais; num[k] += c[k] * v; den[k] += c[k]
    if bavard: print("  groupe %s : %d points, %d triangles, %.0f s, moyenne %.2f" % (bavard, len(P), len(TRI), time.time() - t0, float((num / np.maximum(den, 1e-6)).mean())), flush=True)
    return num / np.maximum(den, 1e-6)


def tout(groupes=None):
    import construire as K, pose_masque as PM
    from scipy.interpolate import RegularGridInterpolator
    K.finitions(); S = triangles(K.siege() + K.rails()); M = triangles(K.masques() + K.casque()); sol = rect((-1500, -396.6, -1500), (3000, 0, 0), (0, 0, 3000)); P, N, g = (np.load(T + "peint_%s.npy" % k, mmap_mode="r") for k in ("P", "N", "g")); c = PM.cadre(); o = c[:3, 3]; u_, v_, w_ = c[:3, 0], c[:3, 1], c[:3, 2]; mur = np.concatenate([rect(o + u_ * a + v_ * b - w_ * 1.5, u_ * l, v_ * h) for a, b, l, h in ((-600, 74, 1200, 500), (-600, -574, 1200, 500), (-600, -74, 505, 148), (256, -74, 344, 148))]).astype(np.float32); G = np.asarray(g)
    for i in sorted(set(np.unique(G)) - {0}):
        if groupes and i not in groupes: continue
        y, x = np.nonzero(G == i)
        if i in (1, 2, 3): k = (y % 2 == 0) & (x % 2 == 0); y, x = y[k], x[k]          # cuir : un point sur quatre suffit, l'ombre y est douce
        p, n = np.asarray(P[y, x], np.float32), np.asarray(N[y, x], np.float32) / 127; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); seat = i not in (12, 13); tri = np.concatenate([S, sol]) if seat else np.concatenate([M, mur]); tri = np.concatenate([triangles(K.rails()), sol]) if i == 14 else tri          # les rails sont vus sans le siege, qui glisse dessus
        a = visible(p, n, tri, bavard=str(i))
        if i in (1, 2, 3, 5, 6, 9): m = np.array([-1, 1, 1], np.float32); b = visible(p * m, n * m, tri, bavard=str(i) + " miroir"); a = .72 * np.maximum(a, b) + .28 * np.minimum(a, b)
        np.savez(T + "ao_%d.npz" % i, y=y.astype(np.int16), x=x.astype(np.int16), a=np.clip(a * 255, 0, 255).astype(np.uint8))


def reunit():
    """Reunit les groupes ; le cuir calcule a un point sur quatre est etale sur ses voisins, sans deborder d'un ilot."""
    import scipy.ndimage as nd
    G = np.load(T + "peint_g.npy"); som = np.zeros(G.shape, np.float32); pds = np.zeros(G.shape, np.float32)
    for i in sorted(set(np.unique(G)) - {0}):
        d = np.load(T + "ao_%d.npz" % i); a = np.zeros(G.shape, np.float32); w = np.zeros(G.shape, np.float32); a[d["y"], d["x"]] = d["a"] / 255.0; w[d["y"], d["x"]] = 1; s = 1.5 if i in (1, 2, 3) else 1.0; A, W = nd.gaussian_filter(a, s), nd.gaussian_filter(w, s); k = G == i; r = np.where(W > 1e-4, A / np.maximum(W, 1e-4), 1); som[k] = r[k]
    np.save(T + "ao.npy", (np.clip(som, 0, 1) * 255).round().astype(np.uint8)); print("occlusion reunie, moyenne %.2f" % float(som[G > 0].mean()))


if __name__ == "__main__":
    if sys.argv[1:] == ["reunit"]: reunit()
    else: t0 = time.time(); tout([int(a) for a in sys.argv[1:]] or None); print("occlusion : %.0f s" % (time.time() - t0))
