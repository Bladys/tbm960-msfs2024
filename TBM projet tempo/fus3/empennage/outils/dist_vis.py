from lois import *
U = np.r_[-np.geomspace(12.4, .002, 400), 0, np.geomspace(.002, 12.4, 400)]; x, y, a = (np.where(U < 0, E.crete(abs(U), 1)[i], E.crete(abs(U), -1)[i]) for i in range(3)); C = np.stack([x, y, a], 1)
for q in (E.VIS_RACINE, E.VIS_RACINE + np.array([-.3, .4])):
    for (yy, aa) in q[:9]:
        P = E.coque(E.th_y(np.array(yy), np.array(aa)), np.array(aa)); d = np.linalg.norm(C - P, axis=1); i = d.argmin(); print("vis (%.2f, %.2f) x %.2f : a %.2f po de l'arete, u = %.2f ; bride %.2f conge %.2f levre %.2f" % (yy, aa, P[0], d[i], U[i], E.W_BRIDE(U[i]), E.W_CONGE(U[i]), E.W_LEVRE(U[i])))
    print()
for u in (0, .4, 1, 2, 3.07, 4.7, 6.5, 8.5, 10.7, 12.4): print(u, "dessous x y a", np.round([E.crete(np.array([u]), -1)[i][0] for i in range(3)], 2), " dessus", np.round([E.crete(np.array([u]), 1)[i][0] for i in range(3)], 2))
