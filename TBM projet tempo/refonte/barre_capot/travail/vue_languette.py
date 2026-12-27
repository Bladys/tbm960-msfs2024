import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/outils")
import numpy as np, projette as p
for n in ("865d", "877", "854", "874", "873", "906"):
    try: c = np.array(p.Q["cameras"][p.Q["vues"][n]["cam"]]["C"])
    except KeyError: print(n, "absent"); continue
    cam = np.array([c[0], c[1], (-c[2] - 3.85 - 31.53) * .967 + 31.6]); q = np.array([20.6, 11.75, 65.05]); v = cam - q; v /= np.linalg.norm(v); print(n, "camera", cam.round(1), "direction vers la camera (x dehors, y haut, s arriere)", v.round(3), "azimut arriere/dehors %.1f deg" % np.degrees(np.arctan2(v[2], v[0])), "echelle %.1f px/in" % p.echelle(n, q))
