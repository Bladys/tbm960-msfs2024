from trace import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
def c3(p, g, x): return [(cerclex(x, p[1], p[2], r), g, c) for r, c in ((.3, C), (.5, R), (.7, J), (.8, V))]
trace("lksn93", (420, 380, 760, 700), 4, c3(K.COMPAS_HAUT_T, "TOURNANT", -1.9) + c3(K.COMPAS_BAS_T, "COULISSANT", -1.9) + c3(K.COMPAS_GENOU_T, "COMPAS_HAUT", -.6), "t5a.jpg")
trace("ydy4d3", (270, 200, 620, 520), 4, c3(K.COMPAS_HAUT_T, "TOURNANT", 1.9) + c3(K.COMPAS_BAS_T, "COULISSANT", 1.9) + c3(K.COMPAS_GENOU_T, "COMPAS_HAUT", .6), "t5b.jpg")
