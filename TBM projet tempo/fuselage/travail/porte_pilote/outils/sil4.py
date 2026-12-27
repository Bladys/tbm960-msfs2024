"""silhouette du coin haut arriere (t980) : point de ma garniture qui fait la silhouette dans chaque colonne, et (s, e) de la silhouette de la photo a plusieurs profondeurs"""
from pts25 import *
Fh = lambda P: Q.f_haut(P)
def premier(px, t0=46, t1=70):
    o, r = ray2("980", px); t = np.arange(t0, t1, .02); P = o + t[:, None] * r; f = Fh(P); i = np.nonzero(f < 0)[0]; return (P[i[0]], f.min()) if len(i) else (P[f.argmin()], f.min())
print("mon rendu : bord superieur de la garniture claire par colonne")
for x in (195, 205, 215, 225, 235, 245, 255, 265, 280, 300):
    a, b = 20.0, 120.0                    # y croissant vers le bas : dehors en haut
    for _ in range(9):
        m = (a + b) / 2; P, f = premier((x, m)); a, b = (a, m) if f < 0 else (m, b)
    P, f = premier((x, b)); r = REL(P[None])[:, 0]; print("x %3d y %.1f : s %.2f e %.2f d %.2f H %s" % (x, b, s_ex(P), r[3], r[2], P.round(1)))
