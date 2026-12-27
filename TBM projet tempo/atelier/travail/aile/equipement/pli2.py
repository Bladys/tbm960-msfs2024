from lignes import *
np.set_printoptions(precision=2, suppress=True, linewidth=170)
PLI_H = [(3349, 1322), (3348, 1340), (3345, 1400), (3343, 1450), (3344, 1500), (3347, 1550), (3350, 1600), (3353, 1660)]
FINE_H = [(3252, 1307), (3258, 1320), (3266, 1350), (3268, 1400), (3267, 1450), (3266, 1500), (3264, 1530)]
for R in (5.85, 5.95):
    print("R", R)
    for nom, d in (("PLI", {**PLI, "hegm": PLI_H}), ("FINE", {**FINE, "hegm": FINE_H})):
        for k, pts in d.items():
            q = []
            for p in pts:
                L = np.asarray(cyl(k, p, R)).ravel()
                q.append((np.degrees(np.arctan2(abs(L[0]), L[1])), L[2]))
            q = np.array(q); q = q[np.argsort(-q[:, 0])]; print(nom, k, " ".join("%.0f:%.2f" % tuple(t) for t in q))
