import sys, os
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import composantes as K
T = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/texture/"
for f in ("TBM960_CABINE_ALBD.png", "TBM960_CABINE_COMP.png", "TBM960_CABINE_NORM.png", "TBM960_ETIQUETTES_ALBD.png"):
    im = Image.open(T + f); print(f, im.size, im.mode)
m, cle, X, I, k = K.charge(0); i, pr = cle; p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][pr]; UV = m.lit(p["attributes"]["TEXCOORD_0"]).astype(float); N = m.lit(p["attributes"]["NORMAL"]).astype(float)
print("UV", UV.min(0), UV.max(0))
A = np.asarray(Image.open(T + "TBM960_CABINE_ALBD.png").convert("RGB")); C = np.asarray(Image.open(T + "TBM960_CABINE_COMP.png").convert("RGB"))
def infos(c):
    J = I[k == c]; u = UV[J]; x = X[J]; au = .5 * np.abs(np.cross(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0])); ax = .5 * np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1); g = u.mean(1); h, w = A.shape[:2]; q = (g % 1 * [w, h]).astype(int); al = A[q[:, 1], q[:, 0]]; co = C[(g[:, 1] % 1 * C.shape[0]).astype(int), (g[:, 0] % 1 * C.shape[1]).astype(int)]
    print("comp", c, "tri", len(J), "aire pouces2 %.2f" % ax.sum(), "texels/pouce %.0f" % (np.sqrt(au.sum() / ax.sum()) * w), "uv", u.reshape(-1, 2).min(0).round(4), u.reshape(-1, 2).max(0).round(4), "albedo moyen", al.mean(0).round(0), "min", al.min(0), "max", al.max(0), "comp moyen", co.mean(0).round(0))
for c in [int(v) for v in sys.argv[1:]]: infos(c)
