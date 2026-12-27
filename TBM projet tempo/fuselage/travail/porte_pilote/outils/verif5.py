from relief_test import *
np.set_printoptions(precision=2, suppress=True)
for aa, y in ((-132, 11), (-135.3, 10.5), (-128, 10.4), (-122, 10), (-122, 9), (-142.5, 15), (-142.5, 20), (-143, 13)):
    x = np.arange(20, 26, .25); P = np.stack([x, np.full(len(x), y), np.full(len(x), aa)], 1); r = REL(P); print("a", aa, "y", y); 
    for i in range(0, len(x), 2): print("   x %.2f d %5.2f e %5.2f w %5.2f D %5.2f pw %.2f  f %5.2f  clair %5.2f" % (x[i], r[2][i], r[3][i], r[4][i], r[10][i], r[9][i], f_haut(P[i:i+1])[0], vers_clair(P[i:i+1], r[:, i:i+1])[0]))
