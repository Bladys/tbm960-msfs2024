# zoom_joint.py sortie nom [v|h] [calque] : photo et rendu cote a cote (h) ou empiles (v)
import sys
from PIL import Image, ImageFilter
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_cabine/vues/"; n = sys.argv[1]; m = sys.argv[2] if len(sys.argv) > 2 else "h"; p = Image.open(D + "p_%s.png" % n).convert("RGB"); r = Image.open(D + "k_%s.png" % n).convert("RGB").resize(p.size); L = [p, r]
if len(sys.argv) > 3: g = r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 22 else 0); t = p.copy(); t.paste((0, 255, 60), mask=g); L = [t, r] if sys.argv[3] == "calque" else [p, t, r]
o = Image.new("RGB", (sum(i.width for i in L) + 6 * (len(L) - 1), p.height) if m == "h" else (p.width, sum(i.height for i in L) + 6 * (len(L) - 1)), "red"); x = 0
for i in L: o.paste(i, (x, 0) if m == "h" else (0, x)); x += (i.width if m == "h" else i.height) + 6
o.save(D + "j_%s.jpg" % n, quality=88); print("j_%s.jpg" % n, o.size)
