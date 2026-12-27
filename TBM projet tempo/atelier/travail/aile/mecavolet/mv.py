"""plusieurs vues libres dans un seul programme Blender : mv.py -- <blend> <dossier> <liste.json> [avec=...]
liste : dict(nom, centre, dir, large, etat="volet:1", seul="A,B", cache="..", cote="g", ortho=1, taille, ech, ratio, focale, contexte=0|1)"""
import sys, os, json
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
_a = sys.argv[sys.argv.index("--") + 1:]; _L = json.load(open(_a[2], encoding="utf-8")); sys.argv = sys.argv[:sys.argv.index("--") + 1] + _a[:2] + [x for x in _a[3:]]
__file__ = W + "/commun/voir.py"
exec(compile(open(__file__, encoding="utf-8").read(), __file__, "exec"), globals())
_ctx = [o for o in SC.objects if o.type == "MESH" and "os" not in o or (o.type == "MESH" and o not in PIECES)]; _Q0 = dict(Q); _g = None; _mat = {}
for v in _L:
    Q.clear(); Q.update(_Q0); Q.update({k: x for k, x in v.items() if x not in (None, "", 0)}); c = v.get("cote", "g")
    for o in PIECES:
        o.hide_render = ("seul" in Q and not choisi(o, Q["seul"].split(","))) or ("cache" in Q and choisi(o, Q["cache"].split(","))) or o.get("cote", "") not in ("", c); o["vu"] = 0 if o.hide_render else 1
    for o in _ctx: o.hide_render = not v.get("contexte")
    if v.get("gris"):
        if _g is None: _g = bpy.data.materials.new("GRIS2"); _g.use_nodes = True; b = next(n for n in _g.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.42, .42, .42, 1); b.inputs["Roughness"].default_value = .38
    for o in PIECES:
        for i, s in enumerate(o.material_slots):
            if (o.name, i) not in _mat: _mat[(o.name, i)] = s.material
            s.material = _g if v.get("gris") else _mat[(o.name, i)]
    SC.cycles.samples = int(Q.get("ech", 24)); pose(K.lit(v.get("etat", ""))); vue(v["nom"], v["centre"], v["dir"], float(v["large"]))
