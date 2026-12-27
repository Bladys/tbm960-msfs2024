# ou la livree blanche garde-t-elle autre chose que du blanc sur la peau ? pour chaque triangle de peau, couleur moyenne
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from PIL import Image
Image.MAX_IMAGE_PIXELS = None; B = P.replace("model/", "texture.BLANC_NEUTRE/")
for f, noeuds, mat in (("TBM960_FUSELAGE_LOD0", ("FUSELAGE_MESH", "PORTE_CABINE_MESH", "PORTE_PILOTE_MESH", "ISSUE_MESH"), "TBM960_FUSELAGE_AV"), ("TBM960_FUSELAGE_LOD0", ("FUSELAGE_MESH", "PORTE_CABINE_MESH"), "TBM960_FUSELAGE_AR"), ("TBM960_CAPOT_LOD0", ("CAPOT_FIXE", "CAPOT_FIXE_2", "PORTE_G_MESH", "PORTE_D_MESH"), "TBM960_CAPOT"), ("TBM960_FUSELAGE_LOD0", None, "TBM960_EMPENNAGE"), ("TBM960_FUSELAGE_LOD0", None, "TBM960_OUVRANTS"), ("TBM960_TRAIN_LOD0", None, "TBM960_SOUTE")):
    m = M(f); I = np.asarray(Image.open(B + mat + "_ALBD.png").convert("RGB")).astype(int); H, L = I.shape[:2]
    for i, x in enumerate(m.g["nodes"]):
        if "mesh" not in x or (noeuds and x["name"] not in noeuds): continue
        for p in m.g["meshes"][x["mesh"]]["primitives"]:
            if m.g["materials"][p["material"]]["name"] != mat: continue
            A = p["attributes"]; mw = m.mw[i]; v = m.acc(A["POSITION"]).astype(float); w = (v @ mw[:3, :3].T + mw[:3, 3]) / .0254; uv = m.acc(A["TEXCOORD_0"]).astype(float); idx = m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3); t = w[idx]; f_ = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(f_, axis=1) / 2; c = t.mean(1); q = uv[idx].mean(1); col = I[(q[:, 1] * H).astype(int) % H, (q[:, 0] * L).astype(int) % L]
            r = (col[:, 0] - col[:, 1] > 60); print(x["name"], mat, "po2 rouges : %.2f" % ar[r].sum(), [(np.round(c[j], 1).tolist(), col[j].tolist(), round(float(ar[j]), 2)) for j in np.where(r)[0][np.argsort(-ar[r])][:6]])
