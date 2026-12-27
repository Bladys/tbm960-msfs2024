"""planche : image de la video a gauche, mon modele vu par la meme camera a droite. python cote.py <dossier> <image> [hauteur]"""
import sys, os
from PIL import Image
os.chdir('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment'); sys.path.insert(0, '.')
D, im = sys.argv[1:3]; h = int(sys.argv[3]) if len(sys.argv) > 3 else 900
if im == "865":
    g, d = Image.open("video/865g.jpg").convert("RGB"), Image.open("video/865d.jpg").convert("RGB"); import video_pts as V
    v = Image.new("RGB", (1676, 943)); v.paste(g, (0, 0)); v.paste(d, (int(V.R5), 0))
else: v = Image.open("video/%s.jpg" % im).convert("RGB")
m = Image.open("%s/m_%s.png" % (D, im)).convert("RGB"); k = {"854": 938, "846": 938, "934": 938}.get(im, 943); W = round(m.width * k / m.height)
v = v.crop((0, 0, min(v.width, W), min(v.height, k))); v = v.resize((round(v.width * h / v.height), h), Image.LANCZOS); m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
o = Image.new("RGB", (v.width + m.width + 6, h), "white") if v.width < 1300 else Image.new("RGB", (v.width, 2 * h + 6), "white"); o.paste(v, (0, 0)); o.paste(m, (v.width + 6, 0) if v.width < 1300 else (0, h + 6)); o.save("%s/c_%s.jpg" % (D, im), quality=90); print(o.size)
