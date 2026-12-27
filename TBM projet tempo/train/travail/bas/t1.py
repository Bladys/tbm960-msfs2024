from trace import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
P0 = 13.25
def patte(P0, Zp=2.15):
    L = []
    for X in (-1.05, 1.05):
        L.append((np.array([[X, P0 + .97, Zp - .6], [X, P0 + .97, Zp + .86], [X, P0 - .25, Zp + .86], [X, P0 - .72, Zp + .4], [X, P0 - .72, Zp - .6]]), "TOURNANT", J)); L.append((cerclex(X, P0, Zp, .525), "TOURNANT", J)); L.append((cerclex(X, P0, Zp, .31), "TOURNANT", J))
    return L
C1 = [(cercle(12.30, 1.45), "TOURNANT", R), (cercle(14.05, 1.45), "TOURNANT", R), (cercle(12.02, 1.45), "TOURNANT", V), (cercle(14.2, 2.28), "JAMBE", B), (cercle(14.2, 1.98), "JAMBE", B)] + [(cerclex(X, K.COMPAS_HAUT_T[1], K.COMPAS_HAUT_T[2], .45), "COMPAS_HAUT", C) for X in (-1.86, 1.86)] + [(cerclex(X, *K.COMPAS_GENOU_T[1:], .5), "COMPAS_HAUT", C) for X in (-.86, 1.28)]
trace("6prd11", (150, 100, 1000, 800), 1.7, C1 + patte(13.25), "t1a.jpg")
trace("6prd11", (150, 100, 1000, 800), 1.7, C1 + patte(13.45), "t1b.jpg")
