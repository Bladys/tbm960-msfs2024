# -*- coding: utf-8 -*-
"""Pose d'une image de video (focale, rotation, place) d'apres des points de la tole 'bas' (n = 0), puis redressement a une hauteur n quelconque : donne les saillies."""
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import map_coordinates
from loupe import bord
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/"; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/ortho/"
class Vue:
    def __init__(s, fic, pts, f0=1100, libre=None):
        s.im = np.asarray(Image.open(P + fic).convert("RGB")).astype(np.float32); h, w = s.im.shape[:2]; s.c = np.array([w / 2, h / 2]); X = np.array([(*q[:2], q[4] if len(q) > 4 else 0.) for q in pts], float); x = np.array([q[2:4] for q in pts], float); m = X.mean(0); best = None
        for yaw in (-40, 0, 40):
            for pit in (-30, 0, 30):
                R0 = Ro.from_euler("xyz", [180 + pit, yaw, 0], degrees=True); z = 700.; t0 = np.array([0, 0, z]) - R0.apply(m); p0 = np.r_[np.log(f0), R0.as_rotvec(), t0]
                r = least_squares(lambda p: (np.arctan((s.pr(p, X) - x) / 4) * 4).ravel(), p0, x_scale=np.r_[.2, .3, .3, .3, 200, 200, 200], max_nfev=400)
                if best is None or r.cost < best.cost: best = r
        s.p = best.x; e = np.linalg.norm(s.pr(s.p, X) - x, axis=1); R = Ro.from_rotvec(s.p[1:4]); s.cam = -R.inv().apply(s.p[4:]); print(fic, "focale %.0f px, camera u %.0f v %.0f n %.0f, ecarts px" % (np.exp(s.p[0]), *s.cam), e.round(1))
    def pr(s, p, X): q = Ro.from_rotvec(p[1:4]).apply(X) + p[4:]; return np.c_[np.exp(p[0]) * q[:, 0] / q[:, 2] + s.c[0], np.exp(p[0]) * q[:, 1] / q[:, 2] + s.c[1]]
    def ortho(s, u0, u1, v0, v1, e, h=0., g=1.):
        W, H = int((u1 - u0) * e), int((v1 - v0) * e); uu, vv = np.meshgrid(u0 + (np.arange(W) + .5) / e, v1 - (np.arange(H) + .5) / e); q = s.pr(s.p, np.c_[uu.ravel(), vv.ravel(), np.full(uu.size, h)]); o = np.stack([map_coordinates(s.im[..., i], [q[:, 1] - .5, q[:, 0] - .5], order=3, mode="constant") for i in range(3)], 1).reshape(H, W, 3); return bord(Image.fromarray((255 * (np.clip(o, 0, 255) / 255) ** (1 / g)).astype(np.uint8)), u0, v1, e, 5)
    def rayon(s, x, y):
        """demi-droite de vue du pixel (x, y) : place de la camera et direction, repere (u, v, n)"""
        d = np.array([(x - s.c[0]) / np.exp(s.p[0]), (y - s.c[1]) / np.exp(s.p[0]), 1.]); return s.cam, Ro.from_rotvec(s.p[1:4]).inv().apply(d)
    def a_n(s, x, y, n): c, d = s.rayon(x, y); t = (n - c[2]) / d[2]; return c + d * t
E3 = [(-258.3, 40.3, 658, 131), (-199.3, 40.0, 806, 136), (-198.8, -39.4, 762, 420), (-182.7, 52.6, 859, 93), (-123.7, 52.6, 1029, 97), (-182.8, -57.1, 797, 490), (-123.2, -57.1, 965, 516), (-362.1, 52.6, 447, 92), (-276.4, 52.3, 626, 92), (-362.9, -56.75, 393, 427), (-276.1, -56.75, 568.5, 454), (-319.3, -21, 493.3, 324)]
B3 = [(u, v, 430 + x / 3, 60 + y / 3) for (u, v), (x, y) in zip([(-547.1, 8.6), (-547.6, -58.25), (-547, 54.1), (-547.1, 27), (-538.5, -26.4), (-472.9, -26.5), (-450.9, -26.5), (-428.9, -26.5), (-517.25, 1.6), (-416.25, 1.6), (-416.25, -50.25), (-517.25, -50.25), (-553.25, 14.75), (-553.25, -63.25)], [(112, 509), (88, 1087), (119, 109), (116, 350), (177, 819), (742, 842), (933, 850), (1126, 857), (370, 585), (1250, 617), (1227, 1068), (353, 1030), (60, 457), (38, 1132)])]
B8 = [(u, v, 670 + x / 5, 320 + y / 5) for (u, v), (x, y) in zip([(-263.4, 45), (-194.4, 45), (-194.4, -45.8), (-258.3, 40.3), (-199.4, 39.8), (-188.7, 6.2), (-188.7, -63.3), (-188.7, 11.7), (-169.7, -51), (-170.2, -17.4), (-183.1, -56.9)], [(75, 100), (872, 125), (862, 1175), (135, 148), (815, 184), (930, 570), (912, 1390), (935, 515), (1145, 1258), (1152, 866), (985, 1315)])]
if __name__ == "__main__":
    e = Vue("03e_train_frein_pressurisation.png", E3); b = Vue("03b_degivrage_horametre.png", B3); t = Vue("08b_volant_gauche_de_face.png", B8)
    e.ortho(-345, -262, -70, -5, 9, 0, 1.3).save(S + "V3e_frein.png"); e.ortho(-192, -114, -68, 63, 9, 0, 1.2).save(S + "V3e_press.png"); e.ortho(-268, -190, -52, 50, 9, 0, 1.2).save(S + "V3e_train.png")
