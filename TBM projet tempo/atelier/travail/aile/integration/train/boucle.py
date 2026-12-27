import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import cotes_aile as G, mouv_aile_jambe as MV
np.set_printoptions(suppress=True, precision=2, linewidth=200)
O = np.array([p for p in G.OUVERTURE_TRAIN if np.hypot(p[0] - 40.7, p[1] + 156.2) > 10.05 and p[1] > -160]); O = O[np.argsort(O[:, 0])]
E = dict(volet=0, aileron=0, tab=0, train=0, amorti=0, roue=0)
def jeu(v, t, courbe=MV.courbe):
    """plus petit jeu (centre du flexible) entre la boucle et le bord avant de l'ouverture quand elle coupe la peau : devant du bord a la hauteur de la peau"""
    P = courbe(v) + MV.BASE; Q = G.applique(G.etat({**E, "train": t})["JAMBE"], P); y = G.peau(Q[:, 0], Q[:, 2], "b", 0)[:, 1]; b = np.interp(Q[:, 0], O[:, 0], O[:, 1]); return Q, Q[:, 1] - y, Q[:, 2] - b
if __name__ == "__main__":
    for v in (0, .2, .5, .64, .8, 1): P = MV.courbe(v); print("amorti", v, "avance maxi d = %.2f a h = %.2f u = %.2f" % (P[:, 2].max(), P[P[:, 2].argmax(), 1], P[P[:, 2].argmax(), 0]))
    for t in (.36, .45, .55, .6, .65, .7, .72, .74, .75, .76, .78, .8, .82, .85, .88):
        Q, h, av = jeu(0, t); m = (h > -.25) & (h < .3); print("train %.2f  points dans l'epaisseur de la peau : %3d  avance maxi devant le bord %6.2f" % (t, m.sum(), av[m].max() if m.any() else np.nan), "| plus haut point avance > -.3 :", np.round(Q[(av > -.3) & (h > -.4)][:3], 2).tolist())
