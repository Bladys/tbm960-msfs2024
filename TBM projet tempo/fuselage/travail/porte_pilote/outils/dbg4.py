import sys, os
os.environ["PP_CACHE"] = "1"
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, traceback, warnings
import pieces_fus_porte_pilote as Q
warnings.simplefilter("error", RuntimeWarning)
nt = lambda p: sum(len(a) - 2 for a in p.f) if hasattr(p, "f") else sum(len(q.vertices) - 2 for q in p.data.polygons)
for f in (Q.porte_tole, Q.caisson, Q.cadre, Q.habillage, Q.seuil, Q.charnieres, Q.poignee, Q.phare, Q.levier_int, Q.details_porte, Q.details_cadre):
    try: L = f(); print(f.__name__, [(d["nom"], nt(d["p"])) for d in L])
    except Exception: traceback.print_exc()
