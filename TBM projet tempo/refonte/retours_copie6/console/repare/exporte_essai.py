# -*- coding: utf-8 -*-
"""export d'essai (niveau 0) des sept zones telles qu'elles sont, vers MON dossier : essai2/. Meme code que cockpit_d/integration/outils/exporte.py, sorties et atlas des textes detournes ; rien n'est ecrit dans integration/ ni dans socle/."""
import os, sys; sys.dont_write_bytecode = True
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/outils/exporte.py"; S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/console/essai2"; os.makedirs(S + "/travail", exist_ok=True)
s = open(F, encoding="utf-8").read(); i = s.index('os.path.join(MOI, "travail", opt.get("sortie", "jeu"))'); assert s.count('os.path.join(MOI, "travail"') == 2
s = s.replace('os.path.join(MOI, "travail"', 'os.path.join(%r, "travail"' % S); sys.argv[0] = F; __file__ = F; exec(compile(s, F, "exec"))
