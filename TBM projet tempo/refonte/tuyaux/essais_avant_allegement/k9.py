from quadrille import *
from PIL import Image
quadrille("874", (210, 340, 530, 640), 2.4, REF + "k9_874.jpg", 50, .75)
quadrille("876", (180, 460, 510, 780), 2.4, REF + "k9_876.jpg", 50, .75)
quadrille("846", (420, 820, 740, 1110), 2.4, REF + "k9_846.jpg", 50, .75)
quadrille("865g", (0, 330, 330, 680), 2.4, REF + "k9_865.jpg", 50, .75)
ims = [Image.open(REF + "k9_%s.jpg" % v) for v in ("874", "876", "846", "865")]; W = ims[0].width + ims[1].width + 6; H = max(ims[0].height, ims[1].height) + max(ims[2].height, ims[3].height) + 6; o = Image.new("RGB", (max(W, ims[2].width + ims[3].width + 6), H)); o.paste(ims[0], (0, 0)); o.paste(ims[1], (ims[0].width + 6, 0)); y = max(ims[0].height, ims[1].height) + 6; o.paste(ims[2], (0, y)); o.paste(ims[3], (ims[2].width + 6, y)); o.save(REF + "k9.jpg", quality=93); print(o.size, [i.size for i in ims])
