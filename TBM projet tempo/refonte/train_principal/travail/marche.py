import sys, os; sys.path.insert(0, os.environ["CO"]); import chemin, numpy as np
import pieces_aile_puits as Q, cotes_aile as G, tolerie as T
C = Q.contour_basse(); 
for e in (0, .047, -.053):
    L = Q._marche(e, 400, -165.0, -151.0); d = T.dedans(L, C); a = G.PEAU.point(L)[:, 2]; print(e, "dedans de a =", a[d].min(), "a", a[d].max(), "distance au bord aux bouts", T.distance(L[d][[0, -1]], C))
print("bas jambe", Q.bas_jambe(np.array([-164.4, -151.45])), "XH", Q.XH, "jambe a", min(p[1] for p in G.PORTE_JAMBE), max(p[1] for p in G.PORTE_JAMBE))
