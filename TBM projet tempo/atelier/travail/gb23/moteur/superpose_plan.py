"""superpose un rendu droit (ortho) sur une vue du plan coté du 15 LD : av, d (vue du côté droit), ar"""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageOps
O, vue = sys.argv[1:3]; K = 3.715
plan = Image.open(O + "/crops/cotes_%s.png" % {"av": "av", "d": "g", "ar": "ar"}[vue]).convert("L"); r = Image.open(O + "/vues/plan_%s.png" % vue).convert("L")
# rendu : 430 mm de large, centre (0, hf 225, z 50) ; plan : centre des pixels selon la vue
cx = {"av": 792.5, "d": 745 + 50 * K, "ar": 792.5}[vue]; cy = {"av": 1807, "d": 1807, "ar": 1773}[vue] - 225 * K; W = int(430 * K); r = r.resize((W, int(W * r.size[1] / r.size[0])))
e = r.filter(ImageFilter.FIND_EDGES); e = ImageOps.autocontrast(e).point(lambda v: 255 if v > 26 else 0)
f = Image.new("L", plan.size, 0); f.paste(e, (int(cx - W / 2), int(cy - r.size[1] / 2)))
out = Image.merge("RGB", (plan, ImageChops.multiply(plan, ImageChops.invert(f)), ImageChops.multiply(plan, ImageChops.invert(f)))); out.save(O + "/vues/sup_%s.png" % vue); print(out.size)
