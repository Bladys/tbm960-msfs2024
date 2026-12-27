# -*- coding: utf-8 -*-
"""apercu.py : images rapides sans Blender (lancer de rayons de l'atelier du poste), pour juger les formes."""
import os, subprocess, sys, numpy as np
sys.dont_write_bytecode = True
from PIL import Image
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/"; EXE = D + "vue/rayons.exe"
COUL = dict(creme=(212, 207, 194), beige=(200, 182, 160), cuir=(196, 176, 152), moquette=(92, 80, 70), noir=(42, 41, 44), noir_mat=(30, 29, 32), casquette=(36, 35, 39), joint=(24, 24, 26), alu=(190, 190, 188), chrome=(210, 212, 214), rouge=(200, 20, 34), jaune=(200, 181, 20), blanc=(228, 226, 220), verre=(150, 170, 160), gris=(120, 120, 122), gravure=(230, 230, 230), provisoire=(120, 112, 100), or_=(180, 150, 80), noir_brillant=(28, 28, 30), couture=(232, 226, 210), noir_satin=(34, 34, 36), rouge_vif=(206, 24, 40), acier=(186, 184, 180), CKP_VERRE=(120, 128, 132))
def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def camera(o, v, g, haut=(0, 1, 0)):
    o, v = np.asarray(o, float), np.asarray(v, float); a = v - o; a /= np.linalg.norm(a); r = np.cross(a, haut); r /= np.linalg.norm(r); return np.r_[o, a, r, g].astype(np.float32)
def camera_photo(k):
    import cam as K; w, h = K.photo(k).size; c = K.CAMS[k]; o, d = K.rayon(k, [(c[7], c[8]), (c[7] + 100, c[8])]); a = d[0]; r = d[1] - a * (d[1] @ a); r /= np.linalg.norm(r); return np.r_[o, a, r, h / 2 / c[6]].astype(np.float32), (c[7] - w / 2) / (h / 2), (c[8] - h / 2) / (h / 2), w / h
def image(tri, K, L, H, nom="v"):
    """tampon de profondeur en numpy (lu.trame du socle) : quelques secondes. Rend, par pixel : triangle (-1 : rien), u, v, distance."""
    sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); import lu
    o, a, r, g = [np.asarray(x, float) for x in (K[:3], K[3:6], K[6:9])] + [float(K[9])]; h = np.cross(r, a); T = np.asarray(tri, float) - o; A = np.stack([T @ r, T @ h, T @ a], -1); B, idx = lu._coupe(A, .15); z = B[:, :, 2]; X_, Y_ = (B[:, :, 0] / z / (g * L / H) + 1) * L / 2, (1 - B[:, :, 1] / z / g) * H / 2; q = (X_.max(1) > 0) & (X_.min(1) < L) & (Y_.max(1) > 0) & (Y_.min(1) < H); idx, X_, Y_, z = idx[q], X_[q], Y_[q], z[q]; p, w, t = lu.trame(X_, Y_, 1 / z, L, H); s = np.argsort(w, kind="stable"); R = np.full(L * H, -1); R[p[s]] = idx[t[s]]; X = np.zeros((L * H, 4), np.float32); X[:, 0] = R; ok = np.flatnonzero(R >= 0); Q = T[R[ok]]
    yy, xx = np.divmod(ok, L); d = a + r * (((xx + .5) / L * 2 - 1) * g * L / H)[:, None] + h * ((1 - (yy + .5) / H * 2) * g)[:, None]; e1, e2 = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; pp = np.cross(d, e2); det = (e1 * pp).sum(1); det = np.where(np.abs(det) < 1e-14, 1e-14, det); s_ = -Q[:, 0]; u = (s_ * pp).sum(1) / det; qq = np.cross(s_, e1); v = (d * qq).sum(1) / det; X[ok, 1] = np.clip(u, 0, 1); X[ok, 2] = np.clip(v, 0, 1); X[ok, 3] = (e2 * qq).sum(1) / det * np.linalg.norm(d, axis=1); return X.reshape(H, L, 4)
