from trace import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
def boite(X, Y0, Y1, Z0, Z1): return np.array([[X, Y0, Z0], [X, Y1, Z0], [X, Y1, Z1], [X, Y0, Z1], [X, Y0, Z0]])
L = [(boite(-.315, 13.95, 15.25, 2.36, 2.95), "TOURNANT", R), (boite(-2.08, 14.45, 15.2, 2.0, 2.85), "JAMBE", J), (cerclex(-1.9, *K.COMPAS_HAUT_T[1:], .45), "TOURNANT", C), (np.array([[-1, 14.22, 1.3], [-1, 14.22, 3.03], [-1, 13.0, 3.03], [-1, 12.53, 2.6], [-1, 12.53, 1.3]]), "TOURNANT", V)]
trace("lksn93", (360, 300, 600, 500), 5, L, "t3a.jpg")
L = [(P * [-1, 1, 1], g, c) for P, g, c in L]
trace("ydy4d3", (400, 130, 620, 340), 5, L, "t3b.jpg")
