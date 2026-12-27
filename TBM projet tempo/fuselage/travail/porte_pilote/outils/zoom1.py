"""photo seule agrandie et graduee : python zoom1.py chemin k g x0 y0 x1 y1 sortie"""
import sys
from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
A = Image.open(sys.argv[1] if ":" in sys.argv[1] else R + sys.argv[1]).convert("RGB"); k, g = float(sys.argv[2]), float(sys.argv[3]); c = tuple(int(v) for v in sys.argv[4:8]); W, H = int((c[2] - c[0]) * k), int((c[3] - c[1]) * k); o = A.crop(c).resize((W, H), 3).point(lambda v: int(255 * (v / 255) ** g)); D = ImageDraw.Draw(o)
for x in range((c[0] // 10 + 1) * 10, c[2], 10): X = (x - c[0]) * k; D.line([(X, 0), (X, 12 if x % 50 == 0 else 6)], fill="red"); (x % 50 == 0) and D.text((X + 2, 10), str(x), fill="red")
for y in range((c[1] // 10 + 1) * 10, c[3], 10): Y = (y - c[1]) * k; D.line([(0, Y), (12 if y % 50 == 0 else 6, Y)], fill="red"); (y % 50 == 0) and D.text((13, Y - 5), str(y), fill="red")
o.save(V + sys.argv[8], quality=92); print(o.size)
