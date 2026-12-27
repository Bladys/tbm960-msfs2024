from relief_test import *
from cam980 import p980, r980
np.set_printoptions(precision=2, suppress=True, linewidth=220)
def qv(P): a, y = P[:, 2], P[:, 1]; return (a + 129.2) * .809 - (y - 22.2) * .588, (a + 129.2) * .588 + (y - 22.2) * .809
P0, P1, P2, P3 = np.array([0, 0]), np.array([.75, -.69]), np.array([4.53, -.79]), np.array([5.44, 0.])
def coupe(px, A, B):
    o, d = r980(px); d = d[0]; t = np.arange(40, 260, .01); P = o + t[:, None] * d; P = P[(P[:, 0] > 14.2) & (P[:, 0] < 27) & (P[:, 1] > 5) & (P[:, 1] < 30) & (P[:, 2] > -148) & (P[:, 2] < -113)]; q, v = qv(P); n = np.array([-(B - A)[1], (B - A)[0]]); n = n / np.linalg.norm(n); g = (q - A[0]) * n[0] + (v - A[1]) * n[1]; i = np.nonzero(g[:-1] * g[1:] <= 0)[0]
    if not len(i): return "-"
    r = REL(P[i[:1]]); return "q %.2f v %.2f d %.2f w %.2f e %.2f" % (q[i[0]], v[i[0]], r[2][0], r[4][0], r[3][0])
for px in [(400, 299), (405, 297), (420, 294), (435, 291), (455, 287)]: print("haut", px, coupe(px, P0, P1))
for px in [(440, 385), (455, 380), (470, 375), (487, 370)]: print("bas ", px, coupe(px, P2, P3))
for px in [(402, 302), (408, 318), (415, 332), (421, 346), (427, 360), (434, 372), (440, 385)]: print("levre", px, coupe(px, P1, P2))
for px in [(395, 318), (415, 358), (432, 392)]: print("joint noir", px, coupe(px, P1, P2))
