# -*- coding: utf-8 -*-
"""Épreuve des étiquettes du pupitre : face sur fond noir, cadrans avec l'aiguille tracée à 0, .5 et 1, et écart du logo retracé avec la planche fournie."""
import sys, os
FD, TR = sys.argv[1:3]; sys.path.insert(0, FD); sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw
import mouv_gb23_pupitre as K, dessins_gb23_pupitre as D
I = lambda n: Image.open(FD + "/decors/%s.png" % n)
def sur(n, c): i = I(n); f = Image.new("RGBA", i.size, c + (255,)); f.alpha_composite(i); return f.convert("RGB")
sur("gb23_face", (24, 26, 31)).save(TR + "/pupitre/epreuve_face.png")
L = []
for k in K.CADRANS:
    i = sur("gb23_cadran_" + k.lower(), (229, 228, 224)); d = ImageDraw.Draw(i); p = K.TAILLES["gb23_cadran_" + k.lower()][2]; c = i.width / 2; o = np.array([c + K.PIVOT[0] * p, c - K.PIVOT[1] * p])
    for t in (0, .5, 1): q = K.direction(t); d.line([tuple(o), tuple(o + 22.5 * p * np.array([q[0], -q[1]]))], fill=(200, 0, 200), width=3)
    L.append(i)
w = L[0].width; P = Image.new("RGB", (2 * w + 10, 2 * w + 10), (24, 26, 31)); [P.paste(q, ((i % 2) * (w + 10), (i // 2) * (w + 10))) for i, q in enumerate(L)]; P.save(TR + "/pupitre/epreuve_cadrans.png")
A = [sur("gb23_pup_bandeau", (24, 26, 31)), sur("gb23_pup_plaque", (215, 216, 218)), sur("gb23_pup_arret", (240, 190, 0)), sur("gb23_pup_fleches", (190, 30, 30)), sur("gb23_horametre", (60, 60, 60))]
P = Image.new("RGB", (1981, 448 + 620), (90, 90, 90)); P.paste(A[0], (0, 0)); P.paste(A[1], (0, 460)); P.paste(A[2], (1120, 460)); P.paste(A[3], (1725, 460)); P.paste(A[4], (1300 + 425 - 300 + 10, 460 + 520 + 5) if False else (1430, 990)); P.save(TR + "/pupitre/epreuve_petites.png")
# logo : couverture de la planche (1 pixel = 2 points du tracé) contre tracé net
ref = np.load(TR + "/pupitre/refs/logo_couverture.npy"); h, l = ref.shape
t = D.Toile(l, h, 1.0); f = lambda S: [np.asarray(p, float) / 2 for p in S]; t.forme(f(D.LOGO_G), D.BLANC); t.forme(f(D.LOGO_MOT[0]), D.BLANC, f(D.LOGO_MOT[1])); a = t.a
for nom, z in (("G", (slice(30, 395), slice(180, 690))), ("mot", (slice(460, 585), slice(15, 860)))): r, b = ref[z], a[z]; print("logo", nom, ": recouvrement %.4f, écart moyen %.4f, pixels faux de plus de .5 : %d sur %d" % (np.minimum(r, b).sum() / np.maximum(r, b).sum(), np.abs(r - b).mean(), (np.abs(r - b) > .5).sum(), (r > .5).sum()))
e = np.stack([ref, a, ref], -1)[20:600]; Image.fromarray((e * 255).astype(np.uint8)).resize((e.shape[1] * 2, e.shape[0] * 2), Image.NEAREST).save(TR + "/pupitre/epreuve_logo.png")
