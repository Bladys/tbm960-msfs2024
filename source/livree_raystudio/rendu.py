# -*- coding: utf-8 -*-
"""Rendu texture sans carte graphique (rayons_rs.exe, 4 fils, priorite inactive), adapte de allege/photo.py : textures 4096 lues avec moyenne sur l'empreinte du pixel (pyramides sur disque),
etiquettes et films transparents poses par-dessus. Calcul par blocs de pixels : peu de memoire."""
import hashlib, os, subprocess
import numpy as np
from PIL import Image
import avion as A

Image.MAX_IMAGE_PIXELS = None; TEX = os.path.join(A.T, "avion", "projet", "texture"); FILS = "4"; CACHE = os.path.join(A.TRAVAIL, "cache")
NOIR = "H:/TBM 980/TBM 960/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/liveries/Rays/Noir_Integral/texture"
SORTIE = os.path.join(A.RAC, "sortie", "Raystudio_N530VX", "texture")
LIN = np.where(np.arange(256) / 255. <= .04045, np.arange(256) / 255. / 12.92, ((np.arange(256) / 255. + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


class Tex:
    """pyramide d'images (octets, moyennees en lineaire) gardee sur disque ; lit() rend la couleur lineaire ou brute moyennee selon l'empreinte."""

    def __init__(self, dossiers): self.D = dossiers; self.c = {}

    def chemin(self, nom):
        for d in self.D:
            f = os.path.join(d, nom)
            if os.path.exists(f): return f
        raise FileNotFoundError(nom)

    def pyr(self, nom, lin):
        k = (nom, lin)
        if k not in self.c:
            f = self.chemin(nom); s = os.stat(f); h = hashlib.md5(("%s|%d|%d|%d" % (os.path.abspath(f).lower(), s.st_mtime_ns, s.st_size, lin)).encode()).hexdigest()[:16]; os.makedirs(CACHE, exist_ok=True); c = os.path.join(CACHE, nom[:-4] + "_" + h + "_%d.npy"); L = []
            if not os.path.exists(c % 0):
                import glob
                for v in glob.glob(os.path.join(CACHE, nom[:-4] + "_" + "?" * 16 + "_*.npy")): pass
                x = Image.open(f); al = "A" in x.getbands(); x = np.asarray(x.convert("RGBA" if al else "RGB")); n = x.shape[0]; q = 0; np.save(c % 0, x)
                while n > 32:
                    y = np.empty((n // 2, n // 2, x.shape[2]), np.uint8); pas = 256
                    for a in range(0, n // 2, pas):
                        z = x[2 * a:2 * (a + pas)]; w = LIN[z[..., :3]] if lin else z[..., :3].astype(np.float32) / 255; p = z[..., 3:].astype(np.float32) / 255 if al else np.ones(z.shape[:2] + (1,), np.float32); m = lambda v: .25 * (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]); pm = m(p); r = m(w * p) / np.maximum(pm, 1e-6)
                        y[a:a + pas, :, :3] = np.round((srgb(r) if lin else r) * 255)
                        if al: y[a:a + pas, :, 3:] = np.round(pm * 255)
                    x = y; n //= 2; q += 1; np.save(c % q, x)
            q = 0
            while os.path.exists(c % q): L.append(np.load(c % q, mmap_mode="r")); q += 1
            self.c[k] = L
        return self.c[k]

    def lit(self, nom, uv, emp, lin):
        """uv (n, 2) ; emp : empreinte du pixel en fraction de texture. Rend couleur (premultipliee si alpha) et alpha."""
        L = self.pyr(nom, lin); n0 = L[0].shape[0]; C = L[0].shape[2]; niv = np.clip(np.log2(np.maximum(emp * n0, 1e-6)), 0, len(L) - 1); q0 = np.floor(niv).astype(int); fr = (niv - q0)[:, None].astype(np.float32); out = np.zeros((len(uv), C), np.float32)

        def p(x, b, a):
            v = x[b, a]; r = np.empty(v.shape, np.float32); r[:, :3] = LIN[v[:, :3]] if lin else v[:, :3] / np.float32(255)
            if C == 4: r[:, 3] = v[:, 3] / np.float32(255); r[:, :3] *= r[:, 3:]
            return r
        for dq, w in ((0, 1 - fr), (1, fr)):
            q = np.minimum(q0 + dq, len(L) - 1)
            for k in np.unique(q):
                m = np.nonzero(q == k)[0]; x = L[k]; n = x.shape[0]; u = (uv[m] % 1.0) * n - .5; i = np.floor(u).astype(int); f = (u - i)[:, :, None].astype(np.float32); a, b = i[:, 0] % n, i[:, 1] % n; a1, b1 = (a + 1) % n, (b + 1) % n
                out[m] += ((p(x, b, a) * (1 - f[:, 0]) + p(x, b, a1) * f[:, 0]) * (1 - f[:, 1]) + (p(x, b1, a) * (1 - f[:, 0]) + p(x, b1, a1) * f[:, 0]) * f[:, 1]) * w[m]
        return out


def cam(oeil, vise, champ, haut=(0, 1, 0)):
    """champ > 0 : tangente du demi-angle vertical ; champ < 0 : vue orthographique, demi-hauteur en pouces"""
    o, v = np.asarray(oeil, float), np.asarray(vise, float); a = v - o; a /= np.linalg.norm(a); r = np.cross(a, np.asarray(haut, float)); r /= np.linalg.norm(r); return np.r_[o, a, r, champ]


def ortho(gauche, centre, large, W, H, dist=600.):
    """camera de cote orthographique : centre (y, a) ; large : pouces couverts en largeur"""
    s = 1 if gauche else -1; return cam((s * dist, centre[0], centre[1]), (0, centre[0], centre[1]), -large * H / W / 2)


class Scene:
    def __init__(self, L, sans_noeud=("GPU_CABLE_MESH",), sans_mat=(), nom="scene"):
        self.L = L; self.gr = L.groupes; vis = np.array([not g["invisible"] and g["noeud"] not in sans_noeud and not any(g["mat"].startswith(s) for s in sans_mat) for g in L.groupes]); tr = np.array([g["alpha"] == "BLEND" for g in L.groupes]); dx = np.array([g["deux"] for g in L.groupes]); self.f = {}
        for t in (False, True):
            I = np.nonzero(vis[L.g] & (tr[L.g] == t))[0].astype(np.int32); b = os.path.join(A.TRAVAIL, "%s_%d_%d" % (nom, os.getpid(), t)); self.f[t] = (I, b)
            if len(I) == 0: continue
            with open(b + ".tri", "wb") as f:
                f.write(np.int32(len(I)).tobytes())
                for a in range(0, len(I), 200000): f.write((L.P[I[a:a + 200000]] * np.float32(A.IN)).reshape(-1, 9).astype(np.float32).tobytes())
            dx[L.g[I]].astype(np.uint8).tofile(b + ".drap")

    def ferme(self):
        for I, b in self.f.values():
            for e in (".tri", ".drap", ".cam", ".im"):
                if os.path.exists(b + e): os.remove(b + e)

    def lance(self, K, W, H, transparents=False):
        """rend tri (indices dans L, -1), u, v, dist (pouces)"""
        I, b = self.f[transparents]
        if len(I) == 0: return np.full((H, W), -1, np.int32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        K = np.asarray(K, float).copy(); K[:3] *= A.IN
        if K[9] < 0: K[9] *= A.IN
        open(b + ".cam", "wb").write(np.int32(1).tobytes() + K.astype(np.float32).tobytes())
        p = subprocess.run([os.path.join(A.ICI, "rayons_rs.exe"), "image", b + ".tri", b + ".drap", b + ".im", b + ".cam", "%dx%d" % (W, H), FILS], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr; X = np.fromfile(b + ".im", np.float32).reshape(H, W, 4)
        q = X[..., 0].astype(np.int32); return np.where(q >= 0, I[np.maximum(q, 0)], -1).astype(np.int32), X[..., 1].copy(), X[..., 2].copy(), X[..., 3] / np.float32(A.IN)


def ciel(d):
    """ciel et sol, raccord progressif a l'horizon : une ligne franche se lirait comme un defaut de peinture sur le noir satine"""
    y = d[:, 1:2]; t = np.clip((y + .30) / .60, 0, 1); t = t * t * (3 - 2 * t); return np.array([.62, .72, .85]) * (1 - .45 * np.clip(y, 0, 1)) * t + np.array([.24, .23, .22]) * (1 + .3 * np.clip(y, -1, 0)) * (1 - t)


def rendu(S, K, W, H, tex, fond=None, soleil=(.75, .60, .45), force=1.35, plat=False, passes=None, bloc=150000, contraste=1.0):
    """fond : couleur unie sRGB (r, g, b) 0..1 ou None (ciel). plat=True : couleur de base sans eclairage."""
    L = S.L; so = np.asarray(soleil, float); so /= np.linalg.norm(so); a, r, g_ = K[3:6], K[6:9], K[9]; h = np.cross(r, a); X0, X1 = passes if passes else (S.lance(K, W, H), S.lance(K, W, H, True)); im = np.empty((H * W, 3), np.uint8); orth = g_ < 0
    for deb in range(0, H * W, bloc):
        p = np.arange(deb, min(H * W, deb + bloc)); yy, xx = p // W, p % W; sx, sy = ((xx + .5) / W * 2 - 1) * abs(g_) * W / H, (1 - (yy + .5) / H * 2) * abs(g_)
        V = np.tile(a, (len(p), 1)) if orth else a + r * sx[:, None] + h * sy[:, None]; V = V / np.linalg.norm(V, axis=1)[:, None]; I = ciel(V) if fond is None else np.tile(np.asarray(fond, float) ** 2.2, (len(p), 1)); touche = np.zeros(len(p), bool); d0 = np.where(X0[0].ravel()[p] >= 0, X0[3].ravel()[p], 1e9)
        for X, transparent in ((X0, False), (X1, True)):
            tri, u, v, dist = (x.ravel()[p] for x in X); ok = tri >= 0
            if transparent: ok &= dist < d0 + .02
            q = np.nonzero(ok)[0]
            if len(q) == 0: continue
            T = tri[q]; w = np.c_[1 - u - v, u, v][q]; uv = np.einsum("pk,pkc->pc", w, L.UV[T]); n = np.einsum("pk,pkc->pc", w, L.N[T].astype(float)); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; Vo = V[q]; g = L.g[T]
            P = L.P[T].astype(float); e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; ai = np.linalg.norm(np.cross(e1, e2), axis=1); U = L.UV[T].astype(float); d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); emp = np.sqrt(au / np.maximum(ai, 1e-9)) * (abs(g_) * 2 / H if orth else dist[q] * 2 * g_ / H) * .9
            alb, rug, met, ao, al = np.ones((len(q), 3)), np.full(len(q), .5), np.zeros(len(q)), np.ones(len(q)), np.ones(len(q))
            for k in np.unique(g):
                m = g == k; G = S.gr[k]; F = G["facteur"]; alb[m] = F[:3]; al[m] = F[3]; rug[m] = G["rug"]; met[m] = G["metal"]
                if G["alb"]:
                    y = tex.lit(G["alb"], uv[m], emp[m], True)
                    if y.shape[1] == 4: z = np.maximum(y[:, 3:4], 1e-4); alb[m] = y[:, :3] / z * F[:3]; al[m] = y[:, 3] * F[3]
                    else: alb[m] = y * F[:3]
                if G["comp"]: y = tex.lit(G["comp"], uv[m], emp[m], False); ao[m], rug[m], met[m] = y[:, 0], y[:, 1] * G["rug"], y[:, 2] * G["metal"]
                if G["mat"].startswith("Registration"): al[m] = 0
            if plat: C = alb
            else:
                n = np.where((n * Vo).sum(1)[:, None] > 0, -n, n); aoo, ru, me = ao[:, None], np.clip(rug, .06, 1)[:, None], met[:, None]; di = np.clip(n @ so, 0, 1)[:, None]; R = Vo - 2 * (n * Vo).sum(1)[:, None] * n; am = ciel(n) * .75; F0 = .04 * (1 - me) + alb * me; fr = F0 + (1 - F0) * (1 - np.clip(-(n * Vo).sum(1), 0, 1))[:, None] ** 5 * (1 - ru); hv = so - Vo; hv /= np.linalg.norm(hv, axis=1)[:, None]; sp = np.clip((n * hv).sum(1), 0, 1)[:, None] ** (2 / ru ** 3) * (1.2 - ru)
                C = alb * (1 - me) * (am * aoo + force * di) + fr * (ciel(R) * (.35 + .65 * aoo) + 1.2 * sp * (di > 0)) + alb * me * am * .25 * aoo
            if transparent: al = al[:, None]; I[q] = I[q] * (1 - al) + C * al
            else: I[q] = C
            touche[q] = True
        if not plat: J = np.clip(I / (I + .85) * 1.35, 0, None) ** contraste; I = np.where((touche | (fond is None))[:, None], J, I)
        im[p] = (np.clip(I, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    return im.reshape(H, W, 3), (X0, X1)


if __name__ == "__main__" and 0:
    import sys, time
    t = time.time(); L = A.complet(garde=A.dehors); S = Scene(L); print("charge %.1f s" % (time.time() - t)); tex = Tex([NOIR, TEX])
    for g in (True, False):
        W, H = 1840, 700; im, _ = rendu(S, ortho(g, (22, -188), 460, W, H), W, H, tex, fond=(.93, .93, .93)); Image.fromarray(im).save(A.TRAVAIL + "/noir_%s.png" % ("g" if g else "d")); print("rendu %.1f s" % (time.time() - t))
    S.ferme()
