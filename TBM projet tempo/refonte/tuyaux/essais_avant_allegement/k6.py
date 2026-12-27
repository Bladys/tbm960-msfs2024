from quadrille import *
import pieces_alentour as PA
Q = PA._q2(); L = lambda *p: PA._l(Q, *p)
pts = {"coffret av": L(.52, 5.8, 1.5), "palier": L(.37, 3.45, -.84), "moteur": L(.36, 3.78, 6.9)}
for v in ("877", "873", "854", "865g", "876", "846"): print(v, {k: tuple(np.round(pix(v, H2S(p[None]))[0][0]).astype(int)) for k, p in pts.items()})
quadrille("877", (150, 440, 560, 800), 2.9, REF + "k877a.jpg", 50, .75)
quadrille("873", (330, 230, 760, 560), 2.8, REF + "k873a.jpg", 50, .75)
quadrille("854", (560, 660, 1010, 1010), 2.7, REF + "k854a.jpg", 50, .75)
quadrille("906", (590, 270, 1050, 640), 2.6, REF + "k906a.jpg", 50, .75)
