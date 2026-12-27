import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src", "fuselage"); sys.path[:0] = [os.path.join(ICI, "v2"), ICI, SF]
import pieces_fus_cabine_meubles as M
t = 0
for d in M.pieces(): n = sum(len(f) - 2 for f in d["p"].f); t += n; print("%-34s %5d" % (d["nom"], n))
print("total", t, "etiquettes", [(d["nom"], d["l"], d["h"]) for d in M.DECORS])
