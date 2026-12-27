# -*- coding: utf-8 -*-
"""Petit moteur de rendu (numpy) sur les glTF livres : projection parallele, tampon de profondeur, textures en pleine taille, faces de dos supprimees comme dans le simulateur.
rend(centre, dir, large, px, ratio, culling) -> dict(alb, n, id, z, dos)"""
import json, os, sys, time
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/"; T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche/"; IN = .0254
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def mat(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    M = np.eye(4); t = n.get("translation", [0, 0, 0]); q = n.get("rotation", [0, 0, 0, 1]); s = n.get("scale", [1, 1, 1]); x, y, z, w = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = R * np.array(s); M[:3, 3] = t; return M


class Scene:
    def __init__(s, noms=("FUSELAGE", "CAPOT"), lod=0):
        s.V, s.N, s.U, s.F, s.mat, s.nom, s.pid = [], [], [], [], [], [], []; s.mats, s.noms = [], []; k = 0
        for nom in noms:
            g = json.load(open(P + "model/TBM960_%s_LOD%d.gltf" % (nom, lod), encoding="utf-8")); b = open(P + "model/" + g["buffers"][0]["uri"], "rb").read()

            def acc(i):
                a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); d = CT[a["componentType"]]; n = NC[a["type"]]; st = v.get("byteStride", 0); sz = np.dtype(d).itemsize * n
                if st and st != sz: q = np.frombuffer(b, np.uint8, st * (a["count"] - 1) + sz, o); q = np.lib.stride_tricks.as_strided(q, (a["count"], sz), (st, 1)).copy().view(d).reshape(-1, n)
                else: q = np.frombuffer(b, d, a["count"] * n, o).reshape(-1, n)
                return q
            G = {}

            def monde(i, M):
                G[i] = M @ mat(g["nodes"][i])
                for c in g["nodes"][i].get("children", []): monde(c, G[i])
            for r in g["scenes"][0]["nodes"]: monde(r, np.eye(4))
            m0 = len(s.mats); s.mats += [(nom, m) for m in g["materials"]]; s.g = g
            s.tex = getattr(s, "tex", {})
            for j, m in enumerate(g["materials"]):
                p = m.get("pbrMetallicRoughness", {}); f = lambda t: os.path.basename(g["images"][g["textures"][t["index"]].get("source", g["textures"][t["index"]].get("extensions", {}).get("MSFT_texture_dds", {}).get("source", 0))]["uri"]) if t else None
                s.tex[m0 + j] = (f(p.get("baseColorTexture")), f(p.get("metallicRoughnessTexture")), f(m.get("normalTexture")), p.get("baseColorFactor", [1, 1, 1, 1]), m.get("alphaMode", "OPAQUE"), m.get("doubleSided", False), m.get("name"))
            for i, n in enumerate(g["nodes"]):
                if "mesh" not in n: continue
                M = np.eye(4) if "skin" in n else G[i]
                for p in g["meshes"][n["mesh"]]["primitives"]:
                    a = p["attributes"]; v = acc(a["POSITION"]) @ M[:3, :3].T + M[:3, 3]; nn = acc(a["NORMAL"]).astype(np.float32); nn = nn @ M[:3, :3].T; u = acc(a["TEXCOORD_0"]).astype(np.float32) if "TEXCOORD_0" in a else np.zeros((len(v), 2), np.float32); f = acc(p["indices"]).reshape(-1, 3).astype(np.int64)
                    s.V.append(v / IN); s.N.append(nn); s.U.append(u); s.F.append(f + k); k += len(v); s.mat.append(np.full(len(f), m0 + p["material"], np.int32)); s.pid.append(np.full(len(f), len(s.noms), np.int32)); s.noms.append(nom + ":" + n.get("name", "?"))
        s.V, s.N, s.U, s.F, s.mat, s.pid = (np.concatenate(q) for q in (s.V, s.N, s.U, s.F, s.mat, s.pid)); s.V = s.V.astype(np.float64)
        s.img = {}

    def image(s, f, d="texture"):
        k = (f, d)
        if k not in s.img:
            q = P + d + "/" + f
            if not os.path.exists(q): q = P + "texture/" + f
            im = Image.open(q); s.img[k] = np.asarray(im.convert("RGBA" if "A" in im.getbands() else "RGB"))
        return s.img[k]


