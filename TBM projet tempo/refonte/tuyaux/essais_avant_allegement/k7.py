from quadrille import *
from tri import *
import neuf1 as N
for v in ("873", "877", "876", "906", "874"): print(v, Image.open(VD + "v%s.png" % v).size, [tuple(int(k) for k in pix(v, H2S(N._ligne_basse(t)[None]))[0][0]) for t in (0, 2.5, 5, 6.64)])
quadrille("873", (130, 780, 560, 1130), 2.7, REF + "k873b.jpg", 50, .75)
quadrille("876", (150, 1010, 640, 1376), 2.5, REF + "k876b.jpg", 50, .75)
quadrille("906", (380, 1020, 900, 1420), 2.3, REF + "k906b.jpg", 50, .75)
quadrille("874", (240, 960, 640, 1300), 2.9, REF + "k874b.jpg", 50, .75)
