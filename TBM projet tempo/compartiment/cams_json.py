import sys, json
from f7 import *
p = np.load(os.path.join(D, sys.argv[1])); ims = sys.argv[2].split(","); T = {"846": (1940, 2160), "934": (1940, 2160), "854": (2640, 2160), "906": (2340, 2160)}; O = {}
for i, im in enumerate(ims):
    q = p[4 + NC * i:4 + NC * (i + 1)]; O[im] = dict(R=Rot.from_rotvec(q[:3]).as_matrix().tolist(), C=q[3:6].tolist(), f=float(np.exp(q[6])), cx=float(CX[im] + q[8]), cy=float(CY + q[9]), taille=[T[im][0] * E, T[im][1] * E], k1=float(q[7]))
json.dump(O, open(os.path.join(D, "cams.json"), "w"), indent=1); print({k: (round(v["f"]), [round(x, 1) for x in v["C"]]) for k, v in O.items()})
