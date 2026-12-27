# zoomg.py sortie.jpg vue:x0,y0,x1,y1 (repere 1172 x 938) pas : photo a gauche, rendu a droite, quadrilles et cotes en pixels du cadre
import sys, json, numpy as np
from PIL import Image, ImageDraw
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; B = T + "travail/bas/"; V = json.load(open(B + "vues_bas.json"))
v, c = sys.argv[2].split(":"); c = [float(x) for x in c.split(",")]; pas = float(sys.argv[3]); im = Image.open(T + V[v]["fichier"]).convert("RGB"); e = im.width / 1172; D = []
r = Image.open(B + "vues/r_%s.png" % v).convert("RGB")
for z, k in ((im, e), (r, r.width / 1172)):
    a = z.crop([int(q * k) for q in c]); s = 1000 / (c[2] - c[0]); a = a.resize((1000, int((c[3] - c[1]) * s)), Image.BICUBIC); x = np.asarray(a, float) / 255; lo, hi = np.percentile(x, 1), np.percentile(x, 99); a = Image.fromarray((np.clip((x - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(a, "RGBA")
    g = np.ceil(c[0] / pas) * pas
    while g < c[2]: X = (g - c[0]) * s; d.line([(X, 0), (X, a.height)], fill=(255, 0, 0, 90)); d.text((X + 2, 2), "%g" % g, fill=(255, 0, 0, 255)); g += pas
    g = np.ceil(c[1] / pas) * pas
    while g < c[3]: Y = (g - c[1]) * s; d.line([(0, Y), (a.width, Y)], fill=(0, 0, 255, 90)); d.text((2, Y + 2), "%g" % g, fill=(0, 0, 255, 255)); g += pas
    D.append(a)
o = Image.new("RGB", (2010, D[0].height), "white"); o.paste(D[0], (0, 0)); o.paste(D[1], (1010, 0)); o.save(B + "vues/" + sys.argv[1], quality=93); print(o.size)
