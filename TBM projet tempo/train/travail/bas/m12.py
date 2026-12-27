import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
from PIL import Image, ImageDraw, ImageOps
D = T.B + "vues/"; V = T.Vue("6prd11_f"); g = "COMPAS_HAUT"; L = T.LOC[g]; LH = float(np.linalg.norm(np.array(T.K.COMPAS_GENOU_T) - np.array(T.K.COMPAS_HAUT_T)))
u0, v0, u1, v1 = 640, 430, 860, 600; E = 8
import glob; print([f for f in glob.glob(D + "*6prd11_f*")])
F = [Image.open(T.B + T.VU["6prd11_f"]["fichier"]).convert("RGB") if False else None, None]
import os
ph = T.VU["6prd11_f"]["fichier"]; ph = ph if os.path.exists(ph) else (T.B + ph if os.path.exists(T.B + ph) else T.B + "../../" + ph); print(ph)
P = []
for f in (ph, D + "r_6prd11_f.png"):
    im = Image.open(f).convert("RGB"); k = im.width / 1172; c = im.crop((int(u0 * k), int(v0 * k), int(u1 * k), int(v1 * k))).resize(((u1 - u0) * E // 2, (v1 - v0) * E // 2), Image.LANCZOS); c = ImageOps.autocontrast(c, cutoff=(20, 2)); P.append(c)
d = ImageDraw.Draw(P[0]); d2 = ImageDraw.Draw(P[1]); q = lambda p: ((p[0] - u0) * E / 2, (p[1] - v0) * E / 2)
for s, col in ((LH - .71, (255, 0, 0)), (LH - .49, (0, 90, 255))):
    C = [(.62, s, -.29), (.88, s, -.29), (.88, s, .43), (.62, s, .43)]; p = [q(a) for a in V.proj(g, C, L)]
    for dd in (d, d2): dd.line(p + p[:1], fill=col, width=1)
W = Image.new("RGB", (P[0].width * 2 + 8, P[0].height), "white"); W.paste(P[0], (0, 0)); W.paste(P[1], (P[0].width + 8, 0)); W.save(D + "n6.jpg", quality=93); print(W.size)
