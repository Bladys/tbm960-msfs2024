# place et taille de chaque objet du module dans H (x gauche, y haut, a vers le nez), en pouces
import numpy as np; Z = np.load("eq_mesh.npz")
for k in sorted(Z.files):
    if k.endswith("|V"): V = Z[k]; print("%-30s %6d tri  x %7.2f %7.2f   y %7.2f %7.2f   a %8.2f %8.2f" % (k[:-2], len(Z[k[:-1] + "T"]), *sum(([V[:, i].min(), V[:, i].max()] for i in range(3)), [])))
