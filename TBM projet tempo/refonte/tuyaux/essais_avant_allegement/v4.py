"""gros plans des vannes : photo, contours, modele ; v4.py <module> vues..."""
from atelier import *
import sys, importlib, neuf1 as N, pieces_alentour as PA
mod = sys.argv[1]; M = importlib.import_module(mod) if mod != "-" else PA
P = [M.vannes_prelevement(), M.ferrures_vertes()] + ([N.tubes_prelevement(), N.colliers_prelevement()] if "+" in sys.argv else [])
print("vannes %d ferrures %d" % (compte(P[0]), compte(P[1])))
Vs = {"va906": ("906", (270, 290, 800, 640), 1.9), "vb906": ("906", (560, 270, 1130, 640), 1.8), "vc906": ("906", (790, 560, 1180, 930), 2.4), "va874": ("874", (190, 370, 640, 680), 2.2), "vb874": ("874", (440, 350, 800, 660), 2.4), "vc874": ("874", (560, 580, 820, 860), 3.2), "vb865": ("865g", (0, 0, 1900, 1141), .5), "vb854": ("854", (700, 800, 1300, 1300), 1.4), "vb873": ("873", (150, 200, 750, 700), 1.6), "f906": ("906", (480, 520, 1230, 960), 1.4), "f874": ("874", (330, 560, 920, 960), 1.7), "g906": ("906", (0, 560, 560, 1240), 1.3), "g874": ("874", (0, 560, 560, 1260), 1.3), "j906": ("906", (850, 700, 1320, 1548), 1.4), "j874": ("874", (560, 600, 1000, 1376), 1.5), "s906": ("906", (580, 960, 940, 1200), 2.6), "s874": ("874", (400, 920, 700, 1150), 3.0)}
for v in [a for a in sys.argv[2:] if a != "+"]: n, b, z = Vs[v]; print(v, sur_photo(P, n, REF + "g_%s.jpg" % v, b, z * .7 if b[2] - b[0] > 420 else z * .8))
