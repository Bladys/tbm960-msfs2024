# montre les lignes peintes a la cuisson sous forme de fils noirs, pour en verifier la place : <entree.blend> <sortie.blend>
import sys
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu"]
import chemin, file_attente, bpy, numpy as np
import pieces_gpu_interieur as I
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); I.pieces(); ref = bpy.data.objects["INT_COFFRET"]; IN = .0254
c = bpy.data.curves.new("LIGNES", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .014 * IN; c.bevel_resolution = 0
for d in I.LIGNES:
    P = np.array(d["P"]) * IN; s = c.splines.new("POLY"); s.points.add(len(P) - 1)
    for q, (x, y, a) in zip(s.points, P): q.co = (x, -a, y, 1); q.radius = d["largeur"] / .028
o = bpy.data.objects.new("LIGNES_TMP", c); ref.users_collection[0].objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
o = bpy.data.objects.new("INT_LIGNES_APERCU", me); ref.users_collection[0].objects.link(o)
for k in ref.keys(): o[k] = ref[k]
m = bpy.data.materials.new("trait"); m.diffuse_color = (0, 0, 0, 1); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.004, .003, .002, 1); me.materials.clear(); me.materials.append(m)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[1]); print("LIGNES", len(I.LIGNES), "points", sum(len(d["P"]) for d in I.LIGNES), "ecart max", max(max(np.linalg.norm(np.diff(np.array(d["P"]), axis=0), axis=1)) for d in I.LIGNES))
