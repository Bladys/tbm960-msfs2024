"""trajet des garnitures pendant l'ouverture : de combien leurs sommets entrent dans l'habillage fixe (section habit(s)), par abscisse"""
from pts25 import *
z = np.load("pt.npz"); A, B, ang = F.AXES["PORTE_PILOTE"]
G = np.arange(0, 120.2, .1); HB_ = Q.habit(G)          # (n, 10, 2)
SF = Q.LS[:-1]
def e_cadre(s, d):
    """bord de l'habillage (e) a l'abscisse s et a la hauteur d ; +9 hors de sa plage"""
    i = np.round((s % Q.TOUR) / .1).astype(int) % len(G); h = HB_[i]; r = np.full(len(s), 9.0)
    for k in range(6): a, b = h[:, k, 1], h[:, k + 1, 1]; m = (d <= a) & (d >= b) & (a > b); t = (a - d) / np.maximum(a - b, 1e-9); r = np.where(m, h[:, k, 0] * (1 - t) + h[:, k + 1, 0] * t, r)
    return r
for nom in ("PP_GARNITURE_HAUT", "PP_GARNITURE_BAS", "PP_FERRURES_PORTE", "PP_CAISSON", "PP_JOINT_TUBE"):
    V = z[nom + ":v"]; r0 = REL(V); s0 = np.concatenate([Q.LS[((g[:, None] - Q.CF) ** 2).sum(2).argmin(1)] for g in np.array_split(r0[:2].T, 40)]); pire = np.full(len(V), -9.0); quand = np.zeros(len(V)); ou = np.zeros((len(V), 3))
    for a in np.r_[np.arange(0, 1, .1), np.arange(1, 6, .25), np.arange(6, 30, 1.0)]:
        P = F.applique(F.matrice(A, B, -a), V); r = REL(P); q = r[:2].T; s = np.concatenate([Q.LS[((g[:, None] - Q.CF) ** 2).sum(2).argmin(1)] for g in np.array_split(q, 40)]); m = (r[2] < -.85) & (np.abs(r[3]) < 3); x = np.where(m, r[3] - e_cadre(s, r[2]), -9); k = x > pire; pire = np.where(k, x, pire); quand[k] = a; ou[k] = np.stack([s, r[3], r[2]], 1)[k]
    print("==", nom)
    for a in np.arange(0, 120, 4):
        i = np.nonzero((s0 >= a) & (s0 < a + 4))[0]
        if len(i):
            j = i[pire[i].argmax()]
            if pire[j] > -.10: print("s %3d-%3d  entre de %+.3f a %.2f deg ; sommet s %.1f e %.2f d %.2f -> s %.1f e %.2f d %.2f" % (a, a + 4, pire[j], quand[j], s0[j], r0[3, j], r0[2, j], *ou[j]))