def raster(X, Y, Z, F, W, H, garde):
    """X, Y pixels, Z profondeur (grand = proche) ; rend (indice de triangle, b1, b2) par pixel, le plus proche."""
    x, y, z = X[F], Y[F], Z[F]; x0 = np.maximum(np.floor(x.min(1) - .5).astype(int), 0); x1 = np.minimum(np.ceil(x.max(1) - .5).astype(int), W - 1); y0 = np.maximum(np.floor(y.min(1) - .5).astype(int), 0); y1 = np.minimum(np.ceil(y.max(1) - .5).astype(int), H - 1)
    A = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0]); ok = garde & (x1 >= x0) & (y1 >= y0) & (np.abs(A) > 1e-9); I = np.nonzero(ok)[0]
    ZB = np.full(W * H, -1e9, np.float64); TI = np.full(W * H, -1, np.int64); B1 = np.zeros(W * H, np.float32); B2 = np.zeros(W * H, np.float32)
    w = (x1 - x0 + 1)[I]; h = (y1 - y0 + 1)[I]; cl = np.ceil(np.log2(np.maximum(np.maximum(w, h), 1))).astype(int)

    def ecrit(px, zz, ti, b1, b2):
        o = np.lexsort((zz, px)); px, zz, ti, b1, b2 = px[o], zz[o], ti[o], b1[o], b2[o]; d = np.r_[px[1:] != px[:-1], True]; px, zz, ti, b1, b2 = px[d], zz[d], ti[d], b1[d], b2[d]; m = zz > ZB[px]; px = px[m]; ZB[px] = zz[m]; TI[px] = ti[m]; B1[px] = b1[m]; B2[px] = b2[m]
    for c in np.unique(cl):
        J = I[cl == c]; s = 1 << c
        if s <= 64:
            gy, gx = np.mgrid[0:s, 0:s]; gx, gy = gx.ravel(), gy.ravel(); lot = max(1, 6000000 // (s * s))
            for i in range(0, len(J), lot):
                k = J[i:i + lot]; px = x0[k][:, None] + gx; py = y0[k][:, None] + gy; fx, fy = px + .5, py + .5; a = A[k][:, None]; xa, ya = x[k, 0][:, None], y[k, 0][:, None]
                b1 = ((fx - xa) * (y[k, 2][:, None] - ya) - (x[k, 2][:, None] - xa) * (fy - ya)) / a; b2 = ((x[k, 1][:, None] - xa) * (fy - ya) - (fx - xa) * (y[k, 1][:, None] - ya)) / a; m = (b1 >= -1e-6) & (b2 >= -1e-6) & (b1 + b2 <= 1 + 1e-6) & (px < W) & (py < H)
                r, q = np.nonzero(m)
                if len(r): bb1, bb2 = b1[r, q], b2[r, q]; kk = k[r]; ecrit(py[r, q] * W + px[r, q], z[kk, 0] * (1 - bb1 - bb2) + z[kk, 1] * bb1 + z[kk, 2] * bb2, kk, bb1, bb2)
        else:
            for k in J:
                gy, gx = np.mgrid[y0[k]:y1[k] + 1, x0[k]:x1[k] + 1]; gx, gy = gx.ravel(), gy.ravel(); fx, fy = gx + .5, gy + .5; xa, ya = x[k, 0], y[k, 0]
                b1 = ((fx - xa) * (y[k, 2] - ya) - (x[k, 2] - xa) * (fy - ya)) / A[k]; b2 = ((x[k, 1] - xa) * (fy - ya) - (fx - xa) * (y[k, 1] - ya)) / A[k]; m = (b1 >= -1e-6) & (b2 >= -1e-6) & (b1 + b2 <= 1 + 1e-6)
                if m.any(): b1, b2 = b1[m], b2[m]; ecrit(gy[m] * W + gx[m], z[k, 0] * (1 - b1 - b2) + z[k, 1] * b1 + z[k, 2] * b2, np.full(len(b1), k), b1, b2)
    return ZB, TI, B1, B2


def lit(A, u, v):
    """lecture bilineaire ; glTF : v vers le bas."""
    H, W = A.shape[:2]; x = (u % 1) * W - .5; y = (v % 1) * H - .5; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; g = lambda i, j: A[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)].astype(np.float32)
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


