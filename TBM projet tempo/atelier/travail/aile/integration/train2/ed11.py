import ch, sys
from remplace import fais
PU = [("entre les deux portes, un trait sombre au fond de la marche de la porte basse, .09 derriere sa face peinte, seulement en avant de a -157,9,", "    P = [(-.012, -.008)", "entre les deux portes, un filet gris mat de .10 in au pied de la marche de la porte basse, .09 derriere sa face peinte : portes fermees il fait le trait sombre [M] Sirocco ; train sorti il se lit comme l'ombre de la marche, car aucune photo n'y montre de noir [M] Daher e (vue de l'avant exterieur), F-HAHF, D-FBNV, N2PD (de derriere) ; le gris est [E]\"\"\"\n"),
 ('    a = np.r_[-156.4, -156.8,', '    return garde_sens((T.moulure', ''),
 ('_marche(.047, 9, -157.90, -151.80), [(-.20, -.101), (-.20, -.090), (0, -.090), (0, -.101)], "joint_noir"', '_marche(.047, 15, -164.05, -151.80), [(-.10, -.101), (-.10, -.090), (0, -.090), (0, -.101)], "garniture_grise"'),
 ('return garde_sens((T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)) + levre).T(J_)), garde_sens(', 'return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens('),
]
if __name__ == "__main__": fais({"pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
