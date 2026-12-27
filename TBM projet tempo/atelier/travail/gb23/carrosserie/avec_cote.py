# -*- coding: utf-8 -*-
"""construit avec une découpe du capot différente de G, sans toucher au fichier commun : bl avec_cote.py <dossier> <x0> <x1> <suite des options de construire.py>"""
import sys, os
CO = os.environ["CO"]; sys.path[:0] = [os.environ["FD"], CO]; i = sys.argv.index("--"); x = (float(sys.argv[i + 2]), float(sys.argv[i + 3])); del sys.argv[i + 2:i + 4]
import cotes_gb23 as G; G.OUVERTURE_CAPOT["x"] = x; print("découpe x", G.OUVERTURE_CAPOT)
f = os.path.join(CO, "construire.py"); exec(compile(open(f, encoding="utf-8").read(), f, "exec"), {"__name__": "__main__", "__file__": f})
