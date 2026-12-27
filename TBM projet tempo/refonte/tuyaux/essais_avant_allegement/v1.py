from atelier import *
import sys, importlib, time
T0 = time.time(); import neuf1 as N
t, c = N.tubes_prelevement(), N.colliers_prelevement(); print("tubes", compte(t), "colliers", compte(c), "%.1f s" % (time.time() - T0))
Vs = {"906": ((150, 330, 1000, 1000), 1.3), "874": ((100, 560, 900, 1300), 1.4), "877": ((60, 640, 900, 1500), 1.3), "906d": ((850, 350, 1750, 1150), 1.2), "874d": ((700, 500, 1650, 900), 1.2), "906b": ((300, 900, 1250, 1500), 1.2), "854": ((250, 700, 1250, 1500), 1.2), "846": ((350, 900, 1100, 1500), 1.6), "865d": ((0, 300, 900, 1141), 1.2), "865g": ((0, 0, 1900, 1141), .7)}
for v in (sys.argv[1:] or ["906", "874"]):
    b, z = Vs[v]; print(v, sur_photo([t, c], v[:3] if v[:3] != "865" else v, REF + "n_%s.jpg" % v, b, z), "%.1f s" % (time.time() - T0))
