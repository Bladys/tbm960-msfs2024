import sys; sys.path.insert(0, sys.argv[1])
from phot import *
R = lambda x, y: (560 + x / 4.5, 1420 + y / 4.5)
L = {"coin av ext du ressaut": R(500, 262), "bout int de l'arete av": R(605, 232), "coin int av de l'aileron": R(555, 340), "deporteur coin ext av": R(632, 240), "deporteur coin ext ar": R(680, 290), "jonction ail/volet/panneau (lèvre)": R(692, 495)}
for n in ("dga", "dga2"):
    print(n, "echelle px/in", np.round(ech(n, 198, -164), 2))
    for k, p in L.items(): q, e = inv(n, p, "h", 198, -164); print("  %-36s px %7.1f %7.1f -> x %.2f a %.2f (reste %.2f)" % (k, *p, *q, e))
print("modele : deporteur", [k for k in dir(G) if "SPOIL" in k or "DEPOR" in k or "AILERON" in k]); 
for k in dir(G):
    if "SPOIL" in k or "DEPOR" in k or k.startswith("AILERON") or k.startswith("JEU"): print("  ", k, getattr(G, k))
