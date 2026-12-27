"""bandes agrandies : python zoom2.py suffixe k g x0 y0 x1 y1 sortie"""
import sys
from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
suf, k, g = sys.argv[1].strip("-"), float(sys.argv[2]), float(sys.argv[3]); c = tuple(int(v) for v in sys.argv[4:8]); cam = sys.argv[9] if len(sys.argv) > 9 else "980"
A = Image.open(R + "recherche/portes/" + dict([("980", "t980_pilote_z.jpg"), ("330", "n330kt_ml_pil.jpg")])[cam]).convert("RGB"); B = Image.open(V + "v%s%s.png" % (cam, suf)).convert("RGB").resize(A.size, 3)
W, H = int((c[2] - c[0]) * k), int((c[3] - c[1]) * k); o = Image.new("RGB", (2 * W + 6, H), "red"); D = ImageDraw.Draw(o)
for i, im in enumerate((A, B)):
    t = im.crop(c).resize((W, H), 3).point(lambda v: int(255 * (v / 255) ** g)); o.paste(t, (i * (W + 6), 0))
    for x in range((c[0] // 10 + 1) * 10, c[2], 10): X = i * (W + 6) + (x - c[0]) * k; D.line([(X, 0), (X, 12 if x % 50 == 0 else 6)], fill="red"); (x % 50 == 0) and D.text((X + 2, 10), str(x), fill="red")
    for y in range((c[1] // 10 + 1) * 10, c[3], 10): Y = (y - c[1]) * k; D.line([(i * (W + 6), Y), (i * (W + 6) + (12 if y % 50 == 0 else 6), Y)], fill="red"); (y % 50 == 0) and D.text((i * (W + 6) + 13, Y - 5), str(y), fill="red")
o.save(V + sys.argv[8], quality=92); print(o.size)
