"""regle graduee en x posee sur le bord d'attaque et sur la peau, photo DGA 1372 : ou tombe la nacelle ?"""
from rayons import *
from PIL import Image, ImageDraw
f, p, o = S.camera("dga"); im = Image.open(f).convert("RGB"); x0, y0, x1, y1 = 560, 1230, 860, 1400; k = 6; c = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(c); z = lambda q: ((q[0] - x0) * k, (q[1] - y0) * k)
for x in np.arange(166, 192.1, 1.0):
    am = float(G.a_ba(x)); a = np.array([am - .02, am - .3, am - 1.0, am - 2.0, am - 4.0 if x % 2 == 0 else am - 2.2]); P = np.stack([np.full(5, x), G.y_haut(np.full(5, x), a), a], 1); u = p(P); d.line([z(q) for q in u], fill=(255, 0, 0) if x % 5 == 0 else (0, 200, 0), width=2)
    if x % 5 == 0 or x in (178,): d.text(z(u[-1] + [-2, 3]), "%g" % x, fill=(255, 0, 0))
c.save(S.TR + "peau/sup/dga_regle.jpg", quality=92)
