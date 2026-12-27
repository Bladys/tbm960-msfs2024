# -*- coding: utf-8 -*-
# petit rendu maison (numpy) du modele exporte : pas de Blender, pas de file d'attente. Pouces, repere du modele.
import sys, json, os, math, time
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/"
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue/"
CACHE = T + "geo.npz"

def quat(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def rot_axe(u, deg):
    u = np.asarray(u, float); u = u / np.linalg.norm(u); a = math.radians(deg); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K

class Modele:
    def __init__(s, fichier="TBM960_FUSELAGE_LOD0"):
        g = s.g = json.load(open(R + "model/" + fichier + ".gltf", encoding="utf-8")); b = np.fromfile(R + "model/" + fichier + ".bin", np.uint8); s.b = b
        s.N = g["nodes"]; s.par = {c: i for i, n in enumerate(s.N) for c in n.get("children", [])}
    def acc(s, i):
        a = s.g["accessors"][i]; v = s.g["bufferViews"][a["bufferView"]]; d = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = v.get("byteStride")
        if p and p != k * np.dtype(d).itemsize: z = np.lib.stride_tricks.as_strided(s.b[o:], (a["count"], p)); return np.frombuffer(z[:, :k * np.dtype(d).itemsize].tobytes(), d).reshape(-1, k)
        return np.frombuffer(s.b[o:o + a["count"] * k * np.dtype(d).itemsize].tobytes(), d).reshape(-1, k)
    def anims(s, etat):
        """etat : {nom d'animation: fraction 0..1}. Renvoie les transformations locales remplacees."""
        L = {}
        for A in s.g.get("animations", []):
            if A.get("name") not in etat: continue
            f = etat[A["name"]]
            for c in A["channels"]:
                q = A["samplers"][c["sampler"]]; t = s.acc(q["input"])[:, 0]; v = s.acc(q["output"]).astype(float); u = t[0] + f * (t[-1] - t[0]); i = int(np.clip(np.searchsorted(t, u) - 1, 0, max(len(t) - 2, 0)))
                if len(t) == 1: w = v[0]
                else:
                    k = (u - t[i]) / max(t[i + 1] - t[i], 1e-9); p, r = v[i], v[i + 1]
                    if c["target"]["path"] == "rotation" and p @ r < 0: r = -r
                    w = p + k * (r - p)
                    if c["target"]["path"] == "rotation": w /= np.linalg.norm(w)
                L.setdefault(c["target"]["node"], {})[c["target"]["path"]] = w
        return L
    def monde(s, i, L):
        n = dict(s.N[i]); n.update(L.get(i, {})); M = np.eye(4);
        if "matrix" in n and i not in L: M = np.array(n["matrix"], float).reshape(4, 4).T
        else: M[:3, :3] = quat(n.get("rotation", [0, 0, 0, 1])) * np.array(n.get("scale", [1, 1, 1]), float)[None]; M[:3, 3] = n.get("translation", [0, 0, 0])
        return s.monde(s.par[i], L) @ M if i in s.par else M
    def geo(s, etat=None, tourne=None):
        """sommets en pouces, triangles, matiere et noeud par triangle ; tourne : {nom de noeud: (axe, degres)} rotation ajoutee dans le repere local."""
        L = s.anims(etat or {}); V, F, NO, UV, MA, ND = [], [], [], [], [], []; o = 0
        for i, n in enumerate(s.N):
            if tourne and n.get("name") in tourne:
                ax, d = tourne[n["name"]]; m = quat(n.get("rotation", [0, 0, 0, 1])) @ rot_axe(ax, d); w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2; L.setdefault(i, {})["rotation"] = [(m[2, 1] - m[1, 2]) / 4 / w, (m[0, 2] - m[2, 0]) / 4 / w, (m[1, 0] - m[0, 1]) / 4 / w, w]
        for i, n in enumerate(s.N):
            if "mesh" not in n: continue
            M = s.monde(i, L)
            for p in s.g["meshes"][n["mesh"]]["primitives"]:
                A = p["attributes"]; P = s.acc(A["POSITION"]).astype(float); Q = s.acc(A["NORMAL"]).astype(float); I = s.acc(p["indices"])[:, 0].reshape(-1, 3).astype(np.int64); u = s.acc(A["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in A else np.zeros((len(P), 2))
                if "skin" in n:
                    k = s.g["skins"][n["skin"]]; J = [s.monde(j, L) for j in k["joints"]]; B = s.acc(k["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); K = np.array([a @ b for a, b in zip(J, B)]); jo = s.acc(A["JOINTS_0"]).astype(int); we = s.acc(A["WEIGHTS_0"]).astype(float); we = we / np.maximum(we.sum(1, keepdims=True), 1e-9); X = (K[jo] * we[..., None, None]).sum(1); P = np.einsum("nij,nj->ni", X[:, :3, :3], P) + X[:, :3, 3]; Q = np.einsum("nij,nj->ni", X[:, :3, :3], Q)
                else: P = P @ M[:3, :3].T + M[:3, 3]; Q = Q @ np.linalg.inv(M[:3, :3])
                ma = s.g["materials"][p["material"]]["name"] if "material" in p else "?"
                V.append(P / .0254); NO.append(Q); UV.append(u); F.append(I + o); MA += [ma] * len(I); ND += [n["name"]] * len(I); o += len(P)
        s.V, s.F, s.NO, s.UV = np.concatenate(V), np.concatenate(F), np.concatenate(NO), np.concatenate(UV); s.mats, s.ma = np.unique(MA, return_inverse=True); s.nds, s.nd = np.unique(ND, return_inverse=True); return s

def raster(X, Y, Z, F, W, H, zb=None, ib=None, base=0):
    """tampon de profondeur : Z croissant = plus loin. F deja reduit au cadre."""
    if zb is None: zb = np.full((H, W), np.inf); ib = np.full((H, W), -1, np.int64)
    A = np.stack([X[F], Y[F]], -1); z = Z[F]; x0 = np.floor(A[..., 0].min(1)).astype(int); x1 = np.ceil(A[..., 0].max(1)).astype(int); y0 = np.floor(A[..., 1].min(1)).astype(int); y1 = np.ceil(A[..., 1].max(1)).astype(int)
    x0, y0 = np.maximum(x0, 0), np.maximum(y0, 0); x1, y1 = np.minimum(x1, W - 1), np.minimum(y1, H - 1); D = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0]); ok = (x1 >= x0) & (y1 >= y0) & (np.abs(D) > 1e-9)
    t = np.maximum(x1 - x0, y1 - y0) + 1; fz = zb.ravel(); fi = ib.ravel()
    def paquet(S, n):
        # n x n pixels par triangle, d'un coup
        q = np.arange(n); gx = x0[S][:, None] + np.tile(q, n)[None]; gy = y0[S][:, None] + np.repeat(q, n)[None]; a, d = A[S], D[S][:, None]
        px, py = gx + .5, gy + .5; w0 = ((a[:, 1, 0][:, None] - px) * (a[:, 2, 1][:, None] - py) - (a[:, 1, 1][:, None] - py) * (a[:, 2, 0][:, None] - px)) / d; w1 = ((a[:, 2, 0][:, None] - px) * (a[:, 0, 1][:, None] - py) - (a[:, 2, 1][:, None] - py) * (a[:, 0, 0][:, None] - px)) / d; w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (gx < W) & (gy < H); zz = w0 * z[S][:, 0][:, None] + w1 * z[S][:, 1][:, None] + w2 * z[S][:, 2][:, None]; r, c = np.nonzero(m); k = gy[r, c] * W + gx[r, c]; v = zz[r, c]; o = np.lexsort((v, k)); k, v, r = k[o], v[o], S[r[o]]; u = np.r_[True, k[1:] != k[:-1]][:len(k)]; k, v, r = k[u], v[u], r[u]; b = v < fz[k]; fz[k[b]] = v[b]; fi[k[b]] = r[b] + base
    for lo, n in ((0, 2), (2, 4), (4, 8), (8, 16), (16, 32), (32, 64), (64, 128)):
        S = np.nonzero(ok & (t > lo) & (t <= n))[0]; pas = max(1, 1500000 // (n * n))
        for i in range(0, len(S), pas): paquet(S[i:i + pas], n)
    for i in np.nonzero(ok & (t > 128))[0]:
        gy, gx = np.mgrid[y0[i]:y1[i] + 1, x0[i]:x1[i] + 1]; px, py = gx + .5, gy + .5; a, d = A[i], D[i]; w0 = ((a[1, 0] - px) * (a[2, 1] - py) - (a[1, 1] - py) * (a[2, 0] - px)) / d; w1 = ((a[2, 0] - px) * (a[0, 1] - py) - (a[2, 1] - py) * (a[0, 0] - px)) / d; w2 = 1 - w0 - w1; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6); zz = w0 * z[i, 0] + w1 * z[i, 1] + w2 * z[i, 2]; s = np.s_[y0[i]:y1[i] + 1, x0[i]:x1[i] + 1]; b = m & (zz < zb[s]); zb[s][b] = zz[b]; ib[s][b] = i + base
    return zb, ib

TEX = {}
def tex(nom, sorte):
    k = nom + "_" + sorte
    if k not in TEX:
        f = R + "texture/" + k + ".png"; TEX[k] = np.asarray(Image.open(f).convert("RGBA"), np.uint8) if os.path.exists(f) else None
    return TEX[k]

def lire(t, uv, lin=True):
    h, w = t.shape[:2]; x = (uv[:, 0] % 1) * w - .5; y = (uv[:, 1] % 1) * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; f = lambda i, j: t[j % h, i % w].astype(np.float32) / 255
    return (f(i, j) * (1 - a) + f(i + 1, j) * a) * (1 - b) + (f(i, j + 1) * (1 - a) + f(i + 1, j + 1) * a) * b

lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)

class Vue:
    def __init__(s, M, centre, dir, large, ratio=.7, largeur=1500, ss=2, soleil=(.5, .7, .3), haut=None, dist=None):
        d = np.asarray(dir, float); d = d / np.linalg.norm(d); h = np.asarray(haut if haut is not None else ((0, 1, 0) if abs(d[1]) < .98 else (0, 0, 1)), float); r = np.cross(h, d); r /= np.linalg.norm(r); u = np.cross(d, r); s.d, s.r, s.u, s.c = d, r, u, np.asarray(centre, float); s.W, s.H = largeur * ss, int(largeur * ratio) * ss; s.k = s.W / large; s.M = M; s.ss = ss; s.sol = np.asarray(soleil, float) / np.linalg.norm(soleil); s.large = large
    def proj(s, P): q = P - s.c; return s.W / 2 + s.k * (q @ s.r), s.H / 2 - s.k * (q @ s.u), -(q @ s.d)
    def rend(s, nom, ombre=True, plat=False, sans=(), decales=True, arriere=False):
        M = s.M; X, Y, Z = s.proj(M.V); F = M.F; fx, fy = X[F], Y[F]; dans = (fx.max(1) > 0) & (fx.min(1) < s.W) & (fy.max(1) > 0) & (fy.min(1) < s.H); nm = [m for m in M.mats]; opa = np.array([not any(k in m for k in ("ETIQUETTES", "HUBLOTS", "PARE_BRISE", "Registration", "GLACE", "LIGHTS")) for m in nm])[M.ma]
        if sans: opa &= ~np.isin(M.nds[M.nd], list(sans)); dans &= ~np.isin(M.nds[M.nd], list(sans))
        i1 = np.nonzero(dans & opa)[0]; zb, ib = raster(X, Y, Z, F[i1], s.W, s.H); s.zb = zb; s.ib = np.where(ib >= 0, i1[np.maximum(ib, 0)], -1)
        im = np.empty((s.H * s.W, 3), np.float32); yy = np.repeat(np.linspace(1, 0, s.H), s.W)[:, None]; im[:] = .30 + .25 * yy; k = np.nonzero(s.ib.ravel() >= 0)[0]; im[k] = s.ombre_(k, s.ib.ravel()[k], X, Y, Z, ombre, plat, arriere)[0]
        if decales:
            i2 = np.nonzero(dans & ~opa)[0]
            if len(i2):
                z2, b2 = raster(X, Y, Z, F[i2], s.W, s.H); m = (b2 >= 0) & (z2 < zb + .02); k = np.nonzero(m.ravel())[0]
                if len(k): c, al = s.ombre_(k, i2[b2.ravel()[k]], X, Y, Z, ombre, plat, arriere); im[k] = im[k] * (1 - al) + c * al; s.ib.ravel()[k] = np.where(al[:, 0] > .5, i2[b2.ravel()[k]], s.ib.ravel()[k])
        im = np.clip(im, 0, 4).reshape(s.H, s.W, 3); im = im / (1 + .25 * im) if not plat else im; q = im.reshape(s.H // s.ss, s.ss, s.W // s.ss, s.ss, 3).mean((1, 3)); Image.fromarray((np.clip(srgb(q), 0, 1) * 255 + .5).astype(np.uint8)).save(T + nom + ".png"); return s
    def ombre_(s, k, tri, X, Y, Z, ombre, plat, arriere):
        M = s.M; f = M.F[tri]; px, py = k % s.W + .5, k // s.W + .5; ax, ay, bx, by, cx, cy = X[f[:, 0]], Y[f[:, 0]], X[f[:, 1]], Y[f[:, 1]], X[f[:, 2]], Y[f[:, 2]]; D = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax); w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / D; w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / D; w = np.stack([w0, w1, 1 - w0 - w1], 1)[..., None]
        P = (M.V[f] * w).sum(1); N = (M.NO[f] * w).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; uv = (M.UV[f] * w).sum(1); e1, e2 = M.V[f[:, 1]] - M.V[f[:, 0]], M.V[f[:, 2]] - M.V[f[:, 0]]; G = np.cross(e1, e2); G /= np.maximum(np.linalg.norm(G, axis=1), 1e-12)[:, None]; dos = (G @ s.d) < 0
        alb = np.full((len(k), 3), .5, np.float32); al = np.ones((len(k), 1), np.float32); ao = np.ones(len(k)); ru = np.full(len(k), .4); me = np.zeros(len(k)); ma = M.ma[tri]
        for j in np.unique(ma):
            m = ma == j; nom = str(M.mats[j]); t = tex(nom, "ALBD")
            if nom == "Registration_Number": t = tex("TBM960_IMMATRICULATION_APERCU", "ALBD")
            if t is None: alb[m] = (.02, .03, .05) if ("HUBLOT" in nom or "PARE" in nom) else (.6, .6, .6); al[m] = .75; ru[m] = .05; continue
            c = lire(t, uv[m]); alb[m] = lin(c[:, :3]); al[m] = c[:, 3:] if ("ETIQ" in nom or "Regis" in nom) else 1
            t = tex(nom, "COMP")
            if t is not None: c = lire(t, uv[m]); ao[m], ru[m], me[m] = c[:, 0], c[:, 1], c[:, 2]
            t = tex(nom, "NORM")
            if t is not None and not plat:
                c = lire(t, uv[m])[:, :3] * 2 - 1; c[:, 1] *= -1; f_ = f[m]; du1, du2 = M.UV[f_[:, 1]] - M.UV[f_[:, 0]], M.UV[f_[:, 2]] - M.UV[f_[:, 0]]; du1 = du1 * [1, -1]; du2 = du2 * [1, -1]; det = du1[:, 0] * du2[:, 1] - du1[:, 1] * du2[:, 0]; det = np.where(np.abs(det) < 1e-14, 1e-14, det); Tg = (e1[m] * du2[:, 1:2] - e2[m] * du1[:, 1:2]) / det[:, None]; n = N[m]; Tg -= n * (Tg * n).sum(1, keepdims=True); Tg /= np.maximum(np.linalg.norm(Tg, axis=1), 1e-12)[:, None]; B = np.cross(n, Tg) * np.sign(det)[:, None]; q = Tg * c[:, :1] + B * c[:, 1:2] + n * np.maximum(c[:, 2:], .05); N[m] = q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]
        if plat: r = alb * 1.0; r[dos] = (1, 0, 1) if arriere else r[dos]; return r, al
        L = s.sol; nl = np.clip(N @ L, 0, 1)
        if ombre: nl = nl * s.jour(P, G * np.where((G * N).sum(1) < 0, -1, 1)[:, None])
        ciel = .55 + .45 * N[:, 1]; V = s.d; h = L + V; h /= np.linalg.norm(h); nh = np.clip(N @ h, 0, 1); a2 = np.maximum(ru, .06) ** 4; sp = a2 / (np.pi * (nh * nh * (a2 - 1) + 1) ** 2) * .25; nv = np.clip(N @ V, .02, 1); fr = .04 + .96 * (1 - nv) ** 5; Rf = 2 * nv[:, None] * N - V; hor = Rf[:, 1]; u_ = np.clip((hor + .12) / .24, 0, 1); u_ = u_ * u_ * (3 - 2 * u_); cie = (.20 + .06 * hor) * (1 - u_) + (.50 + .35 * np.clip(hor, 0, 1)) * u_; f0 = .04 * (1 - me)[:, None] + alb * me[:, None]; fr3 = f0 + (1 - f0) * ((1 - nv) ** 5)[:, None] * (1 - ru)[:, None]
        r = alb * (1 - me)[:, None] * ((nl * 1.15)[:, None] + (ciel * .50 * ao)[:, None]) + fr3 * ((cie * ao)[:, None] * (1 - .5 * ru)[:, None] + (np.minimum(sp, 30) * nl * 1.6)[:, None])
        if arriere: r[dos] = (1, 0, 1)
        return r, al
    def jour(s, P, G):
        if not hasattr(s, "carte"):
            L = s.sol; h = np.array((0, 1, 0)) if abs(L[1]) < .95 else np.array((0, 0, 1)); r = np.cross(h, L); r /= np.linalg.norm(r); u = np.cross(L, r); M = s.M; n = 1700; k = n / (s.large * 1.5); q = M.V - s.c; X, Y, Z = n / 2 + k * (q @ r), n / 2 - k * (q @ u), -(q @ L); F = M.F; op = np.array([not any(z in m for z in ("ETIQUETTES", "HUBLOTS", "PARE_BRISE", "Registration", "GLACE", "LIGHTS")) for m in M.mats])[M.ma]; d = (X[F].max(1) > 0) & (X[F].min(1) < n) & (Y[F].max(1) > 0) & (Y[F].min(1) < n) & op; s.carte = raster(X, Y, Z, F[d], n, n)[0]; s.cp = (r, u, L, n, k)
        r, u, L, n, k = s.cp; q = P + .06 * G - s.c; x, y, z = n / 2 + k * (q @ r), n / 2 - k * (q @ u), -(q @ L); o = 0
        for dx, dy in ((-.7, -.3), (.3, -.7), (.7, .3), (-.3, .7)): i, j = np.clip((x + dx).astype(int), 0, n - 1), np.clip((y + dy).astype(int), 0, n - 1); o = o + (z <= s.carte[j, i] + 2.0 / k)
        return o / 4
    def quoi(s, L):
        for x, y in L:
            j, i = int(y * s.ss), int(x * s.ss); t = s.ib[j, i]
            if t < 0: print((x, y), "vide"); continue
            z = s.zb[j, i]; P = s.c + s.r * ((i + .5 - s.W / 2) / s.k) + s.u * ((s.H / 2 - j - .5) / s.k) - s.d * z; print((x, y), s.M.nds[s.M.nd[t]], s.M.mats[s.M.ma[t]], "x %.2f y %.2f a %.2f" % tuple(P), "uv %.4f %.4f" % tuple(s.M.UV[s.M.F[t]].mean(0)))
