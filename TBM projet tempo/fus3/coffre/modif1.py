# -*- coding: utf-8 -*-
# corrections du lot, partie 1 : remplacements exacts dans mes sources (chaque motif doit etre trouve une seule fois)
import io
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/coffre/src/"
def rempl(f, L):
    t=io.open(S+f,encoding="utf8",newline="").read()
    for a,b in L:
        n=t.count(a); assert n==1,(f,n,a[:90]); t=t.replace(a,b)
    io.open(S+f,"w",encoding="utf8",newline="").write(t); print(f,len(L),"remplacements")
if __name__ == "__main__": rempl("pieces_fus_coffre.py",[
# --- cote droit du compartiment : suit la peau
("""def y_sol(x):
    \"\"\"hauteur du plancher a l'abscisse x.\"\"\"""",
"""RETRAIT_D = .30                                                                  # le dos des garnitures de droite reste a .30 sous la peau : elle se referme en haut a l'avant (x -19,9 a y 13,5, a -75,9), un bord droit a x fixe la traversait [M]


def x_droit(y, a, d=-RETRAIT_D, maxi=20.09):
    \"\"\"abscisse (negative) du bord droit du compartiment aux hauteurs y, a la station a : le plan maxi, ramene vers l'interieur la ou la peau se referme.\"\"\"
    return -np.minimum(maxi, x_peau(np.atleast_1d(np.asarray(y, float)), a, d))


def y_sol(x):
    \"\"\"hauteur du plancher a l'abscisse x.\"\"\""""),
("""    p += extrusion([(-20.08, 13.55), (-20.08, 7.95)] + list(zip(xl, yl)), A_AV + .03, F.A_PAREFEU - .11, fin="interieur_noir"); L.append(""",
"""    yd = np.array([Y_PLAFOND + .05, 13.2, 12.8, 12.3, 11.6]); p += extrusion(list(zip(x_droit(yd, F.A_PAREFEU - .11, maxi=20.08), yd)) + [(-20.08, 7.95)] + list(zip(xl, yl)), A_AV + .03, F.A_PAREFEU - .11, fin="interieur_noir"); L.append("""),
("""    p = extrusion([(A_AV + .05, Y_SOL - .08), (float(a_arriere(Y_SOL)) - .06, Y_SOL - .08), (float(a_arriere(13.5)) - .06, 13.55), (A_AV + .05, 13.55)], 0, .09, fin="feutre").T(np.array([[0, 0, -1.0, X_DROITE], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]])); dr = p
""",
"""    y = np.array([Y_SOL - .08, 0, 9.5, 11.2, 11.9, 12.5, 13.0, 13.3, Y_PLAFOND + .05]); f = np.array([0, .12, .26, .45, .70, 1]); A = np.stack([A_AV + .05 + f * (float(a_arriere(v)) - .06 - A_AV - .05) for v in y], 1)      # paroi droite : plane, puis inclinee en haut le long de la peau
    X = lambda d, m: np.stack([np.stack([x_droit(y[j:j + 1], A[i, j], d, m)[0] for j in range(len(y))]) for i in range(len(f))]); G0, G1 = (np.stack([x, np.broadcast_to(y, x.shape), A], 2) for x in (X(-RETRAIT_D - .09, -X_DROITE), X(-RETRAIT_D, -X_DROITE + .09))); dr = nappe(G0, G1, "feutre")
"""),
("""p = extrusion([(-20.08, 75.9), (x0, 75.9), (x1, ar), (-20.08, ar)], 0, .09, fin="interieur_noir").T(""",
"""ad = [-75.9, -77.0, -78.0, -79.0, -80.0, -81.5, -84.0]; p = extrusion([(x0, 75.9), (x1, ar), (-20.08, ar)] + [(float(x_droit(Y_PLAFOND + .09, a, maxi=20.08)[0]), -a) for a in ad[::-1]], 0, .09, fin="interieur_noir").T("""),
])
