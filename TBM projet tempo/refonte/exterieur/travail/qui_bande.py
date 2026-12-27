"""qui_bande.py : pieces vues dans la bande claire de la fente de volet, dans le trait rouge des trappes de roue avant et dans les deux trous ronds du capot (train rentre)"""
from rendu import *
MOD = ["FUSELAGE", "CAPOT", "AILE_GAUCHE", "TRAIN", "TRAIN_GAUCHE"]
S = Scene(MOD, dict(FUSELAGE={}, TRAIN=dict(TRAIN_AVANT=0.0), TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.66)), livree=None, q=512)
from collections import Counter
def vue(o, v, g, C, nom):
    im, Q, Z = rend(S, regarde(o, v, g), 1200, 800, None, soleil=(.5, -.6, .3), mode="jeu", relief=True, ombres=False, ss=1); I = S.der_I
    for k, (x0, y0, x1, y1, f) in C.items():
        a = np.asarray(im)[y0:y1, x0:x1].astype(int); i = I[y0:y1, x0:x1]; m = f(a) & (i >= 0); c = Counter((S.pieces[S.M[j]]["module"], S.pieces[S.M[j]]["noeud"], S.pieces[S.M[j]]["mat"].replace("TBM960_", "")) for j in i[m]); print(nom, k, m.sum(), c.most_common(5)); j = i[m]
        if len(j): c0 = S.P[j].mean(1); print("     centre", np.median(c0, 0).round(3), "min", c0.min(0).round(3), "max", c0.max(0).round(3))
rouge = lambda a: (a[..., 0] > 130) & (a[..., 0] > 1.7 * a[..., 1]); clair = lambda a: (a.min(-1) > 175); vert = lambda a: (a[..., 1] > a[..., 0] + 12) & (a[..., 1] > 120); tout = lambda a: np.ones(a.shape[:2], bool)
vue((.9, -1.9, -1.0), (0, -.55, -2.0), .42, dict(trait=(330, 100, 680, 410, rouge), trou_g=(588, 230, 660, 288, tout), trou_g_rouge=(588, 230, 660, 288, rouge), trou_d=(372, 402, 430, 438, tout), trou_d_vert=(372, 402, 430, 438, vert)), "avant")
vue((2.2, -2.2, -5.4), (1.25, -.45, -4.3), .42, dict(bande=(180, 80, 740, 480, clair), croissant=(560, 565, 670, 622, tout)), "princ")
