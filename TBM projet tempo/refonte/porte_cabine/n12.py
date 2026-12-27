# -*- coding: utf-8 -*-
"""Teinte du bas de la porte et matiere de la tablette, prises aux memes reglages que la cabine.  python n12.py <pieces_fus_porte_cabine.py>"""
import sys, os
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("import math\nimport numpy as np\n", "import math, os\nimport numpy as np\n")
r("pi = math.pi\n", '''pi = math.pi
# ---- deux choix du joueur, les memes qu'en cabine (pieces_fus_cabine_meubles.py) : une seule teinte pour tout le bas des parois, une seule matiere pour toutes les tablettes
PAROI_BASSE = os.environ.get("TBM_PAROI_BASSE", "claire")          # "claire" : cuir beige gris ; "sombre" : noir ebene, comme F-HAHF
TABLETTES_EN = os.environ.get("TBM_TABLETTES", "carbone")          # "carbone" (verni), "bois_sombre" ou "bois_clair"
FIN_BAS = dict(claire="z_cuir_paroi", sombre="z_cuir_ebene")[PAROI_BASSE]
FIN_TAB, MAT_TAB = dict(carbone=("composite_noir", "carbone verni"), bois_sombre=("z_bois_sombre", "bois sombre mat"), bois_clair=("z_bois_clair", "bois clair mat"))[TABLETTES_EN]
''')
r('"PC_GARNI_BAS", 4900, soude=37.0, fin="garniture_noire"', '"PC_GARNI_BAS", 4900, soude=37.0, fin=FIN_BAS')
r('"PC_GARNI_BOSSE", 5150, fin="garniture_noire"', '"PC_GARNI_BOSSE", 5150, fin=FIN_BAS')
r('return lisse(loft(S_, "garniture_noire"), 50) + lisse(loft(d, "bois_vernis"), 40)', 'return lisse(loft(S_, FIN_BAS), 50) + lisse(loft(d, FIN_TAB), 40)')
r('"garniture_claire" if haut else "garniture_noire", c, w, False)', '"garniture_claire" if haut else FIN_BAS, c, w, False)')
r('np.stack([a[:, 0], b[:, 1], b[:, 2]], 1)], 1), "garniture_noire")', 'np.stack([a[:, 0], b[:, 1], b[:, 2]], 1)], 1), FIN_BAS)')
r('b, m = "bois_vernis", "inox_poli"', 'b, m = FIN_TAB, "inox_poli"')
r('"""tablette plaquee, vernie :', '"""tablette plaquee, dans la matiere de celles de la cabine :')
r('ajoute(tablette(), "PC_TABLETTE", "PORTE_CABINE", "Tablette plaquée de la porte, dans le prolongement de celle de la cabine", "[P] [M]", (-16, 3, 0), "P")',
  '''q = tablette()
    if TABLETTES_EN == "carbone": ajoute(_garde(q, FIN_TAB), "PC_TABLETTE", "PORTE_CABINE", "Tablette de la porte en %s, dans le prolongement de celle de la cabine" % MAT_TAB, "[P] [M]", (-16, 3, 0), "X"); ajoute(_garde(q, FIN_TAB, False), "PC_TABLETTE_FILET", "PORTE_CABINE", "Filet métallique clair sur l'arête de la tablette de la porte", "[P] [M]", (-16, 3, 0), "P")
    else: ajoute(q, "PC_TABLETTE", "PORTE_CABINE", "Tablette de la porte en %s, dans le prolongement de celle de la cabine" % MAT_TAB, "[P] [M]", (-16, 3, 0), "P")''')
r('''def tablette():
''', '''def _garde(P, fin, avec=True):
    """les faces d'une piece qui ont (ou n'ont pas) cette finition."""
    k = [i for i, m in enumerate(P.m) if (m == fin) == avec]; u, j = np.unique(np.concatenate([P.f[i] for i in k]), return_inverse=True); q = Piece(); q.v = P.v[u]; n = 0
    for i in k: l = len(P.f[i]); q.f.append(tuple(int(v) for v in j[n:n + l])); q.uv.append(P.uv[i]); q.m.append(P.m[i]); n += l
    return q


def tablette():
''')
r('"Habillage foncé du bas des montants de la porte"', '"Habillage du bas des montants de la porte, dans la teinte des parois basses"')
compile(t, f, "exec"); open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("fait")
