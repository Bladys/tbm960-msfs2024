# -*- coding: utf-8 -*-
"""Vues d'essai des sieges : rend les arguments de regarde_s.py. python vues.py <prefixe> <nom> [<nom> ...]   (a donner a regarde_s.py, copie de regarde.py ou chaque vue garde sa focale)
Chaque vue : oeil, point vise (repere H, pouces), focale."""
import sys
import numpy as np
V = dict(
    assis=((-9.0, 28.5, -225.0), (4.0, 3.0, -186.0), 22),          # passager arriere droit, yeux a 1,12 m du sol, regarde les sieges d'en face
    voisin=((-9.0, 28.5, -223.0), (10.0, 2.0, -222.0), 22),        # le meme regarde son voisin
    poste=((0.0, 27.0, -143.0), (0.0, 4.0, -196.0), 22),           # depuis l'entree du poste, vers l'arriere
    dos=((1.5, 22.0, -152.0), (11.0, 5.0, -178.0), 30),            # arriere des dossiers intermediaires
    allee=((0.0, 22.0, -197.0), (0.0, 2.0, -228.0), 22),           # debout dans l'allee, vers les sieges arriere
    cible=((-10.5, 14.5, -201.0), (9.0, -4.2, -185.0), 35),        # meme cadrage que la photo du joueur : flanc cote allee, dossier a droite
    coin=((-2.5, 7.0, -207.0), (6.5, -2.8, -193.0), 35),           # gros plan du coin avant, a 40 cm
    porte=((48.0, 17.0, -198.0), (9.0, 2.0, -224.0), 30),          # joueur a la porte ouverte
    tete=((0.0, 26.0, -160.0), (11.5, 16.0, -168.0), 35),           # appuie-tete et epaule d'un siege intermediaire, de derriere
    sangle=((-3.0, 18.0, -196.0), (10.0, 6.0, -178.0), 45),        # boucle et sangle de hanche
    caisson=((0.0, 12.0, -198.0), (9.0, -8.0, -216.0), 35),        # pied des sieges arriere
    loin8=((322.0, 12.0, -205.0), (8.0, 4.0, -214.0), 85),         # 8 m, porte ouverte
    loin13=((520.0, 14.0, -205.0), (8.0, 4.0, -214.0), 120),       # 13 m
    couture=((-5.0, 9.0, -190.0), (4.2, -1.8, -186.0), 40),        # ruban a 30 cm
)
if __name__ == "__main__":
    P, N = sys.argv[1], sys.argv[2:]; f0 = V[N[0]][2]; out = ["focale=%g" % f0]
    for k, n in enumerate(N):
        e, c, f = V[n]; e, c = np.array(e), np.array(c); d = e - c; l = np.linalg.norm(d); u = d / l; g = l * 36 / f
        a = ("%.3f,%.3f,%.3f" % tuple(c), "%.5f,%.5f,%.5f" % tuple(u), "%.3f" % g)
        if k == 0: out += ["centre=" + a[0], "dir=" + a[1], "large=" + a[2]]; premier = "%s_%s.png" % (P, n)
        else: out.append("vue%d=%s_%s.png;%s;%s;%s;%g" % (k + 1, P, n, *a, f))
    print("\n".join([premier] + out))
