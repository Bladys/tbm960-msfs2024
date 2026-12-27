"""gh.py x0,y0,x1,y1 sortie dossiers... : la photo gar_haut eclaircie, puis les contours de chaque rendu dessus (fractions du cadre)."""
import sys, json, numpy as np; from PIL import Image, ImageFilter
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; vues = json.load(open(T + "vues.json")); v = "gar_haut"
z = [float(x) for x in sys.argv[1].split(",")]; p = Image.open(T + "/" + vues[v]["fichier"]).convert("RGB"); b = (int(z[0] * p.width), int(z[1] * p.height), int(z[2] * p.width), int(z[3] * p.height)); k = max(1, round(1000 / (b[2] - b[0])))
a = np.asarray(p.crop(b).resize(((b[2] - b[0]) * k, (b[3] - b[1]) * k), Image.LANCZOS), float) / 255; a = np.clip(a * 1.0, 0, 1) ** .45; ph = Image.fromarray((a * 255).astype(np.uint8)); L = [ph]
for d in sys.argv[3:]:
    r = Image.open(T + "travail/direction/vues/" + d + "/r_gar_haut.png").convert("RGB").resize(p.size, Image.LANCZOS).crop(b).resize(ph.size, Image.LANCZOS); g = r.convert("L").filter(ImageFilter.GaussianBlur(1.2)).filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 10 else 0); t = ph.copy(); t.paste((0, 255, 60), mask=g); L += [t, r]
W = Image.new("RGB", (ph.width, sum(i.height for i in L) + 8 * (len(L) - 1))); y = 0
for i in L: W.paste(i, (0, y)); y += i.height + 8
W.save(sys.argv[2], quality=90); print(p.size, W.size)
