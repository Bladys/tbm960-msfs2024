import ch, sys
from remplace import fais
PU = [("def jour(a): return .11 + .08 * G.lisse(", "def recul(P):", "def jour(a): return .06 + .13 * G.lisse((np.asarray(a, float) + 163.4) / 1.4)             # largeur du trait entre les deux portes fermees ; au bout arriere, que l'on voit aussi train sorti, il n'est pas plus large que le jeu du tour\n"),
 ("; sous le bord bas de la porte de jambe, une levre de caoutchouc de .055 in continue le trait [E]", " ; le bord bas de la porte de jambe est blanc jusqu'a sa tranche [M] photo Daher e"),
 ("    a = lin(-151.98, -165.95, 9); levre = T.moulure(", "    return garde_sens((T.moulure(G.PEAU, contour_jambe(), P,", ""),
 ('''    return garde_sens((T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)) + levre).T(J_)), garde_sens(''', '''    return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens('''),
]
if __name__ == "__main__": fais({"pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
