"""Cadre avant et joint rouge (pieces_capot.py), couleurs, volumes de controle. A n'executer qu'une fois."""
import os, sys
sys.argv = ["x"]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrige3.py"), encoding="utf-8").read().split("A, B = F(")[0])
C = F("src/pieces_capot.py")
# bande brun orange de 1 in (relevee : 0,85 a 1,0), composite noir derriere
C.r('p = p + (nappe(G, c, EP, 2.05, f) + nappe(G, c, 2.03, 3.5, "composite_noir") if dev > 0', 'p = p + (nappe(G, c, EP, 1.20, f) + nappe(G, c, 1.18, 3.5, "composite_noir") if dev > 0')
# languettes : 0,17 x 1,18 in tous les 1,57 in, couchees vers l'interieur
i = C.t.index("        L = longueur(T); m = int(L[-1] / 1.65)"); j = C.t.index("    X = lambda x, y, s: repere(ps(x, y, s), (1, 0, 0), (0, 0, -1))", i)
C.t = C.t[:i] + '''        L = longueur(T); m = int(L[-1] / 1.57)
        for i in range(m):                                                                                 # languettes de tirage, 0,17 x 1,2 in tous les 1,6 in : vers le moteur, a plat sur le cadre ou au-dessus du seuil
            q, t = au_long(T, (i + .5) / m * L[-1]); s = A_S - q[2]; u = np.array([-c, .06 * math.sin(7.3 * i), 0]) if 34 < s < 67.5 else -normale(s, abscisse(s, y=q[1]), c) + np.array([0, 0, (-.30 if s < 40 else .30) + .06 * math.sin(5.1 * i)]); u = norme(u - (u @ t) * t)
            r_ = r_ + bloc(rect(.17, 1.20, .07, 0, .86), -.025, .025, .008, "silicone_rouge").T(repere(q, np.cross(t, u), t))
''' + C.t[j:]; C.k += 1
# le carter creme du coin gauche est maintenant modele avec l'entourage : on ne garde que son symetrique droit
C.r("    for c in (1, -1):\n        q = bloc(adouci([(-1.4, -2.2), (1.7, -2.2), (1.7, -.2), (-.2, 1.9), (-1.4, 1.9)], .35), 0, 1.0, .12, \"plenum_beige\")", "    for c in (-1,):\n        q = bloc(adouci([(-1.4, -2.2), (1.7, -2.2), (1.7, -.2), (-.2, 1.9), (-1.4, 1.9)], .35), 0, 1.0, .12, \"plenum_beige\")")
C.ecrit()
N = F("src/finitions.py")
N.r('"manchon_rouge": ((.560, .0440, .0110),', '"manchon_rouge": ((.545, .0390, .0130),'); N.r('"primaire_orange": ((.440, .135, .0190),', '"primaire_orange": ((.330, .0880, .0170),'); N.r('"silicone_rouge": ((.370, .0240, .0330),', '"silicone_rouge": ((.430, .0400, .0480),'); N.ecrit()
J = F("jeux.py")
J.r('S("ALTERNATEUR ventil.", (*A, 58.6), (*A, 59.1), 2.52)', 'S("ALTERNATEUR carter ar.", (*A, 57.9), (*A, 58.3), 2.92); S("ALTERNATEUR ventil.", (*A, 58.6), (*A, 59.1), 2.92); D_ = PA.AXE_DEM; S("DEMARREUR poulies", (*D_, 60.35), (*D_, 62.4), 2.7); S("DEMARREUR", (*D_, 63.45), (*D_, 70.2), 3.05); S("DEMARREUR adaptateur", (*D_, 57.6), (*D_, 59.8), 3.9)')
J.r('"compresseur_clim", "durites", "vanne_cloison"', '"compresseur_clim", "demarreur_generateur", "durites", "vanne_cloison"'); J.ecrit()
