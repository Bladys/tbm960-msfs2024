from relief_test import *
np.set_printoptions(precision=3, suppress=True)
print("M_PH\n", M_PH); print("M_POI\n", M_POI)
M = rep_chant(28.0, -3.7, -.8); print("chant 28\n", M)
print("LS serrure a", (M_POI @ [CX_POI + STADE[0] / 2 - .94, 0, 0, 1])[:3])
for n, (o, d, c) in MV.PENES.items(): r = [v[0] for v in REL(np.array([o]))]; print(n, o, "d %.2f e %.2f s %.1f" % (r[2], r[3], abscisse(np.array([o]))[0]))
