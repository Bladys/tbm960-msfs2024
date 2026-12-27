import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from PIL import Image
Image.MAX_IMAGE_PIXELS = None; m = M("TBM960_FUSELAGE_LOD0"); I = {k: np.asarray(Image.open(P.replace("model/", "texture/") + "TBM960_FUSELAGE_AR_%s.png" % k).convert("RGB")).astype(int) for k in ("ALBD", "COMP", "NORM")}
for i, x in enumerate(m.g["nodes"]):
    if x.get("name") != "FUSELAGE_MESH": continue
    for p in m.g["meshes"][x["mesh"]]["primitives"]:
        if m.g["materials"][p["material"]]["name"] != "TBM960_FUSELAGE_AR": continue
        A = p["attributes"]; w = m.acc(A["POSITION"]).astype(float) / .0254; no = m.acc(A["NORMAL"]).astype(float); uv = m.acc(A["TEXCOORD_0"]).astype(float); t = m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3); q = w[t]; c = q.mean(1)
        # aretes de bord : meme place, deux sommets differents (couture de l'atlas ou de la normale)
        z = (np.abs(np.abs(c[:, 0]) - 7.2) < 3) & (c[:, 1] > 9) & (c[:, 1] < 15) & (c[:, 2] < -340) & (c[:, 2] > -368); tt = t[z]
        E = {}
        for a in tt:
            for u, v in ((0, 1), (1, 2), (2, 0)):
                k = tuple(sorted((tuple(np.round(w[a[u]] / .002).astype(int)), tuple(np.round(w[a[v]] / .002).astype(int))))); E.setdefault(k, []).append((a[u], a[v]))
        for s in (1, -1):
            R = []
            for k, l in E.items():
                if len(l) == 2:
                    (a, b), (d, e) = l
                    if np.linalg.norm(w[a] - w[d]) > .01: d, e = e, d
                    if (np.abs(uv[a] - uv[d]).max() > .002 or np.abs(uv[b] - uv[e]).max() > .002) and w[a][0] * s > 0:
                        M1, M2 = (uv[a] + uv[b]) / 2, (uv[d] + uv[e]) / 2; g_ = [I[n][int(M_[1] * I[n].shape[0]) % I[n].shape[0], int(M_[0] * I[n].shape[1]) % I[n].shape[1]].tolist() for n in ("ALBD", "COMP") for M_ in (M1, M2)]; R.append((np.round((w[a] + w[b]) / 2, 1).tolist(), "normales %.1f deg" % np.degrees(np.arccos(np.clip(no[a] @ no[d], -1, 1))), *g_))
            R.sort(key=lambda r: -r[0][2]); print("cote", s, len(R), "aretes de couture"); [print("  ", r) for r in R[::max(1, len(R) // 14)]]
