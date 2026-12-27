# superpose le logo trace et celui de la planche du modele de la personne (essai, hors livraison)
import sys, numpy as np
from PIL import Image
A, D, S = sys.argv[1:4]
x0, y0, x1, y1 = 1116, 181, 1956, 816; k = 2
a = Image.open(A).convert("RGB").crop((x0, y0, x1, y1)); a = np.asarray(a.resize((a.width * k, a.height * k), Image.LANCZOS), np.float32)
b = Image.open(D).convert("RGBA").resize((a.shape[1], a.shape[0]), Image.LANCZOS); b = np.asarray(b, np.float32)
J, B = np.array([255, 206, 2.0]), np.array([21, 47, 100.0]); ma = np.clip(((a - J) @ (B - J)) / ((B - J) @ (B - J)), 0, 1); mb = b[..., 3] / 255
print("surface encre planche %.4f, dessin %.4f, ecart %.4f" % (ma.mean(), mb.mean(), np.abs(ma - mb).mean()))
for n, (u0, v0, u1, v1) in dict(G=(1280, 181, 1790, 545), mot=(1116, 610, 1956, 735), ligne=(1150, 772, 1920, 816)).items():
    z = (slice((v0 - y0) * k, (v1 - y0) * k), slice((u0 - x0) * k, (u1 - x0) * k)); print("  %-6s encre %.4f / %.4f ; ecart %.4f" % (n, ma[z].mean(), mb[z].mean(), np.abs(ma[z] - mb[z]).mean()))
o = np.stack([255 * (1 - ma), 255 * (1 - .5 * ma - .5 * mb), 255 * (1 - mb)], -1); Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(S)
