import sys, os
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
src = open(R, encoding="utf8").read().split("\nOUVERT = dict(")[0]
exec(compile(src, R, "exec"))
for o in bpy.data.objects:
    if o.type == "MESH" and ("ECLAIRAGE" in o.name or "SOUTE_LAMPE" in o.name):
        me = o.data
        for g in o.material_slots:
            m = g.material; print("MAT", o.name, m.name if m else None, "noeuds", [(n.type, getattr(getattr(n, "image", None), "name", "")) for n in m.node_tree.nodes][:12] if m and m.node_tree else None, flush=True)
        for u in me.uv_layers:
            X = [d.uv[0] for d in u.data]; Y = [d.uv[1] for d in u.data]; print("UV", o.name, u.name, "u %.3f..%.3f v %.3f..%.3f" % (min(X), max(X), min(Y), max(Y)), flush=True)
