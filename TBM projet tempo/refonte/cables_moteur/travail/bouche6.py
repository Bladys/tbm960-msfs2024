from bouche2 import *
for x in (12.0, 13.0, 13.5, 14.0):
    print("x", x, "| 906 bord haut :", [croise("906", u, w, "x", x).round(2).tolist()[1:] for u, w in ((804, 1148), (827, 1158), (850, 1168))], "| 877 :", [croise("877", u, w, "x", x).round(2).tolist()[1:] for u, w in ((320, 1180), (358, 1208), (385, 1226), (410, 1243), (432, 1258))])
c, n = V(13.05, -4.85, 40.25), np.array([-.16, .76, -.62]); n = n / np.linalg.norm(n); print("fond de coupe", S(c - n * .9))
from formes import souple
P = [c - n * .1, c - n * .55, c - n * 1.0 + np.array([0, 0, -.12]), V(13.32, -5.98, 40.55), V(13.45, -6.08, 41.5), V(13.62, -6.3, 43.2), V(14.05, -6.75, 45.4), V(14.9, -7.75, 47.9), V(16.1, -9.4, 50.3)]
Q = np.array(souple(P, .3)); J = [(cercle(c, n, .76), (0, 255, 0)), (cercle(c - n * .7, n, .55), (0, 160, 0)), (Q, (255, 128, 0))]
for k in range(12, len(Q) - 1, 6):
    J.append((cercle(Q[k], Q[k + 1] - Q[k - 1], .47), (255, 0, 255)))
planche(sys.argv[1], J)
