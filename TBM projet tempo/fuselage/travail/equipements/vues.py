# -*- coding: utf-8 -*-
"""plusieurs vues libres dans un seul Blender : -- blend dossier [seul=..] [taille=..] [gris=1] nom/x,y,a/dx,dy,da/large[/focale] ..."""
import sys, runpy
A = sys.argv[sys.argv.index("--") + 1:]; L = [a for a in A[2:] if "/" in a]; O = [a for a in A[2:] if "/" not in a]; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"
sys.argv = sys.argv[:sys.argv.index("--") + 1] + A[:2] + O; sys.path.insert(0, SRC); G = runpy.run_path(SRC + "voir_fus.py", run_name="voir")
for a in L:
    n, c, d, l, *f = a.split("/"); f3 = lambda s: [float(x) for x in s.split(",")]; G["vue"](n, f3(c), f3(d), float(l), float(f[0]) if f else 85, float(f[1]) if len(f) > 1 else .8)
