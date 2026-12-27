from trace import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
A = K.AXE
print(m.VUES["gar_bas"], m.cam("gar_bas", "COULISSANT"))
L = [(cerclex(x, A[1], A[2], r), "COULISSANT", c) for x, r, c in ((-2.46, 5.2, R), (2.46, 5.2, R), (0, 6.94, R), (2.18, 3.25, B), (2.75, 1.05, V), (4.95, 1.05, V), (2.24, 1.0, J))]
L += [(seg((3.75 + s * .915 * math.cos(math.radians(12)), 1.3, -s * .915 * math.sin(math.radians(12))), (3.75 + s * .915 * math.cos(math.radians(12)), 6.5, -s * .915 * math.sin(math.radians(12)))), "COULISSANT", C) for s in (-1, 1)]
L += [(cercle(7.8, 1.5), "COULISSANT", R), (cerclex(-1.88, *K.COMPAS_BAS_T[1:], .5), "COULISSANT", C), (cerclex(1.88, *K.COMPAS_BAS_T[1:], .5), "COULISSANT", C)]
trace("gar_bas", (0, 0, 1172, 938), 1.3, L, "t8a.jpg")
