from atelier import *
import pieces_alentour as PA, sys
g = vars(PA)
import pieces_moteur as PM, glob
for f in sorted(glob.glob('refonte/cables_moteur/travail/neuf_moteur*.py')): exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), vars(PM))
for i in (1, 2, 3, 4):
    exec(compile(open("refonte/cables_moteur/travail/neuf_alentour_%d.py" % i, encoding="utf-8").read(), "n%d" % i, "exec"), g)
c = PA.compresseur_clim(); print("compresseur", compte(c)); V_ = np.asarray(c.v)
def pres(P, n=6):
    P = PA.souple(P, .3)
    for q in P[::max(1, len(P) // 14)]:
        d = np.linalg.norm(V_ - q, axis=1); k = int(np.argmin(d)); print("  (%.2f %.2f %.2f) distance %.2f au sommet (%.2f %.2f %.2f)" % (q[0], q[1], -3.85 - q[2], d[k], V_[k][0], V_[k][1], -3.85 - V_[k][2]))
V = PA.V
pres([V(11.9, 8.25, 49.9), V(9.8, 9.05, 50.55), V(8.15, 9.72, 51.65), V(7.62, 10.18, 52.7), V(7.66, 10.58, 53.6)])
print(); pres([V(11.9, 8.25, 49.9), V(9.8, 9.05, 50.55), V(8.2, 9.75, 51.5), V(7.75, 10.25, 52.5), V(7.95, 10.6, 53.7)])
