import sys, json, numpy as np
from PIL import Image, ImageDraw
import incruste as I
from duo import proj, S0
from repere import h2p
from scipy.spatial.transform import Rotation as R
from mire import arr
w = json.load(open("grand2.json")); Z = I.Z; t = np.array(w["t"])
def dessine(im, noms, sortie, cad=None, ech=.25, zmin=2, rmax=1.7, seuil=30):
    A = Image.fromarray(arr(im)); c = np.array(w[im]); W, H = A.size; cad = cad or (0, 0, W, H); A = A.crop(cad).resize((int((cad[2] - cad[0]) * ech), int((cad[3] - cad[1]) * ech)), Image.LANCZOS); d = ImageDraw.Draw(A); M = R.from_rotvec(c[3:6]).as_matrix() @ S0
    for nom, coul in noms:
        try: u, S = I.bords(nom, seuil)
        except KeyError: print("absent", nom); continue
        u = h2p(t, u); Q = (u - c[:3]) @ M.T; z = Q[:, 2]; r = np.hypot(Q[:, 0], Q[:, 1]) / np.maximum(z, 1e-6); ok = (z > zmin) & (r < rmax); p = (proj(c, u) - np.array(cad[:2])) * ech
        for a, b in S:
            if ok[a] and ok[b]: d.line((*p[a], *p[b]), fill=coul)
    A.save(sortie); print(sortie, A.size)
if __name__ == "__main__":
    dessine("D", [("VITRE_DROITE", "red"), ("VITRE_PILOTE", "red"), ("CABINE_COFFRET_PLAFOND", "lime"), ("CABINE_PYLONE", "cyan"), ("CABINE_DISJONCTEURS", "orange"), ("CABINE_EXTINCTEUR", "magenta"), ("PP_CADRE", "yellow"), ("PP_ACCOUDOIR", "yellow"), ("CABINE_ACCOUDOIR_DROIT", "yellow")], "z/inc4_D.png", ech=.3)
    dessine("E", [("VITRE_DROITE", "red"), ("CABINE_PYLONE", "cyan"), ("CABINE_DISJONCTEURS", "orange"), ("CABINE_EXTINCTEUR", "magenta"), ("PP_CADRE", "yellow"), ("CABINE_ACCOUDOIR_DROIT", "yellow"), ("CABINE_ECRANS", "lime")], "z/inc4_E.png", ech=.23)
    for n in ("CABINE_ECRANS", "CABINE_CADRES_ECRANS", "CABINE_PLANCHE", "CABINE_COMMANDES"):
        u = Z[n + "|v"]; print(n, u.min(0).round(2), u.max(0).round(2))
    u = Z["CABINE_CADRES_ECRANS|v"]; m = u[:, 1] > 9.3
    A = np.c_[u[m][:, 1], np.ones(m.sum())]; print("pente du plan des cadres (da/dy) :", np.linalg.lstsq(A, u[m][:, 2], rcond=None)[0])
