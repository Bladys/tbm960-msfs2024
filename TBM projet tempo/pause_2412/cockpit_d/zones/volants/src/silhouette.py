# -*- coding: utf-8 -*-
"""Ecart entre la silhouette de la forme basse et celle de la forme haute, vues de l'oeil du pilote (essai a sec, sans Blender). Sort l'ecart en mm et une image."""
import sys, pickle, numpy as np, math
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, binary_erosion
V_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; Q = pickle.load(open(V_ + "travail/sec.pkl", "rb")); OEIL = np.array([11.4, 25.2, -135.0])
def H(v, M): M = np.asarray(M, float); v = np.asarray(v, float); return v @ M[:3, :3].T + M[:3, 3]
def masque(cles, C, f, N):
    im = Image.new("L", (N, N)); D = ImageDraw.Draw(im); d = C - OEIL; dist = np.linalg.norm(d); d = d / dist; r = np.cross(d, [0, 1., 0]); r /= np.linalg.norm(r); u = np.cross(r, d)
    for k in cles:
        v, F, M = Q[k][:3]; P = H(v, M) - OEIL; z = P @ d; X = np.stack([N / 2 + f * (P @ r) / z, N / 2 - f * (P @ u) / z], 1)
        for q in (F if isinstance(F, np.ndarray) else F): D.polygon([tuple(X[i]) for i in q], fill=255)
    return np.asarray(im) > 0, dist * 25.4 / f
if __name__ == "__main__":
    s = Q["BAS", "VOL_001"][2]; R = {}
    for nom, c, cles in (("corne exterieure", (112, 60, 5), None), ("corne interieure", (-112, 60, 5), None), ("moyeu", (0, 0, 0), None)):
        C = H(np.array([c]), s)[0]; N = 1800; f = N / 2 / math.tan(math.radians(11)); g = [k for k in Q if k[1].startswith(("VOL_001", "ajout")) and "FIXE" not in k[1] and "COLONNE" not in k[1] and k[1] != "ajout" or k == ("BAS", "ajout")]
        aj = [k for k in g if k[0] == "BAS" and k[1] in ("VOL_001",)] + ([("BAS", "ajout_VOL")] if ("BAS", "ajout_VOL") in Q else []); hh = [k for k in g if k[0] == "HAUT" and any(x in k[1] for x in ("CUIR", "BAGUE", "PIL", "NEZ", "CORPS"))]
        a, e = masque(aj, C, f, N); b, e = masque(hh, C, f, N); ca, cb = a & ~binary_erosion(a), b & ~binary_erosion(b); m = np.zeros_like(a); m[20:-20, 20:-20] = True; da, db = distance_transform_edt(~ca), distance_transform_edt(~cb); x, y = db[ca & m] * e, da[cb & m] * e
        print("%s : %.3f mm par point ; bas vers haut : moyenne %.2f, 99 %% %.2f, max %.2f mm ; haut vers bas : max %.2f mm" % (nom, e, x.mean(), np.percentile(x, 99), x.max(), y.max()))
        im = np.zeros((N, N, 3), np.uint8); im[a & b] = (70, 70, 74); im[a & ~b] = (255, 90, 60); im[b & ~a] = (60, 160, 255); R[nom] = Image.fromarray(im).resize((600, 600), Image.LANCZOS)
    W = Image.new("RGB", (1800, 600)); [W.paste(i, (600 * k, 0)) for k, i in enumerate(R.values())]; W.save(V_ + "crops/silhouette.png")