def image_rayons(tri, K, L, H, nom="v"):
    t = D + "vue_%s_%d" % (nom, os.getpid()); open(t + ".tri", "wb").write(np.int32(len(tri)).tobytes() + tri.reshape(-1, 9).astype(np.float32).tobytes()); np.zeros(len(tri), np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(1).tobytes() + K.tobytes())
    p = subprocess.run([EXE, "image", t + ".tri", t + ".drap", t + ".im", t + ".cam", "%dx%d" % (L, H), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr
    X = np.fromfile(t + ".im", np.float32).reshape(H, L, 4).copy()
    for e in (".tri", ".drap", ".cam", ".im"): os.remove(t + e)
    return X
def rend(M, K, L=1400, H=900, fichier="v.png", ciel=(.75, .82, .92), deux=False, lisse=50, ss=1):
    """M : liste (sommets, faces quad ou tri, couleur sRVB). Faces vues de dos en magenta."""
    P, T_, C, N = [], [], [], []; n0 = 0
    for v, f, c in M:
        t = f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); g = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-9; t, g = t[ok], g[ok]; vn = np.zeros_like(v)
        _, u = np.unique(np.round(v, 4), axis=0, return_inverse=True); u = u.ravel(); acc = np.zeros((u.max() + 1, 3))
        for i in range(3): np.add.at(acc, u[t[:, i]], g)
        gn = g / np.linalg.norm(g, axis=1)[:, None]; nn = acc[u[t]]; nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-12; raide = (nn * gn[:, None]).sum(2) < np.cos(np.radians(lisse)); nn[raide] = np.broadcast_to(gn[:, None], nn.shape)[raide]; P.append(v[t]); N.append(nn); C.append(np.tile(lin(c), (len(t), 1)))
    P, N, C = np.concatenate(P), np.concatenate(N), np.concatenate(C); L_, H_ = L * ss, H * ss; X = image(P, K, L_, H_); t = X[..., 0].astype(int).ravel(); u, v = X[..., 1].ravel(), X[..., 2].ravel(); ok = t >= 0; T0 = t[ok]; w = np.c_[1 - u - v, u, v][ok]; n = np.einsum("pk,pkc->pc", w, N[T0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    o, a, r, g = K[:3], K[3:6], K[6:9], K[9]; h = np.cross(r, a); yy, xx = np.mgrid[0:H_, 0:L_]; V = a + r * (((xx + .5) / L_ * 2 - 1) * g * L_ / H_)[..., None] + h * ((1 - (yy + .5) / H_ * 2) * g)[..., None]; V = (V / np.linalg.norm(V, axis=2)[..., None]).reshape(-1, 3)[ok]; gn = np.cross(P[T0, 1] - P[T0, 0], P[T0, 2] - P[T0, 0]); dos = (gn * V).sum(1) > 0
    so = np.array([.35, .55, .75]); so /= np.linalg.norm(so); e = .30 + .28 * n[:, 1] + .35 * np.clip(n @ so, 0, 1) + .50 * np.clip(-(n * V).sum(1), 0, 1); col = C[T0] * np.clip(e, .06, None)[:, None]; col[dos] = (.8, 0, .5) if not deux else col[dos]
    I = np.tile(np.array(ciel, float), (H_ * L_, 1)); I[ok] = col; I = np.clip(I, 0, 1) ** (1 / 2.2); I = (I.reshape(H_, L_, 3) * 255).astype(np.uint8); im = Image.fromarray(I); im = im.resize((L, H), Image.LANCZOS) if ss > 1 else im; im.save(fichier); return X
def mailles(NAPPES, haute=False, k=None):
    o = []
    for n in NAPPES:
        if getattr(n, "haut_seul", False) and not haute: continue
        v, f = n.maille(haute, k)
        if isinstance(n.fin, str): o.append((v, f, COUL.get(n.fin, (200, 100, 200)))); continue
        m = n.finitions(haute, k)
        for c in np.unique(m): g = f[m == c]; u, r = np.unique(g, return_inverse=True); o.append((v[u], r.reshape(g.shape), COUL.get(str(c), (200, 100, 200))))
    return o
OEIL = (11.4, 25.2, -135.0)
def vues(NAPPES, noms, prefixe="images/v1_", haute=False, k=None, ss=1, extra=()):
    V = dict(oeil=(OEIL, (6.0, 13, -100), .62), face=((0, 21, -152), (0, 14, -112), .75), droite=((8, 22, -138), (-22, 4, -124), .62), gauche=((-6, 22, -140), (24, 8, -128), .62), haut=((0, 8, -140), (0, 33, -128), .8), arriere=((0, 14, -112), (0, 14, -150), .9), porte=((2, 12, -132), (24, 8, -130), .7), casq=((9, 26, -134), (4, 20, -112), .4), droite2=((-2, 14, -140), (-22, 2, -122), .5), montant=((4, 24, -140), (-16, 26, -124), .55))
    M = mailles(NAPPES, haute, k) + list(extra)
    for n in noms:
        if n == "photoD": K, _, _, r = camera_photo("D"); rend(M, K, 1500, int(1500 / r), D + prefixe + "photoD.png", ss=ss); continue
        o, v, g = V[n]; rend(M, camera(o, v, g), 1400, 900, D + prefixe + n + ".png", ss=ss)
