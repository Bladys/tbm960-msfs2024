import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
S = [s for s in charge(["FUSELAGE", "CAPOT", "HELICE", "COCKPIT"], FERME) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
o = np.array([12.6, 22.3, -142.5]) * .0254; v = np.array([17.5, 15.5, -113.]) * .0254
im, Q, X = rend(S, regarde(o, v, .55), 1000, 1000, ICI + "n2_oeil.png", soleil=(-.3, .8, .4)); noms(S, Q, .004)
