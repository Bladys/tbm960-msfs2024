import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from PIL import Image
Image.MAX_IMAGE_PIXELS = None
T = P.replace("model/", "texture/"); m = M("TBM960_FUSELAGE_LOD0"); g = m.g; tex = {}
def prims(noeud=None, mat=None):
    for i, x in enumerate(g["nodes"]):
        if "mesh" not in x or (noeud and x["name"] != noeud): continue
        for p in g["meshes"][x["mesh"]]["primitives"]:
            mt = g["materials"][p["material"]]["name"]
            if mat and mt != mat: continue
            A = p["attributes"]; mw = m.mw[i]; v = m.acc(A["POSITION"]).astype(float); w = (v @ mw[:3, :3].T + mw[:3, 3]) / .0254; yield x["name"], mt, w, m.acc(A["TEXCOORD_0"]).astype(float), m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3), m.acc(A["NORMAL"]).astype(float) @ np.linalg.inv(mw[:3, :3])
def image(mt):
    if mt not in tex: tex[mt] = np.asarray(Image.open(T + mt + "_ALBD.png").convert("RGB"))
    return tex[mt]
if __name__ == "__main__":
    n, mt, w, uv, idx, no = next(prims("FUSELAGE_MESH", "TBM960_FUSELAGE_AR")); I = image(mt); H, L = I.shape[:2]; print(I.shape)
    c = w[idx].mean(1); fn = np.cross(w[idx][:, 1] - w[idx][:, 0], w[idx][:, 2] - w[idx][:, 0]); ar = np.linalg.norm(fn, axis=1); fn /= ar[:, None]
    for cote in (1, -1):
        for a, y in ((-309, 24.1), (-312, 24.2), (-316, 24.2), (-320, 24.3), (-324, 24.7), (-326, 24.9), (-328, 25.0), (-332, 25.4), (-340, 26.2)):
            # intersection d'un rayon lateral avec la peau
            t = w[idx]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; d = np.array([-cote, 0, 0.]); o = np.array([cote * 40., y, a]); h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - t[:, 0]; u = f * (s * h).sum(1); q = np.cross(s, e1); vv = f * (d * q).sum(1); k = f * (e2 * q).sum(1); b = np.where(ok & (u >= 0) & (vv >= 0) & (u + vv <= 1) & (k > 0), k, 1e9); j = b.argmin()
            if b[j] > 1e8: print(cote, a, y, "rien"); continue
            tx = uv[idx[j]]; p = tx[0] * (1 - u[j] - vv[j]) + tx[1] * u[j] + tx[2] * vv[j]; print(cote, "a %.0f y %.1f x %.2f" % (a, y, o[0] + d[0] * b[j]), I[int(p[1] * H) % H, int(p[0] * L) % L])
