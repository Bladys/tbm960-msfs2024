"""v de l'encadrement de la glace (vitrage), de la garniture et des bords, a plusieurs q et d"""
from pts25 import *
z = np.load("vitre.npz"); T0 = {}
for nom in ("PP_GARNITURE_HAUT", "PP_BORDS_EMBRASURE", "VITRE_PILOTE_CADRE_INT"):
    V, T_ = z[nom + ":v"], z[nom + ":t"]; r = REL(V); T0[nom] = (np.stack([(V[:, 2] + 129.2) * .809 - (V[:, 1] - 22.2) * .588, (V[:, 2] + 129.2) * .588 + (V[:, 1] - 22.2) * .809, r[2]], 1), T_)
def coupe(nom, q0, d0):
    S, T_ = T0[nom]; q = S[:, 0] - q0; s = q[T_] > 0; k = np.nonzero(s.any(1) & ~s.all(1))[0]; R = []
    for t in T_[k]:
        P = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            i, j = t[a], t[b]
            if (q[i] > 0) != (q[j] > 0): u = q[i] / (q[i] - q[j]); P.append(S[i, 1:] + u * (S[j, 1:] - S[i, 1:]))
        if len(P) == 2 and (P[0][1] - d0) * (P[1][1] - d0) < 0: u = (d0 - P[0][1]) / (P[1][1] - P[0][1]); R.append(P[0][0] + u * (P[1][0] - P[0][0]))
    R = [x for x in R if -1.4 < x < .4]; return min(R) if R else float("nan")
for q0 in (-.18, 0, .3, .8, 1.5, 2.2, 2.8, 3.1, 3.22):
    print("q %5.2f" % q0, " | ".join("%s %s" % (n[:12], " ".join("%6.3f" % coupe(n, q0, d) for d in (-1.55, -1.62, -1.66, -1.72, -1.78, -1.84, -1.90, -1.97, -2.05))) for n in ("VITRE_PILOTE_CADRE_INT", "PP_GARNITURE_HAUT", "PP_BORDS_EMBRASURE")))
