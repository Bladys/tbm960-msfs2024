from droit_tube import *
import io, contextlib
A = anneaux(PC.AXE_ECH); p = plan_an(A); C = np.array(PC.COUPE_ECH); Cf = np.stack([np.interp(np.linspace(0, len(C) - 1, 400), np.arange(len(C)), C[:, k]) for k in (0, 1)], 1)
def dep(P, u): return np.stack([P[:, 0] + u[0], P[:, 1] + u[1]], 1)
f = lambda u: np.r_[ecart(p, dep(DEH_G, u)), ecart(p, dep(DED_G, u)), pres(dep(SOR_G, u), Cf)]
s = least_squares(f, [0, 2.0], loss="soft_l1", f_scale=.2); print("gauche : decalage (dx, ds)", s.x.round(2), "ecarts", f(s.x).round(2))
u = s.x
print("droite avec ce decalage : outer", dep(DEH_D, u).round(2).tolist()); print("sortie d", dep(SOR_D, u).round(2).tolist()); print("bas d", dep(BAS_D, u).round(2).tolist()); print("ded d", dep(DED_D, u).round(2).tolist())
print("ecart modele gauche en miroir :", ecart(p, dep(DEH_D, u)).round(2), ecart(p, dep(DED_D, u)).round(2), ecart(p, dep(BAS_D, u)).round(2))
