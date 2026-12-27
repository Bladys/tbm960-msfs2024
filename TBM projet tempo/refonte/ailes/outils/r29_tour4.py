# -*- coding: utf-8 -*-
"""Quatrieme tour, apres l'essai 3 : biseaux des bouts de boudin (reflets en blocs), logement du volet (moire du nid d'abeilles), vis bronze plus sombres, radome sans nuage."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_peau.py", textes=[
    ('def exacte(nom, p, N, seuil=6.0):\n', 'def exacte(nom, p, N, seuil=6.0, doux=None):\n'),
    ("C'est ce qui donne des reflets continus, quelle que soit la maille\"\"\"\n    V = np.asarray(p.v, float); NC = []; lim = math.cos(math.radians(seuil))\n",
     "C'est ce qui donne des reflets continus, quelle que soit la maille. doux = (axe, degres) : une face basculee surtout le long de cet axe garde la normale lisse jusqu'a ces degres (petit biseau du bout d'un boudin : a plat, chaque facette renvoyait son propre morceau de ciel)\"\"\"\n    V = np.asarray(p.v, float); NC = []; lim = math.cos(math.radians(seuil))\n    def adoucie(m, c):\n        if doux is None: return False\n        c = c / max(np.linalg.norm(c), 1e-12); e = m - c; return m @ c > math.cos(math.radians(doux[1])) and abs(e @ np.asarray(doux[0], float)) > .7 * np.linalg.norm(e)\n"),
    ('NC += list(n if np.isfinite(n).all() and m @ c > lim * np.linalg.norm(c) else np.repeat(m[None], len(f), 0))',
     'NC += list(n if np.isfinite(n).all() and (m @ c > lim * np.linalg.norm(c) or adoucie(m, c)) else np.repeat(m[None], len(f), 0))'),
    ('return exacte(nom, p, np.concatenate([N, N])[p.places], 3.2)', 'return exacte(nom, p, np.concatenate([N, N])[p.places], 3.2, ((1.0, 0, 0), 14.0))'),
    ('FINS_LOG = [JAUNE] + [NID] * (NC - 2)', 'FINS_LOG = [JAUNE] + [BLANC] * (NC - 2)      # blanc uni : a 1 pixel par mm les alveoles de 6 mm ne donnaient qu\'un moire'),
    ('nappe(C, NID, fins=FINS_LOG) if s else retourne(nappe(C, NID, fins=FINS_LOG))', 'nappe(C, BLANC, fins=FINS_LOG) if s else retourne(nappe(C, BLANC, fins=FINS_LOG))'),
], essai=essai)
change(R + "/aile/famille.py", textes=[
    ('    "vis_bronze": ((.300, .232, .165), .29,', '    "radome_noir": ((.0105, .0105, .0112), .19, 0, 0, 0, ((.03, .03, .03), 0), 0, "radome peint en noir brillant, uni"),      # [M] F-HEGM, N960DH : un miroir ; le noir commun a des nuages qui cassaient le bord des reflets\n    "vis_bronze": ((.215, .162, .112), .30,'),
], essai=essai)
import re
p = R + "/aile/pieces_aile_equipement.py"; s = open(p, encoding="utf-8").read(); print("noir_brillant dans equipement :", [i + 1 for i, l in enumerate(s.split("\n")) if "noir_brillant" in l])
change(p, textes=[('["noir_brillant"] * (len(prof) - 4)', '["radome_noir"] * (len(prof) - 4)'), ('R = revolution(prof[:k0 + 1], 60, "noir_brillant", fins=fins[:k0], ang0=0.0) + calotte(prof[k0:], 60, "noir_brillant")', 'R = revolution(prof[:k0 + 1], 60, "radome_noir", fins=fins[:k0], ang0=0.0) + calotte(prof[k0:], 60, "radome_noir")')], essai=essai)