def vue(S, centre, d, large, px=1600, ratio=.7, culling=True, livree="texture", sauf=(), seul=None, haut=(0, 1, 0), eclaire=True):
    z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross(haut, z); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array([1., 0, 0]); y = np.cross(z, x); W, H = px, int(px * ratio); e = W / large; c = np.array(centre, float)
    Q = S.V - c; X = Q @ x * e + W / 2; Y = H / 2 - Q @ y * e; Z = Q @ z
    fn = np.cross(S.V[S.F[:, 1]] - S.V[S.F[:, 0]], S.V[S.F[:, 2]] - S.V[S.F[:, 0]]); face = fn @ z > 0; op = np.array([S.tex[m][4] in ("OPAQUE", "MASK") and S.tex[m][6] not in ("TBM960_ETIQUETTES", "Registration_Number") for m in range(len(S.mats))]); g0 = op[S.mat]
    for n in sauf: g0 &= ~np.array([n in q for q in S.noms])[S.pid]
    if seul: g0 &= np.array([any(n in q for n in seul) for q in S.noms])[S.pid]
    ds = np.array([S.tex[m][5] for m in range(len(S.mats))])[S.mat]; ZB, TI, B1, B2 = raster(X, Y, Z, S.F, W, H, g0 & (face | ds) if culling else g0); m = TI >= 0; ti = TI[m]; f = S.F[ti]; b = np.stack([1 - B1[m] - B2[m], B1[m], B2[m]], 1)[..., None]
    uv = (S.U[f] * b).sum(1); n = (S.N[f] * b).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); alb = np.full((W * H, 3), 160.0, np.float32); orm = np.zeros((W * H, 3), np.float32); im = np.nonzero(m)[0]; mt = S.mat[ti]; A = np.zeros((len(ti), 3), np.float32); O = np.zeros((len(ti), 3), np.float32); nt = np.zeros((len(ti), 3), np.float32); nt[:, 2] = 1
    for k in np.unique(mt):
        q = mt == k; t = S.tex[k]
        if t[0]: A[q] = lit(S.image(t[0], livree), uv[q, 0], uv[q, 1])[:, :3]
        else: A[q] = np.array(t[3][:3]) * 255
        if t[1]: O[q] = lit(S.image(t[1], livree), uv[q, 0], uv[q, 1])[:, :3]
    alb[im] = A; orm[im] = O; NN = np.zeros((W * H, 3), np.float32); NN[im] = n; dos = np.zeros(W * H, bool); dos[im] = ~face[ti]
    # etiquettes par-dessus
    dec = np.array([S.tex[mm][6] in ("TBM960_ETIQUETTES", "Registration_Number") for mm in range(len(S.mats))])[S.mat]
    if dec.any() and not seul:
        zb, t2, c1, c2 = raster(X, Y, Z, S.F, W, H, dec & face); q = np.nonzero((t2 >= 0) & (zb > ZB - .12))[0]
        if len(q):
            f2 = S.F[t2[q]]; b_ = np.stack([1 - c1[q] - c2[q], c1[q], c2[q]], 1)[..., None]; u2 = (S.U[f2] * b_).sum(1); m2 = S.mat[t2[q]]
            for k in np.unique(m2):
                r = m2 == k; t = S.tex[k]
                if t[0] and "ETIQ" in t[0]: v = lit(S.image(t[0], livree), u2[r, 0], u2[r, 1]); al = v[:, 3:4] / 255; alb[q[r]] = alb[q[r]] * (1 - al) + v[:, :3] * al
    R = lambda a: a.reshape(H, W, -1); s = np.clip(NN @ (np.array([.6, .75, .35]) if z[1] > -.5 else np.array([.4, -.8, .3])), 0, 1) * .45 + .62
    return dict(alb=R(alb), orm=R(orm), n=R(NN), ti=TI.reshape(H, W), z=ZB.reshape(H, W), dos=dos.reshape(H, W), vu=R(np.clip(alb * s[:, None], 0, 255)) if eclaire else R(alb), W=W, H=H, e=e, x=x, y=y, zc=z, c=c)


def sauve(A, nom): Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(T + nom + ".png")


if __name__ == "__main__":
    t = time.time(); S = Scene(); print("charge %.0f s, %d triangles" % (time.time() - t, len(S.F))); r = vue(S, (0, 0, -120), (1, 0, 0), 110, 1650, .62); sauve(r["vu"], "r_essai"); print("vue %.0f s" % (time.time() - t))
