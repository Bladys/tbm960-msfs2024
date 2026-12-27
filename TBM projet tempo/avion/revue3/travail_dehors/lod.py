# les niveaux de detail portent-ils la bonne image ? couleur au centre de chaque triangle, comparee a la peau du LOD0 au meme endroit
import sys, glob; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from PIL import Image; from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None; T_ = P.replace("model/", "texture/"); _I = {}
def tex(n):
    if n not in _I:
        try: _I[n] = np.asarray(Image.open(T_ + n).convert("RGB")).astype(np.int16)
        except Exception: _I[n] = None
    return _I[n]
def pts(f, N=120000):
    m = M(f); g = m.g; R = {}; rng = np.random.default_rng(1)
    for i, x in enumerate(g["nodes"]):
        if "mesh" not in x: continue
        for p in g["meshes"][x["mesh"]]["primitives"]:
            mt = g["materials"][p["material"]]; b = mt.get("pbrMetallicRoughness", {}).get("baseColorTexture")
            if not b or mt.get("alphaMode") == "BLEND": continue
            im = tex(os.path.basename(g["images"][g["textures"][b["index"]].get("source", 0)]["uri"]))
            if im is None: continue
            A = p["attributes"]; mw = m.mw[i] if "skin" not in x else np.eye(4); v = m.acc(A["POSITION"]).astype(float); w = (v @ mw[:3, :3].T + mw[:3, 3]) / .0254; uv = m.acc(A["TEXCOORD_0"]).astype(float); t = m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3); q = w[t]; fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = np.linalg.norm(fn, axis=1); fn /= np.maximum(ar[:, None], 1e-12)
            if ar.sum() <= 0: continue
            n = int(min(N, max(500, ar.sum() / 2 * 3))); j = rng.choice(len(t), n, p=ar / ar.sum()); a, c = rng.random(n), rng.random(n); s = a + c > 1; a[s], c[s] = 1 - a[s], 1 - c[s]; W_ = np.stack([1 - a - c, a, c], 1); X = np.einsum("ij,ijk->ik", W_, q[j]); U = np.einsum("ij,ijk->ik", W_, uv[t[j]]); C = im[(U[:, 1] * im.shape[0]).astype(int) % im.shape[0], (U[:, 0] * im.shape[1]).astype(int) % im.shape[1]]
            R.setdefault(mt["name"], []).append((X, fn[j], C, np.array([x["name"]] * n)))
    return {k: tuple(np.concatenate(z) for z in zip(*v)) for k, v in R.items()}
for piece in sys.argv[1:]:
    A = pts("TBM960_%s_LOD0" % piece, 400000)
    for f in sorted(glob.glob(P + "TBM960_%s_LOD[1-9].gltf" % piece)):
        nom = os.path.basename(f)[:-5]; B = pts(nom, 60000)
        for mat, (X, Nn, C, no) in B.items():
            if mat not in A: print(nom, mat, "absent du LOD0"); continue
            Y, Ny, Cy, _ = A[mat]; d, i = cKDTree(Y).query(X, k=6); ok = (np.einsum("ij,ikj->ik", Nn, Ny[i]) > .5) & (d < .7); D = np.where(ok, np.abs(C[:, None] - Cy[i]).max(2), 999).min(1); v = ok.any(1); bad = v & (D > 60); q = bad.sum() / max(v.sum(), 1)
            print(nom, mat, "points %d, ecart de couleur > 60 : %.2f %%" % (v.sum(), 100 * q), [np.round(X[k], 1).tolist() + [no[k]] + C[k].tolist() for k in np.where(bad)[0][:3]] if q > .004 else "")
