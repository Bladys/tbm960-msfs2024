# -*- coding: utf-8 -*-
"""Pour l'assembleur : met la garniture claire de la porte, de l'issue et de leurs hublots (finition `garniture_claire`) dans la couleur unique de la cabine, LIGHT SAND 205 193 173.
usage : python harmonise_garniture.py <dossier refonte/avion/src/fuselage>          (relit, remplace une ligne ou s'arrete, verifie, puis os.replace)"""
import sys, os, shutil, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rustines as R
f = os.path.join(sys.argv[1], "finitions.py"); s = R.lis(f); n = R.harmonise(s)
if n == s: print("deja fait"); sys.exit()
compile(n, f, "exec"); d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "avant", "harmonise_" + time.strftime("%H%M%S")); os.makedirs(d); shutil.copy2(f, d); t = f + ".neuf_parois"
open(t, "w", encoding="utf-8", newline="\n").write(n); assert R.lis(f) == s, "le fichier a change pendant l'ecriture : relancer"; os.replace(t, f); print("garniture_claire harmonisee")
