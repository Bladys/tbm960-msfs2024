# photo et rendu cote a cote, avec les contours du rendu sur la photo : cote.py vue sortie [x0,y0,x1,y1]
import sys, os
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); v, s = sys.argv[1:3]; z = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
f = D + "/vues_moi/%s.jpg" % v; f = f if os.path.exists(f) else D + "/../../vues_fus/%s.jpg" % v; p = Image.open(f).convert("RGB"); r = Image.open(D + "/" + os.environ.get("VU", "vues") + "/r_%s.png" % v).convert("RGB").resize(p.size)
if z: b = (int(z[0] * p.width), int(z[1] * p.height), int(z[2] * p.width), int(z[3] * p.height)); p, r = p.crop(b), r.crop(b)
k = min(1, 980 / p.width, 1400 / p.height) if not z else min(980 / p.width, 1400 / p.height); p, r = (x.resize((round(x.width * k), round(x.height * k)), Image.LANCZOS) for x in (p, r)); g = r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 26 else 0); t = p.copy(); t.paste((0, 255, 60), mask=g)
im = Image.new("RGB", (p.width * 2 + 8, p.height)); im.paste(t, (0, 0)); im.paste(r, (p.width + 8, 0)); im.save(s, quality=90); print(s, im.size)
