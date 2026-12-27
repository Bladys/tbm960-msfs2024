from quadrille import *
import pieces_alentour as PA
for v in ("906", "874", "877", "873", "854", "865g"): print(v, np.round(pix(v, H2S(PA.C1[None]))[0][0]))
quadrille("906", (260, 290, 660, 650), 2.9, REF + "k906c.jpg", 50, .75)
quadrille("873", (180, 230, 440, 510), 3.6, REF + "k873c.jpg", 50, .75)
quadrille("854", (490, 820, 780, 1110), 3.4, REF + "k854c.jpg", 50, .75)
quadrille("877", (0, 560, 260, 860), 3.6, REF + "k877c.jpg", 50, .75)
