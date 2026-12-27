"""bl bilan_pieces.py <fichier.blend> <sortie.json> [modules] : triangles, boite (H, pouces), planche, niv, aire de chaque piece"""
import bpy, sys, json, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); M = A[2].split(",") if len(A) > 2 else None; out = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons): continue
    m = o.get("module", "")
    if M and m not in M: continue
    me = o.data; me.calc_loop_triangles(); co = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); W = np.array(o.matrix_world); co = co @ W[:3, :3].T + W[:3, 3]; h = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1) / .0254
    out[o.name] = dict(tri=len(me.loop_triangles), som=len(me.vertices), lo=[round(float(x), 2) for x in h.min(0)], hi=[round(float(x), 2) for x in h.max(0)], atlas=o.get("atlas", ""), niv=o.get("niv", 0), aire=round(sum(p.area for p in me.polygons) / .0254 ** 2, 1), module=m, os=o.get("os", ""), mat=[x.name for x in me.materials if x][:6])
json.dump(out, open(A[1], "w"), indent=0); t = {}
for n, d in out.items(): t[d["module"]] = t.get(d["module"], 0) + d["tri"]
print("RESULTAT", t)
for n, d in sorted(out.items(), key=lambda x: (x[1]["module"], -x[1]["tri"])): print("%-34s %6d %-2s niv%d %8.1f %s %s %s" % (n, d["tri"], d["atlas"], d["niv"], d["aire"], d["lo"], d["hi"], d["os"]))
