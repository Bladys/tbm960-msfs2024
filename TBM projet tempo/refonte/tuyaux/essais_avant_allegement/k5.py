from quadrille import *
import pieces_alentour as PA
for v in ("877", "873", "854", "865g", "876"): print(v, np.round(pix(v, H2S(PA.C2[None]))[0][0]))
quadrille("877", (290, 700, 640, 1010), 3.4, REF + "k877v.jpg", 50, .75)
quadrille("873", (440, 480, 800, 800), 3.3, REF + "k873v.jpg", 50, .75)
quadrille("854", (740, 850, 1080, 1160), 3.4, REF + "k854v.jpg", 50, .75)
