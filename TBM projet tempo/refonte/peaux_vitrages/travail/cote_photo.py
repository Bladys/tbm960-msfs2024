# -*- coding: utf-8 -*-
"""Met cote a cote la photo du vrai avion (en grand, redressee de la deformation de l'objectif) et notre rendu de la meme camera.
python cote_photo.py <dossier> <prefixe> <sortie.jpg> <nom,nom,...> [haut=700]        lit <prefixe>cadres.json ecrit par vues_pv.py ; une ligne par vue : photo, rendu"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
D, pre, sortie, noms = sys.argv[1:5]; O = dict(a.split("=") for a in sys.argv[5:]); haut = int(O.get("haut", 700))
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; PV = T + "ailes/recherche/photos_videos/"
F = dict(n330kt="TBM960_N330KT_2024-04-09_6000.jpg", n961pg="TBM960_N961PG_2024-04-13_avant_droite_6000.jpg", fhahf554="TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg", fhahf651="TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg", n960dh="TBM960_N960DH_2023-07-29_3840.jpg")
C = json.load(open(T + "refonte/avion/src/fuselage/photos_fus.json", encoding="utf-8"))["cameras"]; Q = json.load(open(os.path.join(D, pre + "cadres.json"))); IM = {}; L = []


def redresse(q):
    c = C[q["photo"]]; W, H = q["W"], q["H"]; ss = 2 if q["k"] > 1.2 else 1; yy, xx = np.mgrid[0:H * ss, 0:W * ss]; X = q["x0"] + (xx + .5) / ss * q["k"]; Y = q["y0"] + (yy + .5) / ss * q["k"]; u, v = (X - c["w"] / 2) / c["f"], (Y - c["h"] / 2) / c["f"]; g = 1 + c["k1"] * (u * u + v * v); x, y = c["w"] / 2 + c["f"] * u * g, c["h"] / 2 + c["f"] * v * g
    if q["photo"] not in IM: IM[q["photo"]] = Image.open(PV + F[q["photo"]]).convert("RGB")
    im = IM[q["photo"]]; e = im.width / c["w"]; x, y = x * e - .5, y * e - .5; bx = (max(0, int(x.min()) - 2), max(0, int(y.min()) - 2), min(im.width, int(x.max()) + 4), min(im.height, int(y.max()) + 4)); a = np.asarray(im.crop(bx), np.float32); x, y = np.clip(x - bx[0], 0, a.shape[1] - 1.001), np.clip(y - bx[1], 0, a.shape[0] - 1.001); i, j = y.astype(int), x.astype(int); fi, fj = (y - i)[..., None], (x - j)[..., None]
    o = (a[i, j] * (1 - fi) + a[i + 1, j] * fi) * (1 - fj) + (a[i, j + 1] * (1 - fi) + a[i + 1, j + 1] * fi) * fj; o = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); return o.resize((W, H), Image.BOX) if ss > 1 else o


try: fo = ImageFont.truetype("arial.ttf", 20)
except Exception: fo = None
for n in noms.split(","):
    q = Q[n]; a = redresse(q); b = Image.open(os.path.join(D, pre + n + ".png")).convert("RGB"); s = haut / a.height; t = (int(a.width * s), haut); a, b = a.resize(t, Image.LANCZOS), b.resize(t, Image.LANCZOS); o = Image.new("RGB", (2 * t[0] + 6, haut), (255, 255, 255)); o.paste(a, (0, 0)); o.paste(b, (t[0] + 6, 0)); d = ImageDraw.Draw(o); d.text((8, 6), "%s  photo %s" % (n, q["photo"]), fill=(255, 220, 0), font=fo); d.text((t[0] + 14, 6), "notre 960", fill=(255, 220, 0), font=fo); L.append(o); print(n, "%.2f px de photo par px d'image" % q["k"])
S = Image.new("RGB", (max(o.width for o in L), sum(o.height + 6 for o in L)), (255, 255, 255)); y = 0
for o in L: S.paste(o, (0, y)); y += o.height + 6
S.save(sortie, quality=90); print(sortie, S.size)
