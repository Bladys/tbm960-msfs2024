# place, dans la porte FERMEE, de ce qu'on voit sur sa face interieure dans LVYd
from camera import *
F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); k, C = F.contour("soute"); C = T.serre(C, .3, .3); B = k.point(C); cam = charge("LVYd_j")
M = F.matrice((24.763, 8.283, -79.0), (25.326, 7.805, -90.6), -112.1); I = np.linalg.inv(M); o = F.applique(I, cam.pos); D = cam.rayon([(966, 159.5), (992, 159.5), (992, 168), (966, 168), (879.5, 155), (885, 178), (859, 12), (870, 12), (1030, 7.5), (1043, 7.5), (859, 9.5), (859, 14)]); D = D @ I[:3, :3].T
def bord(y, av): m = (np.abs(B[:, 1] - y) < .6) & ((B[:, 2] > -83) == av); q = B[m]; q = q[np.argsort(q[:, 1])]; return np.interp(y, q[:, 1], q[:, 2])
for n, d in zip("etiq_g_haut etiq_d_haut etiq_d_bas etiq_g_bas patte_haut patte_bas fente_av0 fente_av1 fente_ar0 fente_ar1 fente_av_h fente_av_b".split(), D):
    t = 100.0
    for _ in range(12): X = o + t * d; dd = X[0] - S.flanc(np.array([X[1]]), np.array([X[2]]), 1)[0, 0] + 1.02; t -= dd / d[0]
    print("%-12s y %6.2f a %7.2f | du bord avant %.2f, du bord arriere %.2f, sous le bord haut %.2f" % (n, X[1], X[2], bord(X[1], True) - X[2], X[2] - bord(X[1], False), 7.95 - X[1]))
