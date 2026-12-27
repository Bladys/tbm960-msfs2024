# triangles par piece et par os (cote gauche) : blender -b <blend> -P compte.py -- <sortie.json>
import bpy, sys, json
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); R = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("JAMBE_", "ROUEP_", "PORTE_", "PUITS_")) or o.name.endswith("_D"): continue
    m = o.data; m.calc_loop_triangles(); R[o.name] = dict(tri=len(m.loop_triangles), aire=round(sum(t.area for t in m.loop_triangles), 1), os=o.get("os", o.get("os_", "")), prop={k: (o[k] if isinstance(o[k], (int, float, str)) else str(o[k])) for k in o.keys() if k in ("densite", "niv", "ouvert", "atlas", "groupe", "os")})
json.dump(R, open(A[1], "w"), indent=0); print("TOTAL", sum(v["tri"] for v in R.values()), len(R))
