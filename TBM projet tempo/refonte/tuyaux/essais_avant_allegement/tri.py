"""Triangulation de points lus sur plusieurs images calees ; coordonnees dans le repere de la vanne horizontale (axe neuf) et dans l'avion."""
from atelier import *
import pieces_alentour as PA
from scipy.optimize import least_squares
C2N = np.array((18.414, 2.421, -3.85 - 49.67)); Z2N = norme((.2735, .2360, -.9325)); X2N = norme((-.97, -.03, -.24)); QN = repere(C2N, Z2N, X2N); QO = PA._q2()
def g(z, x0, y0, L): return {k: (x0 + a / z, y0 + b / z) for k, (a, b) in L.items()}
V_ = {"877": g(2.9, 150, 440, dict(s1=(403, 453), s2=(150, 615), p1=(138, 683), p2=(577, 460), p3=(928, 493), pal=(775, 690), pv1=(760, 603), pv2=(682, 768), c1=(630, 300), c2=(765, 448), c3=(640, 445), sc1=(597, 452), sc2=(873, 475), ecr=(625, 955), po1=(478, 975))),
      "873": g(2.8, 330, 230, dict(s1=(363, 318), s2=(160, 392), p1=(150, 443), p2=(515, 365), p3=(843, 358), pal=(683, 562), pv1=(683, 468), pv2=(600, 638), pv3=(768, 635), c1=(572, 180), c2=(690, 318), c3=(572, 315), sc1=(528, 350), sc2=(795, 345), ecr=(547, 812), po1=(427, 800))),
      "854": g(2.7, 560, 660, dict(s1=(463, 547), s2=(315, 690), p1=(320, 742), p2=(595, 547), p3=(885, 545), pal=(755, 725), pv1=(750, 640), pv2=(688, 775), pv3=(840, 772), c1=(630, 418), c2=(752, 517), sc1=(610, 537), sc2=(870, 533))),
      "906": g(2.6, 590, 270, dict(s1=(462, 273), s2=(72, 440), p1=(62, 515), p2=(715, 293), p3=(1088, 293), pal=(950, 510), pv1=(927, 425), pv2=(868, 612), c1=(728, 93), c3=(738, 253), c2=(880, 245), sc1=(715, 283), sc2=(1030, 262), ecr=(818, 828), po1=(605, 845))),
      "874": g(1.92, 440, 350 - 22 / 1.92, dict(s1=(218, 208), s2=(42, 292), p1=(40, 332), p2=(345, 228), p3=(577, 235), pal=(473, 377), pv1=(467, 320), pv2=(413, 425), c1=(365, 108), c3=(375, 205), c2=(470, 203), sc1=(350, 217), sc2=(545, 218), ecr=(377, 553), po1=(283, 545)))}
def tri(nom, V_=V_, dit=True, p0=None):
    O = [(v, np.array(d[nom], float)) for v, d in V_.items() if nom in d]
    s = least_squares(lambda p: np.concatenate([(pix(v, H2S(p[None]))[0][0] - q) / 65 for v, q in O]), PA._l(PA._q2(), .4, 4.5, 0) if p0 is None else p0, loss="soft_l1", f_scale=.05); r = np.abs(s.fun).reshape(-1, 2).max(1); p = s.x
    if dit: print("%-4s Q neuf (%6.2f %6.2f %6.2f)  Q ancien (%6.2f %6.2f %6.2f)  avion (%6.2f %6.2f s %6.2f)  restes %s" % (nom, *(np.linalg.inv(QN) @ [*p, 1])[:3], *(np.linalg.inv(QO) @ [*p, 1])[:3], p[0], p[1], -3.85 - p[2], " ".join("%s %.2f" % (v, e) for (v, _), e in zip(O, r))))
    return p
if __name__ == "__main__":
    for n in ("s1", "s2", "p1", "p2", "p3", "pal", "pv1", "pv2", "pv3", "c1", "c2", "c3", "sc1", "sc2", "ecr", "po1"): tri(n)
