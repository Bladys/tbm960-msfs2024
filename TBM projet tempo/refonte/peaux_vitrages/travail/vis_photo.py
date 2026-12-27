import sys, os, json, numpy as np
from unittest.mock import MagicMock
SF, ph, sortie, x0, y0, x1, y1, z = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:9]); sys.path[:0] = [SF, os.path.dirname(SF)]
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
import pieces_fus_vitrage as V, tolerie as T, cotes_fuselage as F
K0 = V.K0; CC, LL = V.couture(); s = np.array(V.VIS_COUTURE); s = np.r_[-s[::-1], s]; R1 = T.decale(CC, 1.0, False); e = .5 if (R1[len(R1) // 2] - CC[len(CC) // 2])[1] < 0 else -.5; l = V.pouces(K0, CC); A = K0.point(V.sur(T.decale(CC, e, False), l - l[-1] / 2, s)); B = np.array(V.VIS_COIN); C = np.array(V.VIS_PORTE)
c = json.load(open(SF + "/photos_fus.json", encoding="utf-8"))["cameras"][ph]; R = np.array(c["R"], float); print(R)
def proj(P):
    q = (np.asarray(P, float) - c["pos"]) @ R.T; w = q[:, 2:3]; w = np.where(np.abs(w) < 1e-9, 1e-9, w); u = q[:, :2] / np.abs(w); r2 = (u ** 2).sum(1, keepdims=True); u = u * (1 + c["k1"] * r2); return q, np.c_[c["w"] / 2 + c["f"] * u[:, 0], c["h"] / 2 + c["f"] * u[:, 1]]
q, p = proj(A); print(q[:3], p[:3], p[-3:])
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None; im = Image.open({"n330kt": "ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg", "n961pg": "ailes/recherche/photos_videos/" + ([f for f in os.listdir("ailes/recherche/photos_videos") if "N961PG" in f] + [""])[0]}[ph]).crop((x0, y0, x1, y1)); im = im.resize((im.width * z, im.height * z), Image.LANCZOS); d = ImageDraw.Draw(im)
for P, co in ((A, "red"), (B, "yellow"), (C, "cyan")):
    for x, y in proj(P)[1]: x, y = (x - x0) * z, (y - y0) * z; d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=co, width=2)
im.save(sortie, quality=92)
