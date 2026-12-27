# contour de la fenetre et du dome, de la photo de face vers (X, Y) sur le nez de la tete ; deux cameras
import sys, json, math, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
YB, ZB = T.K.COMPAS_BAS_T[1:]
def surf(y):
    d = y - YB; return ZB + math.sqrt(max(.63 ** 2 - d * d, .3 ** 2)) if d < .40 else 2.953 - (y - 9.275) * .10
for nom in ("face", "face4"):
    if nom != "face": T.CA["face"] = json.load(open(T.B + "cam_%s.json" % nom))
    V = T.Vue("a08_f"); g = "COULISSANT"; E = np.linalg.inv(V.M[g] @ T.K.T2H); C = E[:3, :3] @ (-V.R.T @ V.t) + E[:3, 3]
    def P(u, v):
        p = V.plein(u, v); d = E[:3, :3] @ (V.R.T @ np.array([(p[0] - V.c[0]) / V.f, (p[1] - V.c[1]) / V.f, 1.0])); z = 3.0
        for _ in range(20): q = C + (z - C[2]) / d[2] * d; z = .5 * z + .5 * surf(q[1])
        return round(float(q[0]), 3), round(float(q[1]), 3), round(float(z), 3)
    print(nom); 
    for k, L in dict(fenetre=[(505, 563), (545, 562), (622, 565), (640, 565), (652, 570), (660, 585), (664, 600), (662, 620), (655, 632), (645, 642), (625, 645), (510, 644), (500, 638), (495, 620), (492, 600), (493, 580), (497, 568)], filet=[(503, 580), (506, 572), (520, 571), (538, 572)], dome=[(524, 600), (526, 615), (532, 633), (545, 645), (570, 651), (600, 649), (620, 640), (629, 620), (631, 600), (624, 580), (614, 567), (600, 558), (578, 556), (560, 559), (545, 567), (532, 580)]).items(): print("  ", k, [P(*q) for q in L])
