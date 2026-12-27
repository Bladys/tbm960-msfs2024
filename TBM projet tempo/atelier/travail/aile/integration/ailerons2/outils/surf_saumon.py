# surface du bout d'aile et contours, hors de Blender : execute le debut de pieces_aile_saumon.py avec de faux modules geo et formes
import sys, types, re, os
AT = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [AT + "/aile", AT + "/commun"]
sys.dont_write_bytecode = True
import numpy as np, math
def charge(fichier=AT + "/aile/pieces_aile_saumon.py", jusque="def bornes_fen"):
    geo = types.ModuleType("geo"); src = open(AT + "/commun/geo.py", encoding="utf-8").read()
    # courbe() : prise telle quelle dans geo.py (pure)
    i = src.index("def courbe("); m = re.search(r"\n(?=\S)", src[i + 5:]); code = src[i:i + 5 + (m.start() if m else len(src))]
    ns = dict(math=math, np=np); exec(code, ns)
    for k in ("Piece", "somme", "revolution", "extrusion", "boite", "cercle", "rot", "tra", "tessellate_polygon", "Vector"): setattr(geo, k, None)
    geo.courbe = ns["courbe"]; formes = types.ModuleType("formes")
    for k in ("repere", "bloc", "rect", "adouci", "rentre", "balaye", "propre", "norme"): setattr(formes, k, None)
    vieux = {k: sys.modules.get(k) for k in ("geo", "formes")}; sys.modules["geo"] = geo; sys.modules["formes"] = formes
    s = open(fichier, encoding="utf-8").read(); s = s[:s.index(jusque)]; e = {"__name__": "saumon_surface", "__file__": fichier}
    exec(compile(s, fichier, "exec"), e)
    return types.SimpleNamespace(**e)
