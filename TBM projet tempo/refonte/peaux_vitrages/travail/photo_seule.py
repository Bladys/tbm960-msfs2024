"""planche de photos seules, aux cadres d'un fichier de vues. python photo_seule.py <vues.json> <sortie.jpg> <noms> [col=2] [px=900]"""
import sys, json, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); V = json.load(open(sys.argv[1])); sortie = sys.argv[2]; noms = sys.argv[3].split(","); O = dict(a.split("=") for a in sys.argv[4:]); px = int(O.get("px", 900)); col = int(O.get("col", 2))
src = open(ICI + "/cote_photo.py", encoding="utf-8").read().split("try: fo =")[0].replace("D, pre, sortie, noms = sys.argv[1:5]", "D, pre = '', ''").replace('json.load(open(os.path.join(D, pre + "cadres.json")))', "{}").replace("for a in sys.argv[5:]", "for a in []"); exec(src)
from PIL import Image, ImageDraw
L = []
for n in noms:
    c = V[n]["cam"]; q = C[c["photo"]]; R3 = np.array(q["R"]); e = R3 @ (np.array(c["centre"], float) - q["pos"]); z = abs(e[2]); w = c["large"] * q["f"] / z; W, H = c.get("px", [1200, 900]); H = int(px * H / W); W = px; k = w / W; im = redresse(dict(photo=c["photo"], x0=q["w"] / 2 + q["f"] * e[0] / z - w / 2, y0=q["h"] / 2 + q["f"] * e[1] / z - H * k / 2, k=k, W=W, H=H)); ImageDraw.Draw(im).text((8, 6), "%s  %.2f px photo/px" % (n, k), fill=(255, 0, 0)); L.append(im)
h = L[0].height; S = Image.new("RGB", (col * (px + 6), -(-len(L) // col) * (h + 6)), (255, 255, 255)); [S.paste(v, ((i % col) * (px + 6), (i // col) * (h + 6))) for i, v in enumerate(L)]; S.save(sortie, quality=90); print(S.size)
