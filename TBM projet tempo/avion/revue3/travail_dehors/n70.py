import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from trait import *
for mat in ("TBM960_FUSELAGE_AR", "TBM960_EMPENNAGE", "TBM960_FUSELAGE_AV"):
    for n, mt, w, uv, idx, no in prims("FUSELAGE_MESH", mat):
        t = w[idx]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(f, axis=1) / 2; fn = f / np.maximum(2 * ar[:, None], 1e-12); nn = no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9); cs = np.einsum("fcx,fx->fc", nn[idx], fn); an = np.degrees(np.arccos(np.clip(cs, -1, 1)))
        for seuil in (45, 70): b = (an > seuil).any(1) & (ar > .02); print(mt, "ecart >", seuil, ":", b.sum(), "faces de plus de .02 po2,", round(float(ar[b].sum()), 2), "po2")
        b = np.where((an > 45).any(1) & (ar > .08))[0]; b = b[np.argsort(-ar[b])][:22]
        for j in b: print("   ", np.round(t[j].mean(0), 1).tolist(), "aire %.2f" % ar[j], "ecarts", np.round(an[j]).tolist(), "n face", np.round(fn[j], 2).tolist())
