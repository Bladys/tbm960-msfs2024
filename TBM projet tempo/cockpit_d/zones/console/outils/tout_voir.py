import sys, math, numpy as np
from voir import *
def rx(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M
# rotation de la manette autour de X local : + vers l'arriere. Repere (X droite, Y tige, Z arriere) : Y -> Z pour th > 0
def pos_manette(th): return {"CON_001": rx(th - TH_IDLE), "CON_001_TOILE": rx(min(th, 23.2) - TH_IDLE)}
V = dict(E=(2950, 2350, 4350, 4350, .62), D=(2130, 2280, 2880, 3400, 1.), B=(1500, 1000, 4250, 5000, .3), G=(660, 660, 870, 1000, 3.2), V=(100, 0, 700, 640, 1.5), Z=(330, 100, 930, 647, 1.5), J=(250, 0, 800, 600, 1.5)); TH = dict(E=16.45, D=15.8, B=-11.65, V=15.75, Z=16.06, G=15, J=15)
if __name__ == "__main__":
    for n in (sys.argv[1] if len(sys.argv) > 1 else "EDBGVZJ"):
        x0, y0, x1, y1, k = V[n]; L = scene(0, pos_manette(TH[n])); compare(n, x0, y0, x1, y1, k, "../brouillon/cmp_%s.jpg" % n, L)
