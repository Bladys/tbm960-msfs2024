# -*- coding: utf-8 -*-
"""assemble pieces_fus_porte_pilote.py a partir des blocs de outils/blocs/*.py (ordre alphabetique)"""
import glob, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(ICI, "blocs"); S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/pieces_fus_porte_pilote.py"
t = "\n\n".join(open(f, encoding="utf8").read().strip("\n") for f in sorted(glob.glob(D + "/*.py"))) + "\n"; compile(t, S, "exec"); open(S + ".tmp", "w", encoding="utf8", newline="\n").write(t); os.replace(S + ".tmp", S); print("ecrit", len(t), "octets")
