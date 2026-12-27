# -*- coding: utf-8 -*-
"""Redresse les photos calees sur les plans des toles "bas" et "colonne" : images a plat, a l'echelle, graduees en mm (u vers la droite du pilote, v le long de la tole vers le haut).
Lit les calages de T/cockpit/recherche/cotes, n'y ecrit rien. Usage : ortho.py photo plan u0 u1 v0 v1 px_par_mm sortie [h_mm] [pas de grille]"""
import sys, os, json, io, contextlib
import numpy as np
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/"; ICI = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/ortho/"
sys.path.insert(0, R); sys.dont_write_bytecode = True
ici0 = os.getcwd(); os.chdir(R)
with contextlib.redirect_stdout(io.StringIO()):
    from plans import CAMS, Pinv
    from duo import proj
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
Image.MAX_IMAGE_PIXELS = None
C = dict(CAMS); C.update({k: np.array(v) for k, v in json.load(open("postmod_cam.json")).items()}); os.chdir(ici0)
P = "../photos/images/"
FIC = {"D": "dash.jpg", "E": "eb656.jpg", "A": "ao7.jpg", "B": "ao8.jpg", "F": "eb653.jpg", "V": P + "03a_tableau_gauche_entier.png", "Q": P + "05a_tableau_droit_en_vol.png"}
PL = {"bas": ((0, 6.83, -114.58), .4537), "colonne": ((0, 13.52, -113.12), .1078)}
def repere(pl):
    o, t = PL[pl]; c = 1 / np.hypot(1, t); s = t * c; return np.array(o, float), np.array([-1., 0, 0]), np.array([0, c, s]), np.array([0, s, -c])
def H_de(pl, u, v, n=0.): o, U, V, N = repere(pl); return o + (np.multiply.outer(np.asarray(u, float), U) + np.multiply.outer(np.asarray(v, float), V) + np.multiply.outer(np.asarray(n, float) * np.ones_like(np.asarray(u, float)), N)) / 25.4
_im = {}
def photo(k):
    if k not in _im: _im[k] = np.asarray(Image.open(os.path.join(R, FIC[k])).convert("RGB")).astype(np.float32)
    return _im[k]
def ortho(k, pl, u0, u1, v0, v1, e, h=0., gamma=1.):
    W, H_ = int((u1 - u0) * e), int((v1 - v0) * e); uu, vv = np.meshgrid(u0 + (np.arange(W) + .5) / e, v1 - (np.arange(H_) + .5) / e); X = H_de(pl, uu.ravel(), vv.ravel(), h); q = proj(C[k], Pinv(X)); A = photo(k)
    out = np.stack([map_coordinates(A[..., i], [q[:, 1] - .5, q[:, 0] - .5], order=1, mode="constant") for i in range(3)], 1).reshape(H_, W, 3)
    if gamma != 1: out = 255 * (out / 255) ** (1 / gamma)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
def grille(im, u0, v1, e, pas=10):
    im = im.copy(); d = ImageDraw.Draw(im); W, H_ = im.size
    for u in np.arange(np.ceil(u0 / pas) * pas, u0 + W / e, pas): x = (u - u0) * e; d.line([(x, 0), (x, H_)], fill=(255, 255, 0) if round(u) % 50 == 0 else (110, 150, 60)); d.text((x + 2, 1), "%g" % u, font=F, fill=(255, 255, 0))
    for v in np.arange(np.ceil((v1 - H_ / e) / pas) * pas, v1, pas): y = (v1 - v) * e; d.line([(0, y), (W, y)], fill=(255, 255, 0) if round(v) % 50 == 0 else (110, 150, 60)); d.text((2, y + 1), "%g" % v, font=F, fill=(0, 255, 255))
    return im
if __name__ == "__main__":
    k, pl = sys.argv[1:3]; u0, u1, v0, v1, e = map(float, sys.argv[3:8]); s = sys.argv[8]; h = float(sys.argv[9]) if len(sys.argv) > 9 else 0.; pas = float(sys.argv[10]) if len(sys.argv) > 10 else 10; g = float(sys.argv[11]) if len(sys.argv) > 11 else 1.
    im = ortho(k, pl, u0, u1, v0, v1, e, h, g); im = grille(im, u0, v1, e, pas) if pas > 0 else im; im.save(ICI + s); print(s, im.size)
