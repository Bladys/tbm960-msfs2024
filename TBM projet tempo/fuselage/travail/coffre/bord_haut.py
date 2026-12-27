# le bord haut de la porte traverse-t-il la peau en s'ouvrant ? profondeur maximale sous la peau, hors de l'ouverture
from camera import *
import sys
def essai(nom, axe, pan=None):
    if pan: F._PAN["soute"] = (1, 95, pan, [2.4, 2.2, 2.7, 2.7]); F._MEMO.clear()
    k, C = F.panneau("soute"); C = T.serre(C, .4, .4); k, H = F.trou("soute"); L = []
    for d in (0, -.05): L.append(k.point(C, d))
    P = np.concatenate(L); A, B, w = axe; pire = []
    for t in (.2, .4, .6, .8, 1.0):
        Q = F.rot(P, A, B, w * t); U = k.de_points(Q); X = k.point(U); N = k.normale(U); d = ((Q - X) * N).sum(1); m = (~T.dedans(U, H)) & (d < 0) & (d > -3); pire.append((t, round(float(-d[m].min()), 2) if m.any() else 0, np.round(Q[m][np.argmin(d[m])], 1).tolist() if m.any() else ""))
    print(nom, pire)
FA = F.AXES["PORTE_SOUTE"]; essai("contour F, axe F     ", FA); essai("contour F, axe ideal ", ((24.644, 8.142, -79.0), (25.335, 7.974, -90.6), -115.0)); essai("contour F, axe moyen ", ((24.70, 8.20, -79.0), (25.25, 7.86, -90.6), -115.0))
V = [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)]; essai("contour corrige, axe F", FA, V); essai("contour corrige, axe ideal", ((24.656, 8.108, -79.0), (25.359, 7.895, -90.6), -115.0), V)
