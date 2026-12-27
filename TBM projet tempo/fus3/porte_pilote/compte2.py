import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, os
import file_attente, bpy
import pieces_fus_porte_pilote as Q
def nt(p):
    if hasattr(p,"f"): return sum(len(f)-2 for f in p.f)
    p.data.calc_loop_triangles(); return len(p.data.loop_triangles)
for nom in ("porte_tole","caisson","cadre","habillage","charnieres","phare","details_cadre"):
    try:
        for x in getattr(Q,nom)(): print("  tri",nom,x["nom"],nt(x["p"]))
    except Exception as ex: import traceback; print("  !!",nom,repr(ex)[:200]); traceback.print_exc()
