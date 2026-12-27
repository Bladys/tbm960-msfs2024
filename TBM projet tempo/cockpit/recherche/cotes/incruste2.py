import sys, json, numpy as np
from PIL import Image, ImageDraw
import incruste as I
from duo import proj, S0
from scipy.spatial.transform import Rotation as R
from mire import arr
w = json.load(open("grand.json")); Z = I.Z
def dessine(im, noms, sortie, cad=None, ech=.25, dec=(0, 0, 0), zmin=2, rmax=1.7):
    A = Image.fromarray(arr(im)); c = np.array(w[im]); W, H = A.size; cad = cad or (0, 0, W, H); A = A.crop(cad).resize((int((cad[2] - cad[0]) * ech), int((cad[3] - cad[1]) * ech)), Image.LANCZOS); d = ImageDraw.Draw(A); M = R.from_rotvec(c[3:6]).as_matrix() @ S0
    for nom, coul in noms:
        u, S = I.bords(nom); u = u + np.array(dec); Q = (u - c[:3]) @ M.T; z = Q[:, 2]; r = np.hypot(Q[:, 0], Q[:, 1]) / np.maximum(z, 1e-6); ok = (z > zmin) & (r < rmax); p = (proj(c, u) - np.array(cad[:2])) * ech
        for a, b in S:
            if ok[a] and ok[b]: d.line((*p[a], *p[b]), fill=coul)
    A.save(sortie); print(sortie, A.size)
if __name__ == "__main__":
    vit = sorted({k.split("|")[0] for k in Z.files if k.startswith("VITRE")}); print(vit); print(sorted({k.split("|")[0] for k in Z.files if k.startswith("CABINE")}))
    L = [(v, "red") for v in vit]
    dessine("F", L + [("CABINE_PLANCHER", "cyan"), ("CABINE_COFFRET_PLAFOND", "lime"), ("CABINE_CADRES_ECRANS", "yellow")], "z/inc2_F.png", ech=.22)
    dessine("D", L + [("CABINE_COFFRET_PLAFOND", "lime"), ("CABINE_CADRES_ECRANS", "yellow")], "z/inc2_D.png", ech=.3)
    dessine("A", L + [("CABINE_CADRES_ECRANS", "yellow")], "z/inc2_A.png", ech=.26)
    dessine("E", L + [("CABINE_CADRES_ECRANS", "yellow"), ("PP_CADRE", "lime")], "z/inc2_E.png", ech=.23)
