# -*- coding: utf-8 -*-
"""pose cote a cote la photo (meme rectangle) et le rendu cale : cote.py liste.json cams.json dossier_vues sortie [noms]"""
import sys, json
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
L = json.load(open(sys.argv[1], encoding="utf8")); C = json.load(open(sys.argv[2])); V, O = sys.argv[3:5]; N = sys.argv[5].split(",") if len(sys.argv) > 5 else None
C["n755"]["image"] = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/avions/N755JG_TBM900_volet_LDG.jpg"
for q in L:
    if "cam" not in q or (N and q["nom"] not in N): continue
    c = C[q["cam"]]; r = Image.open(V + "/" + q["nom"] + ".png").convert("RGB"); p = Image.open(c["image"]).convert("RGB")
    if p.size != (c["w"], c["h"]): print(q["nom"], "taille photo", p.size, "attendue", c["w"], c["h"])
    p = p.crop(tuple(int(round(v)) for v in q["rect"])).resize(r.size, Image.LANCZOS)
    if q.get("miroir"): r = r.transpose(Image.FLIP_LEFT_RIGHT)
    W, H = r.size
    if W > 1.35 * H: im = Image.new("RGB", (W, 2 * H + 8), "red"); im.paste(p, (0, 0)); im.paste(r, (0, H + 8))
    else: im = Image.new("RGB", (2 * W + 8, H), "red"); im.paste(p, (0, 0)); im.paste(r, (W + 8, 0))
    im.save(O + "/cc_" + q["nom"] + ".jpg", quality=92); print(q["nom"], im.size)
