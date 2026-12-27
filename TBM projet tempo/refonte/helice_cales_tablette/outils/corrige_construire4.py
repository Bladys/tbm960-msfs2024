# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
remplace(S + "construire.py", [
 ('"VIS_CONE": .10, "CLOISON_AV": .70}', '"VIS_CONE": .015, "CLOISON_AV": .70}\nANGLE = {"CLOISON_AR": 6.0, "PIED": 9.0, "VIS_CONE": 6.0, "BAGUE_DEGIVRAGE": 14.0}      # ecart de normale permis, en degres (24 ailleurs) : sur un bord poli, un coin couche vers le chanfrein casse le reflet en bandes'),
 ("(X, A, T, m, tol, np.zeros(1) if P is None else P)]; f = os.path.join(SORTIE, \"allege\"", "(X, A, T, m, tol, np.array([ANGLE.get(nom, 24.0)]), np.zeros(1) if P is None else P)]; f = os.path.join(SORTIE, \"allege\""),
 ("allege(X, T, A, m, tol, P=P); m2", "allege(X, T, A, m, tol, ang=ANGLE.get(nom, 24.0), P=P); m2"),
 ('"MOYEU_AR_295": .50,', '"MOYEU_AR_295": .65,'),
])
f = S + "exporter.py"; t = open(f, encoding="utf-8").read()
i = t.index("PART = {"); j = t.index("SEUILS = (60"); neuf = '''PART = {"MOYEU_AV_295": (.70, .14, 0), "MOYEU_AR_295": (.65, .14, 0), "CYLINDRE_40": (.70, .25, 0), "BOULONS_430": (.55, 0, 0), "BOULONS_412": (.50, 0, 0),
        "VIS_90": (.32, 0, 0), "VIS_70": (.32, 0, 0), "BUTEE_60": (.5, .2, 0), "PLAQUE_50": (.5, 0, 0), "GRAISSEURS_470": (0, 0, 0), "ENTRETOISES": (.55, 0, 0),
        "CLOISON_AR": (.70, .22, 0), "BAGUE_DEGIVRAGE": (.70, .22, 0), "FAISCEAUX_DEGIVRAGE": (.55, 0, 0), "TIGE_270": (.55, 0, 0), "ECROUS_10_20": (.6, 0, 0), "TIGES_550": (.6, 0, 0),
        "MANCHONS_540": (.5, 0, 0), "ECROUS_530": (.5, 0, 0), "ANNEAU_630": (.6, .25, 0), "ANNEAU_BETA_620": (.65, .25, 0), "RESSORTS_590": (0, 0, 0),
        "ETIQUETTE": (1, 0, 0), "PIED": (.75, .30, 0), "CONTREPOIDS": (.70, .30, 0), "MASSES_EQUILIBRAGE": (.5, 0, 0)}      # pieces deja allegees par construire.py : les parts sont plus grandes qu'avant pour un meme dessin
'''
remplace(f, [(t[i:j], neuf), ('morceau(SRC["VIS_CONE"], (1, .4)[q]', 'morceau(SRC["VIS_CONE"], (1, .55)[q]'), ('.30, MAT["rotation"]) for k in range(5)]', '.18, MAT["rotation"]) for k in range(5)]')])
