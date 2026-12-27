# -*- coding: utf-8 -*-
"""Image du modele EXPORTE (glTF + PNG), sans Blender : z-buffer en numpy, faces de dos supprimees comme dans le simulateur. Reperes en pouces (x gauche, y haut, a nez)."""
import json, os, sys, time, math, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
RAC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3"; ICI = RAC + "/travail_dedans"; IN = .0254
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
TEX = {}
def tex(f):
    if f not in TEX: TEX[f] = np.asarray(Image.open(f).convert("RGBA"))
    return TEX[f]
def bil(X, u, v):
    h, w = X.shape[:2]; x = (u % 1.0) * w - .5; y = (v % 1.0) * h - .5; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); a = (x - x0)[:, None]; b = (y - y0)[:, None]; g = lambda i, j: X[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)].astype(np.float32)
    return (g(x0, y0) * (1 - a) + g(x0 + 1, y0) * a) * (1 - b) + (g(x0, y0 + 1) * (1 - a) + g(x0 + 1, y0 + 1) * a) * b
def mat_noeud(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    M = np.eye(4); q = n.get("rotation"); s = n.get("scale")
    if q: x, y, z, w = q; M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    if s: M[:3, :3] = M[:3, :3] * np.array(s)
    if n.get("translation"): M[:3, 3] = n["translation"]
    return M
def charge(noms=("TBM960_FUSELAGE",), lod=0, rot={}):
    """rot : nom de noeud -> matrice 3x3 locale (portes)"""
    A = dict(P=[], N=[], U=[], T=[], M=[], O=[]); mats = []; noeuds = []; base = 0
    for nm in noms:
        f = RAC + "/projet/model/%s_LOD%d" % (nm, lod); g = json.load(open(f + ".gltf", encoding="utf-8")); b = open(f + ".bin", "rb").read()
        def acc(i):
            a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = NC[a["type"]]; dt = np.dtype(CT[a["componentType"]]); st = v.get("byteStride")
            if st and st != dt.itemsize * c: return np.lib.stride_tricks.as_strided(np.frombuffer(b, dt, offset=o, count=(st * (a["count"] - 1)) // dt.itemsize + c), (a["count"], c), (st, dt.itemsize)).copy()
            return np.frombuffer(b, dt, a["count"] * c, o).reshape(-1, c) if c > 1 else np.frombuffer(b, dt, a["count"], o)
        for an in g.get("animations", []):
            if an.get("name") in rot:
                fr_ = rot[an["name"]]
                for c in an["channels"]:
                    sa = an["samplers"][c["sampler"]]; t_ = acc(sa["input"]).astype(float); v_ = acc(sa["output"]).astype(float); x_ = fr_ * t_[-1]; i_ = int(np.clip(np.searchsorted(t_, x_) - 1, 0, max(len(t_) - 2, 0))); j_ = min(i_ + 1, len(t_) - 1); w_ = 0 if j_ == i_ else (x_ - t_[i_]) / max(t_[j_] - t_[i_], 1e-9); a_, b_ = v_[i_], v_[j_]
                    if c["target"]["path"] == "rotation" and a_ @ b_ < 0: b_ = -b_
                    if c["target"]["path"] == "rotation":
                        th = np.arccos(np.clip(a_ @ b_, -1, 1)); q_ = a_ if th < 1e-6 else (np.sin((1 - w_) * th) * a_ + np.sin(w_ * th) * b_) / np.sin(th); q_ = q_ / np.linalg.norm(q_)
                    else: q_ = a_ + w_ * (b_ - a_)
                    g["nodes"][c["target"]["node"]][c["target"]["path"]] = q_.tolist()
        m0 = len(mats)
        for m in g["materials"]:
            t = (m.get("pbrMetallicRoughness", {}) or {}).get("baseColorTexture"); u = None
            if t: tt = g["textures"][t["index"]]; s = tt.get("source"); s = s if s is not None else list(tt["extensions"].values())[0]["source"]; u = os.path.basename(g["images"][s]["uri"]).replace(".DDS", "").replace(".dds", ""); u = u if u.lower().endswith(".png") else u + ".png"
            mats.append(dict(nom=m["name"], alpha=m.get("alphaMode", "OPAQUE"), deux=bool(m.get("doubleSided")), tex=u, coul=(m.get("pbrMetallicRoughness", {}) or {}).get("baseColorFactor", [1, 1, 1, 1]), emis=m.get("emissiveFactor")))
        def va(i, W):
            nonlocal base
            n = g["nodes"][i]; M = W @ mat_noeud(n)
            if False: R = np.eye(4); R[:3, :3] = rot[n["name"]]; M = M @ R
            if "mesh" in n:
                for p in g["meshes"][n["mesh"]]["primitives"]:
                    P = acc(p["attributes"]["POSITION"]).astype(np.float32); P = (P @ M[:3, :3].T + M[:3, 3]) / IN; N = acc(p["attributes"]["NORMAL"]).astype(np.float32); N = N[:, :3] @ M[:3, :3].T
                    U = acc(p["attributes"]["TEXCOORD_0"]).astype(np.float32) if "TEXCOORD_0" in p["attributes"] else np.zeros((len(P), 2), np.float32); T = acc(p["indices"]).astype(np.int64).reshape(-1, 3)
                    A["P"].append(P); A["N"].append(N); A["U"].append(U); A["T"].append(T + base); A["M"].append(np.full(len(T), m0 + p["material"])); A["O"].append(np.full(len(T), len(noeuds))); base += len(P)
                noeuds.append(n.get("name"))
            for c in n.get("children", []): va(c, M)
        for r in g["scenes"][g.get("scene", 0)]["nodes"]: va(r, np.eye(4))
    S = {k: np.concatenate(v) for k, v in A.items()}; S["mats"] = mats; S["noeuds"] = noeuds; S["U"] = S["U"].astype(np.float32); return S
def raster(E, tid, W, H, Zb, Id):
    """E : (n,3,3) x px, y px, 1/z"""
    x0 = np.clip(np.floor(E[:, :, 0].min(1) - .5), 0, W - 1).astype(np.int64); x1 = np.clip(np.ceil(E[:, :, 0].max(1) - .5), 0, W - 1).astype(np.int64); y0 = np.clip(np.floor(E[:, :, 1].min(1) - .5), 0, H - 1).astype(np.int64); y1 = np.clip(np.ceil(E[:, :, 1].max(1) - .5), 0, H - 1).astype(np.int64)
    A, B, C = E[:, 0], E[:, 1], E[:, 2]; ar = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0]); s = np.maximum(x1 - x0, y1 - y0) + 1; bon = (np.abs(ar) > 1e-9) & (E[:, :, 0].max(1) > 0) & (E[:, :, 0].min(1) < W) & (E[:, :, 1].max(1) > 0) & (E[:, :, 1].min(1) < H)
    lim = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024, 1536, 4096]; prev = 0
    for k in lim:
        I = np.nonzero(bon & (s > prev) & (s <= k))[0]; prev = k
        if not len(I): continue
        pas = max(1, int(1.2e7 // (k * k))); gy, gx = np.mgrid[0:k, 0:k]; gx = gx.ravel(); gy = gy.ravel()
        for i0 in range(0, len(I), pas):
            J = I[i0:i0 + pas]; X = x0[J][:, None] + gx; Y = y0[J][:, None] + gy; ok = (X <= x1[J][:, None]) & (Y <= y1[J][:, None]); px = X + .5; py = Y + .5; a, b, c = A[J], B[J], C[J]; d = ar[J][:, None]
            w0 = ((b[:, :1] - px) * (c[:, 1:2] - py) - (b[:, 1:2] - py) * (c[:, :1] - px)) / d; w1 = ((c[:, :1] - px) * (a[:, 1:2] - py) - (c[:, 1:2] - py) * (a[:, :1] - px)) / d; w2 = 1 - w0 - w1; ok &= (w0 >= -1e-7) & (w1 >= -1e-7) & (w2 >= -1e-7)
            r, q = np.nonzero(ok)
            if not len(r): continue
            iz = w0[r, q] * a[r, 2] + w1[r, q] * b[r, 2] + w2[r, q] * c[r, 2]; p = Y[r, q] * W + X[r, q]; m = iz > Zb[p]; r, iz, p = r[m], iz[m], p[m]; o = np.argsort(iz, kind="stable"); Zb[p[o]] = iz[o]; Id[p[o]] = tid[J[r[o]]]
def coupe(V, tid, z0=.15):
    """V (n,3,3) dans le repere camera ; coupe par le plan proche"""
    z = V[:, :, 2]; d = z > z0; n = d.sum(1); L = [V[n == 3]]; I = [tid[n == 3]]
    for i in np.nonzero((n == 1) | (n == 2))[0]:
        P = V[i]; q = []
        for k in range(3):
            a, b = P[k], P[(k + 1) % 3]
            if a[2] > z0: q.append(a)
            if (a[2] > z0) != (b[2] > z0): t = (z0 - a[2]) / (b[2] - a[2]); q.append(a + t * (b - a))
        for k in range(1, len(q) - 1): L.append(np.array([[q[0], q[k], q[k + 1]]])); I.append(tid[i:i + 1])
    return np.concatenate(L), np.concatenate(I)
def vue(S, oeil, vers, champ=80.0, W=1400, H=None, haut=(0, 1, 0), sim=True, dos=True, sortie=None, livree=None, ciel=(150, 185, 215), ao=True, expo=1.0):
    """champ : angle horizontal en degres ; dos : pointe en magenta les faces de dos vues en premier (invisibles dans le simulateur)"""
    H = H or int(W * .7); o = np.array(oeil, float); d = np.array(vers, float); d /= np.linalg.norm(d); r = np.cross(d, haut); r /= np.linalg.norm(r); u = np.cross(r, d); f = .5 * W / math.tan(math.radians(champ) / 2)
    P, T = S["P"], S["T"]; V = P - o; V = np.stack([V @ r, V @ u, V @ d], 1); Tv = V[T]; A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; Ng = np.cross(B - A, C - A); face = np.einsum("ij,ij->i", Ng, o - A) > 0; op = np.array([m["alpha"] != "BLEND" for m in S["mats"]])[S["M"]]; deux = np.array([m["deux"] for m in S["mats"]])[S["M"]]
    tx, ty = .5 * W / f * 1.001, .5 * H / f * 1.001; z_ = Tv[:, :, 2]; devant = (z_.max(1) > .15) & ~(Tv[:, :, 0] > tx * np.abs(z_) + 1e-6).all(1) & ~(Tv[:, :, 0] < -tx * np.abs(z_) - 1e-6).all(1) & ~(Tv[:, :, 1] > ty * np.abs(z_) + 1e-6).all(1) & ~(Tv[:, :, 1] < -ty * np.abs(z_) - 1e-6).all(1)
    def passe(sel):
        i = np.nonzero(sel & devant)[0]; Vv, ti = coupe(Tv[i], i); E = np.stack([W / 2 + f * Vv[:, :, 0] / Vv[:, :, 2], H / 2 - f * Vv[:, :, 1] / Vv[:, :, 2], 1 / Vv[:, :, 2]], 2); Zb = np.zeros(W * H); Id = np.full(W * H, -1, np.int64); raster(E, ti, W, H, Zb, Id); return Zb, Id
    yy, xx = np.mgrid[0:H, 0:W]; D = d + ((xx.ravel() + .5 - W / 2) / f)[:, None] * r - ((yy.ravel() + .5 - H / 2) / f)[:, None] * u
    def bary(Id):
        k = np.nonzero(Id >= 0)[0]; t = Id[k]; a, e1, e2 = A[t], B[t] - A[t], C[t] - A[t]; q = np.cross(D[k], e2); de = np.einsum("ij,ij->i", e1, q); de = np.where(np.abs(de) < 1e-12, 1e-12, de); s = o - a; b1 = np.einsum("ij,ij->i", s, q) / de; qq = np.cross(s, e1); b2 = np.einsum("ij,ij->i", D[k], qq) / de; b1 = np.clip(b1, 0, 1); b2 = np.clip(b2, 0, 1 - b1); return k, t, b1, b2
    def couleur(Id):
        k, t, b1, b2 = bary(Id); w = np.stack([1 - b1 - b2, b1, b2], 1); uv = np.einsum("ij,ijk->ik", w, S["U"][T[t]]); n = np.einsum("ij,ijk->ik", w, S["N"][T[t]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; dd = D[k] / np.linalg.norm(D[k], axis=1)[:, None]; col = np.zeros((len(k), 4)); brut = np.zeros((len(k), 3)); M_ = S["M"][t]
        for mi in np.unique(M_):
            j = M_ == mi; m = S["mats"][mi]; c = np.array(m["coul"], float) * 255
            if m["tex"]:
                fi = RAC + "/projet/texture/" + m["tex"]
                if livree and os.path.exists(RAC + "/projet/" + livree + "/" + m["tex"]): fi = RAC + "/projet/" + livree + "/" + m["tex"]
                q = bil(tex(fi), uv[j, 0], uv[j, 1]).astype(float); brut[j] = q[:, :3]
                if ao and m["alpha"] != "BLEND":
                    fc = fi.replace("_ALBD", "_COMP")
                    if os.path.exists(fc): q[:, :3] *= (.35 + .65 * bil(tex(fc)[:, :, :1], uv[j, 0], uv[j, 1]) / 255.0)
                q *= np.array(m["coul"]); col[j] = q
            else: col[j] = c
        l = .42 + .58 * np.clip(-np.einsum("ij,ij->i", n, dd), 0, 1); col[:, :3] *= l[:, None] * expo; return k, col, brut
    fr = face | deux if sim else np.ones(len(T), bool); Zb, Id = passe(op & fr); im = np.tile(np.array(ciel, float), (W * H, 1)); k, col, brut = couleur(Id); im[k] = col[:, :3]; Br = np.zeros((W * H, 3), np.float32); Br[k] = brut
    nb = np.array([m["alpha"] == "BLEND" for m in S["mats"]])[S["M"]]; et = np.array(["ETIQUETTES" in m["nom"] for m in S["mats"]])[S["M"]]
    Zg, Ig = passe(nb & ~et & fr); v = Zg > Zb; im[v] = im[v] * .80 + np.array([20, 40, 55]) * .20
    Ze, Ie = passe(et & fr); Ie[Ze * 1.004 + 1e-9 < Zb] = -1; ke, ce, _ = couleur(Ie); al = ce[:, 3:4] / 255; im[ke] = im[ke] * (1 - al) + ce[:, :3] * al
    if dos and sim:
        Z1, I1 = passe(op); mg = (Z1 > Zb * 1.002 + 1e-9) & (I1 >= 0); im[mg] = im[mg] * .45 + np.array([255, 0, 220]) * .55
    else: mg = None; I1 = Id
    im = np.clip(im, 0, 255).reshape(H, W, 3).astype(np.uint8)
    if sortie: Image.fromarray(im).save(sortie, quality=92)
    pos = np.full((W * H, 3), np.nan); z = Zb > 0; pos[z] = o + D[z] / Zb[z][:, None]
    return dict(verre=(Ig >= 0).reshape(H, W), brut=Br.reshape(H, W, 3), im=im, Id=Id.reshape(H, W), I1=I1.reshape(H, W), pos=pos.reshape(H, W, 3), mg=None if mg is None else mg.reshape(H, W), Zb=Zb.reshape(H, W))

def amas(r, S, m, nom, mini=12):
    from scipy import ndimage as nd
    L, n = nd.label(nd.binary_dilation(m, iterations=1)); L[~m] = 0
    if not n: return
    t = np.bincount(L.ravel(), minlength=n + 1); t[0] = 0
    for i in np.argsort(-t)[:14]:
        if t[i] < mini: break
        y, x = np.nonzero(L == i); p = r["pos"][y, x]; p = p[~np.isnan(p[:, 0])]; ids = r["Id"][y, x]; ids = ids[ids >= 0]; q = (np.percentile(p, 5, axis=0), np.percentile(p, 95, axis=0)) if len(p) else None; mt = S["mats"][np.bincount(S["M"][ids]).argmax()]["nom"] if len(ids) else "-"; nd_ = S["noeuds"][np.bincount(S["O"][ids]).argmax()] if len(ids) else "-"
        i1 = r["I1"][y, x]; i1 = i1[i1 >= 0]; av = ""
        if nom == "DOS" and len(i1): c = S["P"][S["T"][i1]].mean(1); av = " | face de dos x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f mat %s" % (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max(), S["mats"][np.bincount(S["M"][i1]).argmax()]["nom"])
        print("   %s %d px  px %d..%d,%d..%d  %s  %s %s%s" % (nom, t[i], x.min(), x.max(), y.min(), y.max(), "x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (q[0][0], q[1][0], q[0][1], q[1][1], q[0][2], q[1][2]) if q else "", mt, nd_, av), flush=True)
if __name__ == "__main__":
    J = json.load(open(sys.argv[1], encoding="utf-8")); S = None; cle = None
    for v in J:
        t0 = time.time(); ro = v.pop("rot", {}); k = json.dumps(ro)
        if k != cle: S = charge(rot=ro); cle = k
        n = v.pop("nom"); r = vue(S, v.pop("oeil"), v.pop("vers"), sortie=ICI + "/" + n + ".jpg", **v); print(n, "%.0f s" % (time.time() - t0), flush=True); B = r["brut"]; R_, G_, B_ = B[..., 0], B[..., 1], B[..., 2]
        amas(r, S, (G_ > R_ + 8) & (G_ > B_ + 2) & (G_ > 90) & (R_ > .55 * G_), "VERT"); amas(r, S, (r["Id"] < 0) & ~r["verre"], "TROU"); amas(r, S, r["mg"], "DOS", 25) if r["mg"] is not None else None
