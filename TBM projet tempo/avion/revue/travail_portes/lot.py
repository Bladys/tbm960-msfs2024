# -*- coding: utf-8 -*-
"""Lot d'images en un seul chargement. blender --background --python lot.py -- <liste.json>  (vues : nom, centre, dir, large, focale, ratio, soleil, sol, etat, w, ech, livree)"""
import sys, os, json, time
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
L_ = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
SORT_ = L_["sortie"]; LIV = L_.get("livree")
sys.argv = ["blender", "--", W + "avion/revue/projet", SORT_, "-", "1000", "24"] + (["livree=" + LIV] if LIV else [])
src = open(W + "avion/src/rendre_avion.py", encoding="utf-8").read().split("\nOUVERT = dict")[0]
exec(compile(src, "rendre_avion", "exec"), globals())
if L_.get("dump"):
    D = []
    for o in bpy.data.objects:
        D.append(dict(nom=o.name, type=o.type, parent=o.parent.name if o.parent else None, os=o.parent_bone, mod=[m.type for m in o.modifiers], tri=len(o.data.polygons) if o.type == "MESH" else 0, cache=o.hide_render, cust={k: (o[k] if isinstance(o[k], (int, float, str)) else str(type(o[k]))) for k in o.keys()}, coll=[c.name for c in o.users_collection]))
    json.dump(D, open(L_["dump"], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("DUMP", len(D), flush=True)
for v in L_["vues"]:
    if os.path.exists(os.path.join(SORT_, v["nom"] + ".png")) and not v.get("refaire") and not v.get("quoi"): continue
    LARGEUR = int(v.get("w", 900)); SC.cycles.samples = int(v.get("ech", 20))
    CHOIX = None; Q.pop("quoi", None)
    if v.get("quoi"): Q["quoi"] = ",".join("%g:%g" % tuple(p) for p in v["quoi"]); print("== QUOI", v["nom"], flush=True)
    try:
        vue(v["nom"], v["centre"], v["dir"], v["large"], focale=v.get("focale", 70), ratio=v.get("ratio", .75), soleil=v.get("soleil", [.75, .60, .45]), force=v.get("force", 1), avec_sol=v.get("sol", 1) == 1, **v.get("etat", {}))
    except Exception as e: print("ERREUR", v["nom"], repr(e), flush=True)
