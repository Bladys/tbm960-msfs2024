# photo redressee contre rendu : superpose_fus.py <dossier des r_*.png> <vue> <sortie.jpg> trois|melange|contour [x0,y0,x1,y1 en fraction]
import sys, os
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); d, v, s = sys.argv[1:4]; mode = sys.argv[4] if len(sys.argv) > 4 else "trois"; z = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
p = Image.open(D + "/vues_fus/%s.jpg" % v).convert("RGB"); r = Image.open(d + "/r_%s.png" % v).convert("RGB").resize(p.size)
if z: b = (int(z[0] * p.width), int(z[1] * p.height), int(z[2] * p.width), int(z[3] * p.height)); p, r = p.crop(b), r.crop(b)
g = r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 24 else 0); t = p.copy(); t.paste((0, 255, 60), mask=g); L = [p, t, r] if mode == "trois" else [Image.blend(p, r, .5)] if mode == "melange" else [t]
im = Image.new("RGB", (sum(x.width for x in L) + 8 * (len(L) - 1), p.height)); x = 0
for q in L: im.paste(q, (x, 0)); x += q.width + 8
im.save(s, quality=90); print(s, im.size)
