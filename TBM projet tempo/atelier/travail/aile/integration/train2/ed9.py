import ch, sys
from remplace import fais
PU = [("def jour(a): return .06 + .13 * G.lisse(", "def recul(P):", "def jour(a): return np.full(np.shape(a), .12)                                            # largeur du trait entre les deux portes fermees [M] Sirocco : .12 a a -154, .17 a -156\n"),
 ("seulement la ou la porte de jambe le cache train sorti (a > -162,2) : au bout arriere, que l'on voit alors, la couleur va jusqu'au bord de la levre [M] F-HAHF, D-FBNV  ; le bord bas de la porte de jambe est blanc jusqu'a sa tranche [M] photo Daher e, sauf au bout arriere, ou une levre de caoutchouc de .055 in continue le trait [E] ; Sirocco pour le trait",
  "seulement en avant de a -157,9, ou la porte de jambe le cache train sorti : plus en arriere on voit alors la face peinte, et elle n'a pas de noir [M] F-HAHF, D-FBNV, N2PD vu de derriere ; la, une levre de caoutchouc de .08 in sous le bord de la porte de jambe continue le trait [E] : elle nait vers a -156,5, derriere ce que montre la photo Daher b, ou ce bord est blanc jusqu'a sa tranche"),
 ("_marche(.047, 15, -162.20, -151.80)", "_marche(.047, 9, -157.90, -151.80)"),
 ('''    a = lin(-161.9, -165.93, 5); levre = T.moulure(G.PEAU, np.asarray(G.uv(bas_jambe(a), a, "b"), float), [(-.02, -.022), (.055, -.030), (.055, -.050), (-.02, -.050)], "joint_noir", bord=(1.9, 1.9), **k)''',
  '''    a = np.r_[-156.4, -156.8, -157.2, -157.7, -158.3, lin(-160.2, -165.93, 4)]; levre = T.moulure(G.PEAU, np.asarray(G.uv(bas_jambe(a) + .09 * (1 - G.lisse((-156.4 - a) / 1.9)), a, "b"), float), [(-.02, -.022), (.08, -.030), (.08, -.050), (-.02, -.050)], "joint_noir", bord=(1.9, 1.9), **k)'''),
]
if __name__ == "__main__": fais({"pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
