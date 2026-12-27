"""Bords de sortie des deux tubes sur la vue de face e1, avec les coupes du modele (gauche) et de la vue officielle (droite)."""
from face_cam import *
from droit_sortie import bord, coupe
q = np.load("face_cam.npy"); e = lambda X: 1000 * np.exp(q[0]) / np.linalg.norm(np.array(X) - q[4:7])
gc = np.array([(3540.7, 894.2), (3590, 940), (3613.2, 1000.4), (3585, 1062), (3540.7, 1099.7)]); dc = np.array([(1802.2, 892.1), (1759, 907), (1721.4, 940.7), (1705.7, 997.3), (1715.9, 1028.6), (1743.3, 1064), (1810, 1090.7)])
A = anneaux(PC.AXE_ECH, pas=.4); P = cam(q, bord(A, PC.COUPE_ECH))[0]; print("gauche : modele max x %.0f, lu 3613 ; ecarts po" % P[:, 0].max(), (pres(gc, np.vstack([P, P[:1]])) / e((27, 0, -25))).round(2))
p = np.load("droit_fit.npy"); A = anneaux(axe(p, 36), *sect(p), pas=.4)
for ds in (0, -1, -2, -3, -4):
    P = cam(q, bord(A, coupe(ds)) * [-1, 1, 1])[0]; print("droite ds", ds, ": modele min x %.0f, lu 1706 ; ecarts po" % P[:, 0].min(), (pres(dc, np.vstack([P, P[:1]])) / e((-27, 0, -27))).round(2))
