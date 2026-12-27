import sys, json, numpy as np
from PIL import Image, ImageDraw
import incruste as I
from duo import proj, S0
from repere import h2p
from scipy.spatial.transform import Rotation as R
from mire import arr
w = json.load(open("grand.json")); Z = I.Z
def dessine(im, noms, sortie, t, cad=None, ech=.25, zmin=2, rmax=1.7, cam=None):
    A = Image.fromarray(arr(im)); c = np.array(w[im] if cam is None else cam); W, H = A.size; cad = cad or (0, 0, W, H); A = A.crop(cad).resize((int((cad[2] - cad[0]) * ech), int((cad[3] - cad[1]) * ech)), Image.LANCZOS); d = ImageDraw.Draw(A); M = R.from_rotvec(c[3:6]).as_matrix() @ S0
    for nom, coul in noms:
        u, S = I.bords(nom); u = h2p(t, u); Q = (u - c[:3]) @ M.T; z = Q[:, 2]; r = np.hypot(Q[:, 0], Q[:, 1]) / np.maximum(z, 1e-6); ok = (z > zmin) & (r < rmax); p = (proj(c, u) - np.array(cad[:2])) * ech
        for a, b in S:
            if ok[a] and ok[b]: d.line((*p[a], *p[b]), fill=coul)
    A.save(sortie); print(sortie, A.size)
if __name__ == "__main__":
    v = np.load("repere_F.npy"); t = v[11:]
    if len(sys.argv) > 1: t = np.array([float(x) for x in sys.argv[1].split(",")]); t[:3] = np.radians(t[:3])
    print(np.degrees(t[:3]), t[3:])
    vit = [x for x in ("VITRE_DROITE", "VITRE_PB_D", "VITRE_PB_G", "VITRE_PILOTE", "VITRE_DROITE_CADRE_INT", "VITRE_PILOTE_CADRE_INT", "VITRE_PB_CADRE_INT")]
    L = [(v, "red" if "CADRE" not in v else "orange") for v in vit]
    dessine("F", [("VITRE_HUBLOT_CADRE_FUS", "red"), ("VITRE_HUBLOT_CADRE_R2", "red"), ("CABINE_PLANCHER", "cyan"), ("CABINE_PLAFOND", "lime")] + L, "z/inc3_F.png", t, ech=.2, cam=v[:11])
    dessine("D", L + [("CABINE_COFFRET_PLAFOND", "lime"), ("CABINE_PLANCHER", "cyan")], "z/inc3_D.png", t, ech=.3)
    dessine("A", L, "z/inc3_A.png", t, ech=.26)
    dessine("E", L + [("PP_CADRE", "lime"), ("CABINE_PLANCHER", "cyan")], "z/inc3_E.png", t, ech=.23)
