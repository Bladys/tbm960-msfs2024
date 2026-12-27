import ch, sys, numpy as np
from remplace import fais
Z = np.load(ch.U + "contours.npz"); f = lambda C: "[" + ", ".join("(%s, %s)" % (("%.3f" % x).rstrip("0").rstrip("."), ("%.3f" % a).rstrip("0").rstrip(".")) for x, a in C) + "]"
CO = [("PORTE_JAMBE = [(50.6, -151.72)", "\nPUITS_ROUE", "PORTE_JAMBE = " + f(Z["CJ"]) + "      # contour lisse, vrais arcs, du coin avant bas au coin arriere bas par le haut [M] +-0,3 : D-FBNV, N850BN et photo Daher b (camera recalee sur la jambe seule) ; bord bas penche comme sur Sirocco et D-FBNV"),
      ("\nPORTE_BASSE = [(", "      # contour lisse, vrais arcs [M] +-0,3 : bord droit", "\nPORTE_BASSE = " + f(Z["CB"])),
      ("OUVERTURE_TRAIN = [(", "\nPLAFOND_PUITS", "OUVERTURE_TRAIN = " + f(Z["O"]))]
PU = [("def lisse_contour(C, R, creux=.6, pas=8.5):", "def _sur_peau(", ""),
 ("def contour_jambe(): return _sur_peau(lisse_contour(G.PORTE_JAMBE, [.22] + [2.0] * (len(G.PORTE_JAMBE) - 2) + [.22]))      # [M] photo Daher c : coins du bas presque vifs, grands arrondis en haut",
  "def contour_jambe(): return _sur_peau(G.PORTE_JAMBE)                                    # contours lisses des cotes, dont l'ouverture de la peau est le decalage exact : coins du bas presque vifs, grands conges en haut [M] photo Daher c, D-FBNV"),
 ("def contour_basse(): return _sur_peau(G.PORTE_BASSE)                                    # contour lisse des cotes : bord droit", "def contour_basse(): return _sur_peau(G.PORTE_BASSE)                                    # bord droit"),
 ("def bas_jambe(a): b, h = G.PORTE_JAMBE[-1], G.PORTE_JAMBE[0]; return np.interp(a, [b[1], h[1]], [b[0], h[0]])      # bord bas de la porte de jambe fermee",
  "def bas_jambe(a): b, h = G.PORTE_JAMBE[-1], G.PORTE_JAMBE[0]; return b[0] + (np.asarray(a, float) - b[1]) * (h[0] - b[0]) / (h[1] - b[1])      # bord bas de la porte de jambe fermee"),
 ("def recul(P): return RECUL", "\n\ndef panneau(", '''def jour(a): return .11 + .08 * G.lisse((np.asarray(a, float) + 163.0) / 1.5)              # largeur du trait entre les deux portes fermees ; plus mince au bout arriere, que l'on voit aussi train sorti
def recul(P): a = G.PEAU.point(P)[:, 2]; return RECUL * G.lisse((-P[:, 0] - bas_jambe(a) + jour(a)) / .045)      # la levre rentre par une marche de .045 in [M] Sirocco : trait sombre de .24 in entre les deux portes
def _marche(e, n=17, a0=-164.14, a1=-151.70): a = lin(a1, a0, n); return np.asarray(G.uv(bas_jambe(a) - jour(a) + e, a, "b"), float)
'''),
 ("aretes=[_marche(.19), _marche(.145)] + vis_", "aretes=[_marche(0), _marche(.045)] + vis_"),
 ('''entre les deux portes, le trait sombre est au fond de la marche de la porte basse, .09 derriere sa face peinte, et seulement la ou la porte de jambe le cache train sorti (a > -162,1) : dehors, la couleur va jusqu'au bord de la levre [M] F-HAHF, D-FBNV ; Sirocco pour le trait"""''',
  '''entre les deux portes, un trait sombre au fond de la marche de la porte basse, .09 derriere sa face peinte : .145 in de large derriere la porte de jambe, .06 au bout arriere que l'on voit train sorti, ou la couleur va jusqu'au bord de la levre [M] F-HAHF, D-FBNV ; Sirocco pour le trait"""'''),
 ("C = contour_basse(); a = lin(-152.05, -162.1, 9)\n", "C = contour_basse()\n"),
 ('''np.asarray(G.uv(bas_jambe(a), a, "b"), float), [(-.42, -.101), (-.42, -.090), (.143, -.090), (.143, -.101)], "joint_noir", bord=(1.9, 1.9), **k)''', '''_marche(.047, 17, -164.10, -151.86), [(-.20, -.101), (-.20, -.090), (0, -.090), (0, -.101)], "joint_noir", bord=(1.9, 1.9), **k)'''),
 ('''v = T.vis_fraisee(.34, "visserie", "croix", n=16);''', '''v = T.vis_fraisee(.34, "visserie", "croix", prof=.0055, n=16);'''),
]
if __name__ == "__main__": fais({"cotes_aile.py": CO, "pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
