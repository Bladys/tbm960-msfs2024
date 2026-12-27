"""agrandit une zone d'une image avec graduations : python zoom3.py ho|dh|chemin k g x0 y0 x1 y1 sortie"""
import sys
from PIL import Image, ImageDraw
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
f = {"ho": W + "recherche/photos/vues/hahf_pilote.png", "dh": W + "recherche/photos/vues/n960dh_pilote.png"}.get(sys.argv[1], sys.argv[1]); k, g = float(sys.argv[2]), float(sys.argv[3]); c = tuple(int(v) for v in sys.argv[4:8])
A = Image.open(f).convert("RGB"); t = A.crop(c).resize((int((c[2] - c[0]) * k), int((c[3] - c[1]) * k)), 3).point(lambda v: int(255 * (v / 255) ** g)); D = ImageDraw.Draw(t)
for x in range((c[0] // 10 + 1) * 10, c[2], 10): X = (x - c[0]) * k; D.line([(X, 0), (X, 12 if x % 50 == 0 else 6)], fill="red"); (x % 50 == 0) and D.text((X + 2, 10), str(x), fill="red")
for y in range((c[1] // 10 + 1) * 10, c[3], 10): Y = (y - c[1]) * k; D.line([(0, Y), (12 if y % 50 == 0 else 6, Y)], fill="red"); (y % 50 == 0) and D.text((13, Y - 5), str(y), fill="red")
t.save(W + "travail/porte_pilote/vues/" + sys.argv[8], quality=92); print(A.size, t.size)
