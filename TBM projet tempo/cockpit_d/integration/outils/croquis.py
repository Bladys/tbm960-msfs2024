# -*- coding: utf-8 -*-
"""croquis.py : image legere de la copie, sans Blender, sans carte graphique et sans file d'attente (un seul fil, une vingtaine de secondes). Les faces vues de dos sont absentes, comme dans le jeu : un trou se voit.
python croquis.py <sortie.jpg> [vue=oeil | numero de camera | x,y,a:x,y,a] [modules=FUSELAGE,COCKPIT,TABLETTE] [sans=NOEUD,...] [champ=.62] [taille=1120x630] [noms=1]
noms=1 ecrit aussi, pour une grille de points, le noeud vu (retrouver ce qui depasse)."""
import json, os, sys, time
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); I = ICI + "/.."; sys.path[:0] = [ICI, I + "/../socle"]; Image.MAX_IMAGE_PIXELS = None
import gltf_ecrit, vues, lieux
MOD = lieux.DST + "/model/"; TEX = lieux.DST + "/texture/"; CIEL = np.array([.60, .72, .88]); _T = {}


def mat4(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    x, y, z, w = n.get("rotation", (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1)), float); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = n.get("translation", (0, 0, 0)); return M


def image(j, k):
    if k is None: return None
    t = j["textures"][k]; s = t.get("source"); s = next(iter(t["extensions"].values()))["source"] if s is None else s; u = os.path.basename(j["images"][s]["uri"].replace("\\", "/"))
    if u not in _T:
        f = TEX + u; _T[u] = None
        if os.path.exists(f): im = Image.open(f).convert("RGBA"); q = 2048 if "GRAVURES" in u else 1024; im = im.resize((min(q, im.size[0]), min(q, im.size[1])), Image.BOX) if max(im.size) > q else im; _T[u] = np.asarray(im).astype(np.float32) / 255
    return _T[u]


def charge(modules, sans, niveau=0, verres=False):
    L = []
    for m in modules:
        k = niveau
        while not os.path.exists("%sTBM960_%s_LOD%d.gltf" % (MOD, m, k)): k -= 1
        d = gltf_ecrit.Doc("%sTBM960_%s_LOD%d.gltf" % (MOD, m, k)); j = d.j; par = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
        for i, n in enumerate(j["nodes"]):
            if "mesh" not in n or n["name"] in sans or "COLLISION" in n["name"] or n["name"].startswith(("TAB_ZONE", "TBM960_COL_")) or "OCCULTEUR" in n["name"]: continue
            M = np.eye(4); q = i
            while q is not None: M = mat4(j["nodes"][q]) @ M; q = par.get(q)
            for p in j["meshes"][n["mesh"]]["primitives"]:
                ma = j["materials"][p["material"]]; ex = ma.get("extensions", {}); dec = "ASOBO_material_geometry_decal" in ex; mode = ma.get("alphaMode", "OPAQUE")
                if ma["name"] in ("CKP_COLLISION", "CKP_OCCULTEUR", "TBM960_ZONE_DE_CLIC", "CKP_PRISE") or mode == "BLEND" and not dec and not verres: continue
                X = np.asarray(d.D[p["attributes"]["POSITION"]], float) @ M[:3, :3].T + M[:3, 3]; T = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(np.int64); uv = d.D[p["attributes"]["TEXCOORD_0"]] if "TEXCOORD_0" in p["attributes"] else np.zeros((len(X), 2), np.float32); uv = uv.view(np.float16) if uv.dtype == np.uint16 else uv; uv = np.asarray(uv, np.float32).reshape(-1, 2)
                b = ma.get("pbrMetallicRoughness", {}); L.append((n["name"], ma["name"], X[T] / .0254, uv[T], image(j, b.get("baseColorTexture", {}).get("index")), np.array(b.get("baseColorFactor", (1, 1, 1, 1)), np.float32), dec, mode != "OPAQUE", ma.get("doubleSided", False)))
    return L


