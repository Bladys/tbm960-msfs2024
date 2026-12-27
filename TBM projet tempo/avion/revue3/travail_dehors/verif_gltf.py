import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *
for n in ("TBM960_CAPOT_LOD0", "TBM960_FUSELAGE_LOD0", "TBM960_TRAIN_LOD0", "TBM960_HELICE_LOD0", "TBM960_CAPOT_LOD1", "TBM960_FUSELAGE_LOD1", "TBM960_FUSELAGE_LOD2", "TBM960_CAPOT_LOD2"):
    m = M(n); g = m.g; print("==", n)
    for i, x in enumerate(g["nodes"]):
        if "mesh" not in x: continue
        for p in g["meshes"][x["mesh"]]["primitives"]:
            A = p["attributes"]; mw = m.mw[i]; v = m.acc(A["POSITION"]).astype(float); no = m.acc(A["NORMAL"]).astype(float); uv = m.acc(A["TEXCOORD_0"]).astype(float); idx = m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3)
            if "JOINTS_0" in A: w = v; wn = no
            else: w = v @ mw[:3, :3].T + mw[:3, 3]; wn = no @ np.linalg.inv(mw[:3, :3])
            w = w / .0254; wn /= np.maximum(np.linalg.norm(wn, axis=1, keepdims=True), 1e-9)
            t = w[idx]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(f, axis=1) / 2; fn = f / np.maximum(2 * ar[:, None], 1e-12)
            if np.linalg.det(mw[:3, :3]) < 0: fn = -fn
            cs = np.einsum("fcx,fx->fc", wn[idx], fn); mauv = (cs < np.cos(np.radians(70))).any(1) & (ar > 1e-4); inv = (cs < 0).any(1) & (ar > 1e-4); mat = g["materials"][p["material"]]["name"] if "material" in p else "-"
            # uv renversees ou ecrasees
            q = uv[idx]; au = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])) / 2
            gr = (ar > .3) & (au < 1e-9)
            nn = ~np.isfinite(no).all(1)
            if mauv.sum() or gr.sum() or nn.any():
                k = np.where(mauv)[0]; k = k[np.argsort(-ar[k])][:4]
                print("%-26s %-22s tri %6d | normale>70 deg : %4d (%.2f po2), retournees %3d (%.2f po2) | uv nulles %d | NaN %d" % (x["name"], mat, len(idx), mauv.sum(), ar[mauv].sum(), inv.sum(), ar[inv].sum(), gr.sum(), nn.sum()), [(np.round(t[j].mean(0), 1).tolist(), round(float(ar[j]), 3)) for j in k])
