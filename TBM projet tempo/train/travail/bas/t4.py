from trace import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
A = K.AXE
L = [(cerclex(x, A[1], A[2], r), "COULISSANT", c) for x, r, c in ((-2.46, 5.2, R), (2.46, 5.2, R), (0, 6.94, R), (-.83, 6.85, J), (.83, 6.85, J), (-2.18, 3.25, B), (2.18, 3.25, B), (2.75, 1.02, V), (4.95, 1.02, V))]
L += [(seg((x, 1.3, A[2]), (x, 5.2, A[2])), "COULISSANT", C) for x in (2.84, 4.67)]
trace("ia07gt", (0, 0, 1172, 938), 1.3, L, "t4a.jpg")
trace("q49cpv", (0, 0, 1172, 938), 1.3, L + [(cercle(7.8, 1.6), "COULISSANT", R), (cercle(7.8, 1.03), "COULISSANT", J), (cercle(12.3, 1.45), "TOURNANT", R)], "t4b.jpg")
