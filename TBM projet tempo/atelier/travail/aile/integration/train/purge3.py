import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile", W + "travail/aile/puits/ref"]
import cotes_aile as G, cams
from PIL import Image, ImageDraw
ph = Image.open(r"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg").convert("RGB")
def cercle_(x, a, r, cote):
    P = [(x + r * np.cos(t), a + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)]; return cams.proj("dt2", [[p[0], G.y_bas(*p), p[1]] for p in P], cote)
J_ = G.de_ferme("porte_jambe"); C = np.array(G.PORTE_JAMBE, float); C = np.concatenate([np.linspace(C[i], C[(i + 1) % len(C)], 12, endpoint=False) for i in range(len(C))]); porte = cams.proj("dt2", G.applique(J_, G.peau(C[:, 0], C[:, 1], "b", 0)), -1); trou = cams.proj("dt2", G.peau(*np.array(G.OUVERTURE_TRAIN, float).T, "b", 0), -1)
vig = []
for (x0, y0, x1, y1), i in (((2100, 1330, 2220, 1440), 0), ((2327, 1520, 2447, 1630), 1)):
    k = 8; im = ph.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.BICUBIC); im2 = im.copy(); d = ImageDraw.Draw(im2); f = lambda P: [tuple((np.array(p) - (x0, y0)) * k) for p in P]
    d.line(f(cercle_(*G.PURGES[i], 1.16, -1)), fill=(255, 0, 0), width=2)
    if i == 0: d.line(f(cercle_(83.1, -164.0, 1.16, -1)), fill=(0, 255, 0), width=2); d.line(f(porte), fill=(0, 200, 255), width=2); d.line(f(trou), fill=(255, 0, 255), width=2)
    else: d.line(f(cercle_(30.5, -140.5, 1.16, -1)), fill=(0, 255, 0), width=2)
    vig += [im, im2]
w, h = vig[0].size; T = Image.new("RGB", (2 * w, 2 * h)); [T.paste(v, ((i % 2) * w, (i // 2) * h)) for i, v in enumerate(vig)]; T.save(sys.argv[1])
