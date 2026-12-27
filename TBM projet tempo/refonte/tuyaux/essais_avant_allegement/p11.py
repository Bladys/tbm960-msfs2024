from atelier import *
import neuf1, neuf2 as N
Y = N.repere(N.V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24)); I = np.linalg.inv(Y)
for q in ((16.55, -7.75, 33.4), (16.55, -7.75, 34.0), (16.55, -6.0, 33.4)): print(q, np.round((I @ np.array([*N.V(*q), 1]))[:3], 2))
print("z du plan en (16.55,-7.75)", [round(float(-3.85 - (Y @ np.array([-3.92, 4.75, z, 1]))[2]), 2) for z in (.02, .10)], "axe z monde", np.round(Y[:3, 2], 3))
