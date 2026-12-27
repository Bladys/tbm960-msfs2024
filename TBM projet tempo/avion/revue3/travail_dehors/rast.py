# rendu maison sur les glTF livres : elimine les faces de dos comme le simulateur ; magenta = une face de dos, donc absente dans le jeu, etait la premiere sur le rayon
import sys, time; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from PIL import Image
Image.MAX_IMAGE_PIXELS = None; T_ = P.replace("model/", "texture/"); _I = {}
def tex(n):
    if n not in _I:
        try: _I[n] = np.asarray(Image.open(T_ + n).convert("RGB"))
        except Exception: _I[n] = None
    return _I[n]
def charge(fichiers=("TBM960_CAPOT_LOD0", "TBM960_FUSELAGE_LOD0", "TBM960_TRAIN_LOD0", "TBM960_HELICE_LOD0", "TBM960_MOTEUR_LOD0"), exclus=("PROP_ROTATION_MESH", "ROUE_FLOUE")):
    S = []
    for f in fichiers:
        m = M(f); g = m.g
        for i, x in enumerate(g["nodes"]):
            if "mesh" not in x or x["name"] in exclus: continue
            for p in g["meshes"][x["mesh"]]["primitives"]:
                mt = g["materials"][p["material"]]; A = p["attributes"]; mw = m.mw[i] if "skin" not in x else np.eye(4); v = m.acc(A["POSITION"]).astype(float); w = (v @ mw[:3, :3].T + mw[:3, 3]) / .0254; no = m.acc(A["NORMAL"]).astype(float) @ np.linalg.inv(mw[:3, :3]); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9); idx = m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3)
                if np.linalg.det(mw[:3, :3]) < 0: idx = idx[:, ::-1]
                b = mt.get("pbrMetallicRoughness", {}); t = b.get("baseColorTexture"); im = g["images"][g["textures"][t["index"]].get("source", 0)]["uri"] if t else None
                S.append(dict(nom=x["name"], mat=mt["name"], ds=mt.get("doubleSided", False), alpha=mt.get("alphaMode", "OPAQUE"), v=w, n=no, uv=m.acc(A["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in A else np.zeros((len(w), 2)), idx=idx, img=os.path.basename(im) if im else None, fac=b.get("baseColorFactor", [1, 1, 1, 1])))
    return S
def rend(S, centre, d, large, nom, L=900, ratio=.7, lum=(.75, .6, .45), sans=()):
    t0 = time.time(); z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array([1., 0, 0]); y = np.cross(z, x); c = np.array(centre, float); H = int(L * ratio); e = L / large; f = large * 70 / 36; cam = c + z * f; lum = np.array(lum) / np.linalg.norm(lum)
    ZA = np.full((H, L), 1e9); ZF = np.full((H, L), 1e9); IDO = np.full((H, L), -1); BK = np.zeros((H, L), bool); BO = np.full((H, L), -1); C = np.zeros((H, L, 3)); C[:] = (150, 175, 205)
    for k, o in enumerate(S):
        if o["alpha"] == "BLEND" or o["nom"] in sans or o["mat"] in ("TBM960_HUBLOTS",): continue
        q = o["v"] - cam; X, Y, Z = q @ x, q @ y, -(q @ z); ok = Z > 1.0; zz = np.where(ok, Z, 1); sx = L / 2 + X * f / zz * e; sy = H / 2 - Y * f / zz * e
        t = o["idx"]; tx, ty, tz = sx[t], sy[t], Z[t]; g = ok[t].all(1) & (tx.max(1) > 0) & (tx.min(1) < L) & (ty.max(1) > 0) & (ty.min(1) < H); a2 = (tx[:, 1] - tx[:, 0]) * (ty[:, 2] - ty[:, 0]) - (tx[:, 2] - tx[:, 0]) * (ty[:, 1] - ty[:, 0]); J = np.nonzero(g & (np.abs(a2) > 1e-9))[0]
        im = tex(o["img"]) if o["img"] else None
        for j in J:
            x0, x1 = max(int(np.ceil(tx[j].min() - .5)), 0), min(int(np.floor(tx[j].max() - .5)), L - 1); y0, y1 = max(int(np.ceil(ty[j].min() - .5)), 0), min(int(np.floor(ty[j].max() - .5)), H - 1)
            if x1 < x0 or y1 < y0: continue
            px = np.arange(x0, x1 + 1) + .5; py = (np.arange(y0, y1 + 1) + .5)[:, None]; A2 = a2[j]
            w1 = ((px - tx[j, 0]) * (ty[j, 2] - ty[j, 0]) - (tx[j, 2] - tx[j, 0]) * (py - ty[j, 0])) / A2; w2 = ((tx[j, 1] - tx[j, 0]) * (py - ty[j, 0]) - (px - tx[j, 0]) * (ty[j, 1] - ty[j, 0])) / A2; w0 = 1 - w1 - w2; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any(): continue
            iz = w0 / tz[j, 0] + w1 / tz[j, 1] + w2 / tz[j, 2]; zp = 1 / np.where(m, iz, 1); sl = (slice(y0, y1 + 1), slice(x0, x1 + 1)); face = A2 < 0
            u = m & (zp < ZA[sl]); ZA[sl][u] = zp[u]; dos = not face and not o["ds"]; BK[sl][u] = dos; BO[sl][u] = k
            if dos: continue
            u = m & (zp < ZF[sl])
            if not u.any(): continue
            ZF[sl][u] = zp[u]; IDO[sl][u] = k; b0, b1, b2 = (w0 / tz[j, 0] * zp)[u], (w1 / tz[j, 1] * zp)[u], (w2 / tz[j, 2] * zp)[u]; n = o["n"][t[j]]; nn = b0[:, None] * n[0] + b1[:, None] * n[1] + b2[:, None] * n[2]; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); sh = .42 + .58 * np.clip(nn @ lum, 0, 1) + .12 * np.clip(nn @ z, 0, 1)
            if im is not None: uv = o["uv"][t[j]]; uu = b0[:, None] * uv[0] + b1[:, None] * uv[1] + b2[:, None] * uv[2]; col = im[(uu[:, 1] * im.shape[0]).astype(int) % im.shape[0], (uu[:, 0] * im.shape[1]).astype(int) % im.shape[1]].astype(float)
            else: col = np.array(o["fac"][:3]) * 255
            C[sl][u] = np.clip(col * sh[:, None], 0, 255)
    trou = BK & (ZF - ZA > .02); C2 = C.copy(); C2[trou] = (255, 0, 255); Image.fromarray(np.uint8(C2)).save(D_ + nom + ".png"); np.savez_compressed(D_ + nom + "_r.npz", IDO=IDO, BO=BO, trou=trou, Z=ZF); from collections import Counter
    print(nom, "%.0f s" % (time.time() - t0), "| dos d'abord :", int(trou.sum()), "px", Counter(S[k]["nom"] + "/" + S[k]["mat"] for k in BO[trou]).most_common(5), flush=True)
D_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors/"
if __name__ == "__main__":
    S = charge(); print(len(S), "lots", sorted({(o["mat"], o["ds"], o["alpha"]) for o in S}))
    for v in json.load(open(D_ + sys.argv[1])): rend(S, **v)
