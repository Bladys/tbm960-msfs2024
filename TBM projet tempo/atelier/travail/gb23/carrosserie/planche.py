# -*- coding: utf-8 -*-
"""essai de rangement de la planche P avec une densité réduite pour l'intérieur des tôles : bl planche.py <dossier de sortie> <densité de gb_jaune_int> modules=... nom=..."""
import sys, os
CO = os.environ["CO"]; sys.path.insert(0, CO); i = sys.argv.index("--"); d = float(sys.argv[i + 2]); del sys.argv[i + 2]
import atlas; atlas.DENSITE["gb_jaune_int"] = d; print("densité gb_jaune_int", d)
f = os.path.join(CO, "construire.py"); exec(compile(open(f, encoding="utf-8").read(), f, "exec"), {"__name__": "__main__", "__file__": f})
