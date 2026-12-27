from axeq2 import *
from tri import *
def q9(z, x0, y0, X, Y): return (x0 + X / z, y0 + Y / z)
a = lambda X, Y: q9(1.92, 790, 560 - 22 / 1.92, X, Y); b = lambda X, Y: q9(2.56, 560, 580 - 22 / 2.56, X, Y); c = lambda X, Y: q9(3.4, 290, 700, X, Y); d = lambda X, Y: q9(3.3, 440, 480, X, Y); e = lambda X, Y: q9(3.4, 740, 850, X, Y)
P_ = {"906": dict(orh=a(293, 143), orh2=a(335, 122), orb=a(368, 497), pat=a(185, 50), ecr=a(215, 78), c_h=a(75, 92), c_b=a(85, 195), pl_av=(715, 629.6), bas_g=a(440, 465), bas_d=a(612, 465), goujb=a(425, 425)),
      "874": dict(orh=b(268, 212), orh2=b(315, 205), orb=b(320, 607), pat=b(168, 108), ecr=b(200, 138), c_h=b(80, 140), c_b=b(82, 300), pl_av=(520.7, 652.6), goujb=b(336, 533)),
      "877": dict(orh=c(335, 325), orb=c(395, 850), pat=c(210, 195), ecr=c(250, 235), c_h=c(105, 248), c_b=c(90, 415), goujb=c(418, 730)),
      "873": dict(orh=d(355, 215), orh2=d(390, 210), orb=d(388, 735), pat=d(245, 100), ecr=d(280, 135), c_h=d(155, 108), c_b=d(143, 285), pl_av=(431, 522.9), goujb=d(388, 680)),
      "854": dict(orh=e(290, 600), orb=e(365, 1030), pat=e(170, 497), ecr=e(212, 535), c_h=e(105, 545), c_b=e(100, 690))}
if __name__ == "__main__":
    for n in ("orh", "orh2", "orb", "goujb", "pat", "ecr", "c_h", "c_b", "pl_av"): tri(n, P_)
