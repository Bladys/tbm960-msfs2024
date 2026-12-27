from trace import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
def gab(xs):
    L = []
    for Y, c in ((12.02, V), (12.30, R), (14.05, R), (14.20, B)): L.append((seg((xs * 1.0, Y, -2), (xs * 1.0, Y, 2)), "TOURNANT", c))
    for Y in (9.95, 7.8): L.append((seg((xs * 1.0, Y, -1.6), (xs * 1.0, Y, 1.6)), "COULISSANT", J))
    L += [(cerclex(xs * 1.9, *K.COMPAS_HAUT_T[1:], .45), "TOURNANT", C), (cerclex(xs * 1., *K.COMPAS_GENOU_T[1:], .5), "COMPAS_HAUT", C), (cerclex(xs * 1.9, *K.COMPAS_BAS_T[1:], .45), "COULISSANT", C)]
    L += [(seg((0, 9.9, z), (0, 12.3, z)), "TOURNANT", "#ff00ff") for z in (-.925, .925)]; L += [(cerclex(xs * 4.95, 0, .286, 1.02), "COULISSANT", V)]
    return L
trace("lksn93", (330, 330, 800, 900), 2.4, gab(-1), "t2a.jpg")
trace("ydy4d3", (200, 130, 700, 900), 2.0, gab(1), "t2b.jpg")
