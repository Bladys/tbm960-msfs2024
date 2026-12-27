import ch, sys
from remplace import fais
PU = [("_BANDE = G.pchip([0, .10,", "\n_BANDE_B = ", "_BANDE = G.pchip([0, .06, .14, .50, .62, 1.28, 1.42], [.045, .085, .105, .16, .215, .755, .80])      # porte de jambe : comme la basse, un bord colle d'un demi-pouce, un peu bombe, puis la rampe du nid d'abeilles a 39 degres, avec une arete au pied et une au plateau [M] photo Daher b : 1,35 in de large en tout ; vue officielle"),
 ("_BANDE_B = G.pchip([0, .06, .14, .52, .64, 1.14, 1.28], [.075, .085, .10, .125, .18, .54, .58])", "_BANDE_B = G.pchip([0, .06, .14, .50, .60, 1.16, 1.27], [.075, .085, .10, .125, .165, .555, .58])"),
 ("h, [boucle_(1.42)], J_, lambda P: T.distance(P, D) > 1.36, 4.6, [boucle_(e) for e in (.25, .50, .80, 1.10)])", "h, [boucle_(.56), boucle_(1.35)], J_, lambda P: (T.distance(P, D) > 1.31) | (T.distance(P, D) < .55), 4.6, [boucle_(e) for e in (.67, 1.20)])"),
 ("un trait sombre au fond de la marche de la porte basse, .09 derriere sa face peinte : .145 in de large derriere la porte de jambe, .06 au bout arriere que l'on voit train sorti, ou la couleur va jusqu'au bord de la levre [M] F-HAHF, D-FBNV ; Sirocco pour le trait",
  "un trait sombre au fond de la marche de la porte basse, .09 derriere sa face peinte, seulement la ou la porte de jambe le cache train sorti (a > -162,2) : au bout arriere, que l'on voit alors, la couleur va jusqu'au bord de la levre [M] F-HAHF, D-FBNV ; sous le bord bas de la porte de jambe, une levre de caoutchouc de .055 in continue le trait [E] ; Sirocco pour le trait"),
 ("_marche(.047, 17, -164.10, -151.80)", "_marche(.047, 15, -162.20, -151.80)"),
 ('''    return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens(''', '''    a = lin(-151.98, -165.95, 9); levre = T.moulure(G.PEAU, np.asarray(G.uv(bas_jambe(a), a, "b"), float), [(-.02, -.022), (.055, -.030), (.055, -.050), (-.02, -.050)], "joint_noir", bord=(1.9, 1.9), **k)
    return garde_sens((T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)) + levre).T(J_)), garde_sens('''),
]
if __name__ == "__main__": fais({"pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
