"""compare.py nom x0 y0 x1 y1 rendu sortie [mode] : photo recadree a gauche, rendu a droite (mode cote), ou melange 50/50 plus contours du rendu en rouge (mode mix)"""
import sys, numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw
Image.MAX_IMAGE_PIXELS = None
R = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
PH = dict(b2=R + "train_jambe/photos/daher_trappe_basse_b.jpg", bn=R + "ailerons/TBM850_N850BN_2014_dessous_original_3764.jpg", cad=R + "train_puits/images/verin_pdf_p1_0.jpeg", b=R + "train_jambe/photos/daher_trappe_basse_b.jpg", sir2=R + "train_puits/images/officiel_TBM960_Sirocco_dessous_avant_1920.jpg")
n, x0, y0, x1, y1, rd, so = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6], sys.argv[7]; mode = sys.argv[8] if len(sys.argv) > 8 else "cote"
a = Image.open(PH[n]).convert("RGB"); r = Image.open(rd).convert("RGB"); W, H = r.size; a = a.crop((int(x0), int(y0), int(x1), int(y1))).resize((W, H), Image.LANCZOS)
if len(sys.argv) > 9: g = float(sys.argv[9]); a = Image.fromarray((255 * (np.asarray(a) / 255.0) ** g).clip(0, 255).astype("uint8"))
if mode == "cote": o = Image.new("RGB", (2 * W + 8, H), "white"); o.paste(a, (0, 0)); o.paste(r, (W + 8, 0))
else:
    e = np.asarray(ImageOps.grayscale(r).filter(ImageFilter.GaussianBlur(1.2)), float); gx = np.abs(np.gradient(e, axis=1)) + np.abs(np.gradient(e, axis=0)); m = gx > float(sys.argv[10]) if len(sys.argv) > 10 else gx > 9; q = np.asarray(a, float).copy(); q[m] = (255, 30, 30); o = Image.fromarray(q.astype("uint8"))
o.save(so); print(o.size)
