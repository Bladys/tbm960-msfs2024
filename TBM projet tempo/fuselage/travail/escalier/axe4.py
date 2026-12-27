from coupe import *
import passages as Q
from passages import *
V = charge("voisins.npz")
def tout(e=0, m=0):
    R = {}
    for n, P, f, g in (("av", AV, 8.05, "ESCALIER"), ("av i", AV, 7.11, "ESCALIER"), ("ar", AR, -8.05, "ESCALIER"), ("ar i", AR, -7.11, "ESCALIER"), ("mi av", MI, 6.5, "ESC_MARCHE_MI"), ("mi ar", MI, -6.5, "ESC_MARCHE_MI"), ("ba av", BA, 6.6, "ESC_MARCHE_BAS"), ("ba ar", BA, -6.6, "ESC_MARCHE_BAS")): R[n] = F.applique(K.place(g, e, m), h(P, f))
    return R
for th in (136.5, 137.5, 138.5, 139.5):
    K.ANGLE = th; R = tout(); q = np.concatenate(list(R.values())); l = F.x_escalier(q[:, 1], q[:, 2]) + .10
    print(th, "x-lim max %.2f en %s ; x min %.2f ; y max %.2f ; a %.2f %.2f" % ((q[:, 0] - l).max(), np.round(q[(q[:, 0] - l).argmax()], 1), q[:, 0].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max()), {n: round(float((v[:, 0] - F.x_escalier(v[:, 1], v[:, 2])).max()), 2) for n, v in R.items()})
K.ANGLE = 138.5
