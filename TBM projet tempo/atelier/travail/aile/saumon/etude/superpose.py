# aretes du module projetees sur une photo : superpose.py etude camera.json photo sortie x0 y0 w h echelle objets(,) [couleur]
import sys, json, math, numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as Ro
e, cam, photo, sortie = sys.argv[1:5]; x0, y0, w, h, k = [float(x) for x in sys.argv[5:10]]; objs = sys.argv[10].split(",")
J = json.load(open(e + "/" + cam)); c = np.array(J["c"]); W = J["W"]; R = Ro.from_rotvec(c[:3]).as_matrix(); C = c[3:6]; f = math.exp(c[6])
def proj(X): Y = (np.asarray(X, float).reshape(-1, 3) - C) @ R.T; return np.stack([f * Y[:, 0] / Y[:, 2] + W[0] / 2, f * Y[:, 1] / Y[:, 2] + W[1] / 2], 1)
im = Image.open(photo).convert("RGB"); kx = im.width / W[0]; a = im.crop(tuple(int(round(v * kx)) for v in (x0, y0, x0 + w, y0 + h))).resize((int(w * k), int(h * k)), Image.LANCZOS); b = a.copy(); d = ImageDraw.Draw(b); D = np.load(e + "/aretes.npz"); COL = [(255, 40, 40), (40, 255, 80), (60, 170, 255), (255, 220, 0), (255, 80, 255), (0, 255, 255)]
for i, n in enumerate(objs):
    if n not in D: print("absent", n); continue
    L = D[n]; P = (proj(L).reshape(-1, 2, 2) - [x0, y0]) * k
    for p, q in P: d.line([tuple(p), tuple(q)], fill=COL[i % 6], width=1)
S = Image.new("RGB", (a.width, a.height * 2 + 10)); S.paste(a, (0, 0)); S.paste(b, (0, a.height + 10)); S.save(sortie, quality=92); print(S.size)
