# -*- coding: utf-8 -*-
"""Redresse une image de video par homographie, d'apres des points deja mesures dans les photos calees (repere u, v de la tole, en mm)."""
import sys; sys.argv = ["x"]
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail")
import numpy as np, ortho as O
from PIL import Image
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/"
def ap(h, X): X = np.atleast_2d(np.asarray(X, float)); M = np.r_[h, 1].reshape(3, 3); q = np.c_[X, np.ones(len(X))] @ M.T; return q[:, :2] / q[:, 2:]
def homographie(uv, px):
    uv, px = np.array(uv, float), np.array(px, float); c, s = uv.mean(0), uv.std(); m = (uv - c) / s; A = []
    for (u, v), (x, y) in zip(m, px): A += [[u, v, 1, 0, 0, 0, -x * u, -x * v, -x], [0, 0, 0, u, v, 1, -y * u, -y * v, -y]]
    h = np.linalg.svd(np.array(A))[2][-1]; h = h[:8] / h[8]; r = least_squares(lambda h: (np.arctan((ap(h, m) - px) / 3) * 3).ravel(), h, x_scale=np.abs(h) + 1e-3); e = np.linalg.norm(ap(r.x, m) - px, axis=1); print("ecarts px", e.round(1)); return lambda X: ap(r.x, (np.atleast_2d(X) - c) / s)
def redresse(src, H, u0, u1, v0, v1, e, s, pas=10, g=1.):
    A = np.asarray(Image.open(src).convert("RGB")).astype(np.float32); W, Hh = int((u1 - u0) * e), int((v1 - v0) * e); uu, vv = np.meshgrid(u0 + (np.arange(W) + .5) / e, v1 - (np.arange(Hh) + .5) / e); q = H(np.c_[uu.ravel(), vv.ravel()])
    o = np.stack([map_coordinates(A[..., i], [q[:, 1] - .5, q[:, 0] - .5], order=3, mode="constant") for i in range(3)], 1).reshape(Hh, W, 3); o = np.clip(o, 0, 255); o = 255 * (o / 255) ** (1 / g); im = Image.fromarray(o.astype(np.uint8)); im = O.grille(im, u0, v1, e, pas) if pas else im; im.save(O.ICI + s); print(s, im.size)
if __name__ == "__main__":
    uv = [(-547.1, 8.6), (-547.6, -58.25), (-547, 54.1), (-547.1, 27), (-538.5, -26.4), (-472.9, -26.5), (-450.9, -26.5), (-428.9, -26.5), (-517.25, 1.6), (-416.25, 1.6), (-416.25, -50.25), (-517.25, -50.25), (-553.25, 14.75), (-553.25, -63.25)]
    X = [(112, 509), (88, 1087), (119, 109), (116, 350), (177, 819), (742, 842), (933, 850), (1126, 857), (370, 585), (1250, 617), (1227, 1068), (353, 1030), (60, 457), (38, 1132)]
    H = homographie(uv, [(430 + x / 3, 60 + y / 3) for x, y in X]); redresse(P + "images/03b_degivrage_horametre.png", H, -560, -372, -72, 70, 8, "N_degivrage.png", 10, 1.1)
    uv = [(-263.4, 45), (-194.4, 45), (-194.4, -45.8), (-258.3, 40.3), (-199.4, 39.8), (-188.7, 6.2), (-188.7, -63.3), (-188.7, 11.7), (-169.7, -51), (-170.2, -17.4), (-183.1, -56.9)]
    X = [(75, 100), (872, 125), (862, 1175), (135, 148), (815, 184), (930, 570), (912, 1390), (935, 515), (1145, 1258), (1152, 866), (985, 1315)]
    H = homographie(uv, [(670 + x / 5, 320 + y / 5) for x, y in X]); redresse(P + "images/08b_volant_gauche_de_face.png", H, -268, -150, -70, 65, 10, "N_train.png", 10, 1.1)
