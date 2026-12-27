# ecrit photos_moi.json (cameras LVYd et LVY1 au format de voir_fus) et les recadrages redresses vues_moi/<vue>.jpg
from camera import *
from PIL import Image
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/videos/stills/"
q = json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/photos_fus.json", encoding="utf8"))
VUES = dict(d_porte=("LVYd", 820, 0, 240, 445, [25, 6, -84], 40, "soute:1"), d_baie=("LVYd", 835, 175, 210, 265, [25, -3, -84], 30, "soute:1"), d_gpu=("LVYd", 715, 455, 170, 240, [20, -20, -70], 22, "gpu:1"), d_carb=("LVYd", 840, 545, 200, 110, [14, -24, -86], 20, ""),
            y_baie=("LVY1", 425, 0, 620, 720, [22, -3, -84], 28, "soute:1"), y_haut=("LVY1", 430, 0, 600, 330, [18, 4, -84], 20, "soute:1"))
os.makedirs("vues_moi", exist_ok=True)
for n in ("LVYd", "LVY1"):
    c = charge(n + "_j"); q["cameras"][n] = dict(f=float(c.f), R=c.R.tolist(), pos=c.pos.tolist(), w=c.w, h=c.h)
for v, (n, x0, y0, w, h, ce, l, e) in VUES.items():
    q["vues"][v] = dict(photo=n, x0=x0, y0=y0, w=w, h=h, centre=ce, large=l, etat=e); im = Image.open(P + n + ".jpg").convert("RGB").crop((x0, y0, x0 + w, y0 + h)).resize((1200, round(1200 * h / w)), Image.LANCZOS); im.save("vues_moi/%s.jpg" % v, quality=90)
json.dump(q, open("photos_moi.json", "w"))
