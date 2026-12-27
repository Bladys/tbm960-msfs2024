# Contours des hublots teintes (bleu) sur les photos de F-HAHF : masque de couleur, composantes, enveloppe convexe.
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
Image.MAX_IMAGE_PIXELS = None
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/brouillon/img/commons/"
OUT = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/travail/"
res = {}
for nom in ("EB237652", "EB237653", "EB237654"):
    im = Image.open(SRC + nom + ".jpg").convert("RGB"); W, H = im.size
    k = 4; s = im.resize((W // k, H // k), Image.BOX); A = np.asarray(s).astype(float); r, g, b = A[..., 0], A[..., 1], A[..., 2]
    m = (b > 90) & (b - r > 60) & (b - g > 30)
    m = nd.binary_opening(m, iterations=2); m = nd.binary_closing(m, iterations=4)
    lab, n = nd.label(m); T = nd.sum(m, lab, range(1, n + 1)); d = ImageDraw.Draw(s)
    L = []
    for i in np.argsort(-T)[:9]:
        if T[i] < 1500: continue
        yy, xx = np.nonzero(lab == i + 1); P = np.stack([xx, yy], 1); h = P[ConvexHull(P).vertices]
        aire = 0.5 * abs(np.dot(h[:, 0], np.roll(h[:, 1], 1)) - np.dot(h[:, 1], np.roll(h[:, 0], 1)))
        L.append(dict(px=int(T[i]), rempli=round(float(T[i] / aire), 3), boite=[int(xx.min() * k), int(yy.min() * k), int(xx.max() * k), int(yy.max() * k)], hull=(h * k + k / 2).tolist()))
        d.line([tuple(q) for q in h] + [tuple(h[0])], fill=(255, 255, 0), width=2); d.text(tuple(h.mean(0)), str(len(L) - 1), fill=(255, 0, 0))
        print(nom, len(L) - 1, L[-1]["px"], L[-1]["rempli"], L[-1]["boite"])
    res[nom] = L; s.thumbnail((1100, 1100)); s.save(OUT + "bleu_" + nom + ".jpg", quality=85)
json.dump(res, open(OUT + "bleu.json", "w"))
