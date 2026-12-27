# -*- coding: utf-8 -*-
"""peindre.py avec la proposition de decoration (ailes/propositions/decoration_aile.py), sans toucher au fichier de l'atelier. python peint_propose.py <dossier de travail> <dossier texture> <lettres>"""
import os, sys, runpy, importlib.util
os.environ["FAMILLE"] = "aile"; ICI = os.path.dirname(os.path.abspath(__file__)); CO = os.path.join(ICI, "..", "..", "atelier", "commun"); sys.path.insert(0, CO); import chemin
s = importlib.util.spec_from_file_location("decoration_aile", os.path.join(ICI, "..", "propositions", "decoration_aile.py")); m = importlib.util.module_from_spec(s); sys.modules["decoration_aile"] = m; s.loader.exec_module(m); sys.argv[0] = os.path.join(CO, "peindre.py"); runpy.run_path(sys.argv[0], run_name="__main__")
