from atelier import *
import pieces_alentour as PA
C = {"valve": np.array((18.41, 2.42, 49.67)), "bas": np.array((20.0, -5.0, 42.3)), "haut": np.array((15.7, 5.4, 35.3)), "coude": np.array((20.0, -5.5, 50.5))}
for n, c in C.items():
    print(n); O = {v: mire.oeil(v) for v in ("906", "874", "877", "873", "854", "865g", "876", "846")}
    for v, o in O.items(): d = c - o; print("   %-5s oeil %s dist %.1f  angle/906 %.1f" % (v, np.round(o, 1), np.linalg.norm(d), math.degrees(math.acos(np.clip(norme(d) @ norme(c - O["906"]), -1, 1)))), np.round(pix(v, c[None])[0][0]))
