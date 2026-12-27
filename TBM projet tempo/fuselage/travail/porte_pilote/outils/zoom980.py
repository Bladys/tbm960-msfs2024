"""tuiles photo / rendu agrandies sur t980 : python zoom980.py [suffixe]"""
import sys
from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"; suf = sys.argv[1] if len(sys.argv) > 1 else ""
A = Image.open(R + "recherche/portes/t980_pilote_z.jpg").convert("RGB"); B = Image.open(V + "v980%s.png" % suf).convert("RGB").resize(A.size, 3)
C = [("voyant AR + pene", (186, 200)), ("voyant AV", (527, 442)), ("anneau", (346, 1056)), ("teton", (150, 764)), ("vis doree", (201, 905)), ("voyant int", (330, 795)), ("gache bas", (365, 1095)), ("ferrure", (112, 620)), ("coin haut av", (430, 95)), ("bossage", (440, 330))]
k = 6; h = 34 if len(sys.argv) < 3 else int(sys.argv[2]); W = 2 * h * k; o = Image.new("RGB", (5 * (W + 6), 4 * (W + 6)), "red"); D = ImageDraw.Draw(o)
for i, (n, (x, y)) in enumerate(C):
    r = 2 * (i // 5); c = i % 5
    hh = h if n not in ("coin haut av", "bossage", "anneau") else h * 2
    for j, im in enumerate((A, B)):
        t = im.crop((x - hh, y - hh, x + hh, y + hh)).resize((W, W), 3); t = t.point(lambda v: int(255 * (v / 255) ** .7)); o.paste(t, (c * (W + 6), (r + j) * (W + 6)))
    D.text((c * (W + 6) + 4, r * (W + 6) + 4), n, fill="red")
o.save(V + "zz.jpg", quality=90); print(o.size)
