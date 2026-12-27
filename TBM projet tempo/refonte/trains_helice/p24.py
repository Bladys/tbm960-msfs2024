from pbr import *
RENTRE = dict(TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667)); S = charge_pbr(["AILE_GAUCHE", "TRAIN_GAUCHE"], RENTRE)
im, Q, mc, ma, F = rp(S, regarde((1.50, -.80, -3.74), (1.50, -.44, -3.885), .17), 1200, 900, MOI + "p24_joint_porte.png", soleil=(.5, -.5, .5), ombre=False)
g = (ma.max(2) > .25) & (Q >= 0); print("pixels clairs :", int(g.sum()))
for i, n in zip(*np.unique(Q[g], return_counts=True)): print("  ", n, F[i]["noeud"], F[i]["mat"], "sommets", len(F[i]["V"]) * 3)
# largeur du joint : profil le long d'une colonne de l'image
A = np.asarray(im.convert("L")).astype(int); x = 600; col = A[:, x]; j = np.where(col > 90)[0]; print("colonne 600, lignes claires :", j[:40].tolist(), "echelle mm/pixel", round(2 * .17 * .39 / 900 * 1e3, 3))
