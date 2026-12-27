from relief_test import *
from cam980 import p980
np.set_printoptions(precision=2, suppress=True, linewidth=220)
SIL9 = np.array([(202, 164), (206, 140), (211, 114), (224, 82), (242, 61), (261, 49), (300, 50), (340, 57), (380, 65), (410, 75), (430, 92), (440, 110), (450, 145), (460, 185), (480, 235), (500, 285), (520, 330), (540, 385), (555, 420), (568, 470), (577, 520), (590, 575), (604, 642)], float)
def env(f=f_haut, s0=57, s1=104):
    S_, E, D = np.meshgrid(np.arange(s0, s1, .25), np.arange(-3.5, 2.6, .06), np.arange(-5.4, -1.0, .06), indexing="ij"); q, w, t = au(S_.ravel(), 0); P = K.point(q + E.reshape(-1, 1) * w, D.ravel()); m = f(P) < 0; return p980(P[m]), np.stack([S_.ravel()[m], E.ravel()[m], D.ravel()[m]], 1)
if __name__ == "__main__":
    px, C = env()
    # distance de chaque point de la silhouette de la photo a l'enveloppe du nuage, comptee le long de la normale sortante de la silhouette
    n = len(SIL9)
    for i in range(1, n - 1):
        t = SIL9[i + 1] - SIL9[i - 1]; t /= np.linalg.norm(t); nn = np.array([t[1], -t[0]]); r = px - SIL9[i]; k = np.abs(r @ t) < 3; j = (r @ nn)[k].argmax(); v = (r @ nn)[k][j]; print(SIL9[i], "le modele depasse de %.1f px" % v, "au point s %.1f e %.2f d %.2f" % tuple(C[k][j]))