def tire(L, o, v, champ, W, H, sortie, noms=False):
    o, v = np.asarray(o, float), np.asarray(v, float); a = v - o; a /= np.linalg.norm(a); d = np.cross(a, [0, 1., 0]); d /= np.linalg.norm(d); h = np.cross(d, a); f = H / 2 / champ; Z = np.full(W * H, 1e9); C = np.tile(CIEL, (W * H, 1)).astype(np.float32); Q = np.full(W * H, -1, np.int32); lum = [(np.array(x, float) / np.linalg.norm(x), p) for x, p in (((.3, 1, -.4), .5), ((-.6, .5, .6), .25), ((.7, .2, -.7), .25))]
    # x vers la gauche de l'avion : la droite de l'image est -x quand on regarde vers le nez
    for no, (n, mat, V, UV, im, fac, dec, trou, deux) in enumerate(L):
        P = V - o; P = np.stack([P @ d, P @ h, P @ a], -1); g = (P[..., 2] > .4).any(1); P, uv, V1 = P[g], UV[g], V[g]
        for _ in range(6):                                     # triangles a cheval sur le plan de l'oeil : coupes en quatre
            m = (P[..., 2] <= .4).any(1)
            if not m.any(): break
            A, B, D_ = P[m], uv[m], V1[m]; cut = lambda X: np.concatenate([np.stack(s, 1) for s in ((X[:, 0], (X[:, 0] + X[:, 1]) / 2, (X[:, 0] + X[:, 2]) / 2), ((X[:, 0] + X[:, 1]) / 2, X[:, 1], (X[:, 1] + X[:, 2]) / 2), ((X[:, 0] + X[:, 2]) / 2, (X[:, 1] + X[:, 2]) / 2, X[:, 2]), ((X[:, 0] + X[:, 1]) / 2, (X[:, 1] + X[:, 2]) / 2, (X[:, 0] + X[:, 2]) / 2))])
            A, B, D_ = cut(A), cut(B), cut(D_); k = (A[..., 2] > .4).any(1); P, uv, V1 = np.concatenate([P[~m], A[k]]), np.concatenate([uv[~m], B[k]]), np.concatenate([V1[~m], D_[k]])
        g = (P[..., 2] > .4).all(1); P, uv, V1 = P[g], uv[g], V1[g]
        if not len(P): continue
        s = np.stack([W / 2 + f * P[..., 0] / P[..., 2], H / 2 - f * P[..., 1] / P[..., 2]], -1); g = (s[..., 0].max(1) >= 0) & (s[..., 0].min(1) < W) & (s[..., 1].max(1) >= 0) & (s[..., 1].min(1) < H); aire = (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1]) - (s[:, 2, 0] - s[:, 0, 0]) * (s[:, 1, 1] - s[:, 0, 1]); g &= (aire < 0) | deux
        if not g.any(): continue
        P, uv, V1, s = P[g], uv[g], V1[g], s[g]; N = np.cross(V1[:, 1] - V1[:, 0], V1[:, 2] - V1[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; vu = -np.sign((N * (V1.mean(1) - o)).sum(1)); N *= vu[:, None]; ecl = .30 + sum(p * np.maximum(0, N @ l) for l, p in lum) * .9 + .22 * np.abs(N @ a)
        cote = np.maximum.reduce([np.linalg.norm(s[:, i] - s[:, (i + 1) % 3], axis=1) for i in range(3)]); K = np.clip(np.ceil(cote * 1.25).astype(int), 1, 4096); K = np.where(K > 24, (2 ** np.ceil(np.log2(K) * 4) ** .5 * 0 + np.ceil(K / 16) * 16).astype(int), K)
        for k in np.unique(K):
            q0 = np.nonzero(K == k)[0]; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); b = np.stack([i.ravel(), j.ravel()], 1); b = b[b.sum(1) <= k]; b = np.c_[k - b.sum(1), b] / k; bloc = max(1, 1500000 // len(b))
            for z in range(0, len(q0), bloc):
                q = q0[z:z + bloc]; iz = 1 / P[q][..., 2]; w = b[None] * iz[:, None, :]; prof = 1 / w.sum(-1); x = np.einsum("kc,tcd->tkd", b, s[q]); px, py = x[..., 0].astype(int), x[..., 1].astype(int); ok = (x[..., 0] >= 0) & (px < W) & (x[..., 1] >= 0) & (py < H); prof = prof - (.12 if dec else 0); id_ = np.where(ok, py * W + px, 0); ok &= prof < Z[id_]
                if not ok.any(): continue
                t, c = np.nonzero(ok); u = np.einsum("nc,ncd->nd", w[t, c] * (1 / w[t, c].sum(-1))[:, None], uv[q[t]]); col = np.tile(fac, (len(t), 1))
                if im is not None: hh, ww = im.shape[:2]; col = col * im[((u[:, 1] % 1) * hh).astype(int) % hh, ((u[:, 0] % 1) * ww).astype(int) % ww]
                if trou or dec: r = col[:, 3] > .4; t, c, col = t[r], c[r], col[r]
                if not len(t): continue
                I_, pr = id_[t, c], prof[t, c]; order = np.argsort(-pr, kind="stable"); I_, pr, col, t = I_[order], pr[order], col[order], t[order]; Z[I_] = pr; C[I_] = col[:, :3] if mat.startswith("TBM960_ECRAN") else np.clip(col[:, :3] * ecl[q[t]][:, None], 0, 1); Q[I_] = no
    if sortie is None: return Q.reshape(H, W), Z.reshape(H, W), (d, h, a, f)
    im = Image.fromarray((np.clip(C, 0, 1).reshape(H, W, 3) * 255).astype(np.uint8)); im = Image.fromarray((255 * (np.asarray(im) / 255.) ** (1 / 1.15)).astype(np.uint8)); os.makedirs(I + "/images", exist_ok=True); im.save(I + "/images/" + sortie, quality=88)
    if noms:
        G = Q.reshape(H, W); vus = {}
        for no, k in zip(*np.unique(G, return_counts=True)): y, x = np.nonzero(G == no); vus["%s [%s]" % (L[no][0], L[no][1]) if no >= 0 else "CIEL"] = (int(k), int(np.median(x)), int(np.median(y)))
        for n, (k, x, y) in sorted(vus.items(), key=lambda e: -e[1][0])[:int(noms)]: print("  %6.2f %%  autour de (%4d, %4d)  %s" % (100 * k / W / H, x, y, n))
    return Q.reshape(H, W), Z.reshape(H, W), (d, h, a, f)


if __name__ == "__main__":
    t0 = time.time(); A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); L = charge(O.get("modules", ",".join(lieux.VUS_DU_POSTE + ["COCKPIT", "TABLETTE"])).split(","), set(O.get("sans", "").split(",")), int(O.get("niveau", 0))); W, H = map(int, O.get("taille", "1120x630").split("x"))
    for f, vue in zip(A, O.get("vue", "oeil").split(";")):
        if vue == "oeil": o = np.array(vues.OEIL, float); l, ta = 5, -14; a = np.radians([l, ta]); v = o + [np.sin(-a[0]) * np.cos(a[1]), np.sin(a[1]), np.cos(a[0]) * np.cos(a[1])]; g = .62
        elif ":" in vue: o, v = (np.array([float(x) for x in q.split(",")]) for q in vue.split(":")); g = .62
        else: o, v = next((np.array(x[4], float), np.array(x[5], float)) for x in vues.VUES if str(x[0]) == vue); g = vues.champ()
        tire(L, o, v, float(O.get("champ", g)), W, H, f, int(O.get("noms", 0))); print("%s : %.0f s" % (f, time.time() - t0), flush=True)
