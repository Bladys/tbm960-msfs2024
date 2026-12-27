import bpy, sys, numpy as np
sys.dont_write_bytecode = True
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f, load_ui=False)
tot = 0
for o in sorted([o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("KARMAN"))], key=lambda o: -len(o.data.polygons)):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); tot += n; d = {}
    for t in me.loop_triangles: m = me.materials[t.material_index]; d[m.name if m else "?"] = d.get(m.name if m else "?", 0) + 1
    print("%-30s %s %6d  %s" % (o.name, o.get("atlas"), n, dict(sorted(d.items(), key=lambda x: -x[1])[:5])), {k: o.get(k) for k in ("niv", "part1", "part2", "part3", "ouvert", "os", "garde") if k in o})
print("total", tot)
