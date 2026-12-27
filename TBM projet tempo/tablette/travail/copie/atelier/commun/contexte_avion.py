# -*- coding: utf-8 -*-
"""Avion simplifie, pose sur son train, pour juger une autre famille de pieces a cote de lui : une seule matiere par grande couleur, maillages reduits.
blender --background --python contexte_avion.py -- <projet> <sortie.blend> <COMMANDE:valeur,...> <triangles> <amin,amax> [repere=cotes_gpu.DEPUIS_AVION]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, bpy, numpy as np, importlib
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A if "=" in a); PROJET, SORTIE, ETAT, NT, ZONE = A[:5]; IN = .0254; amin, amax = (float(x) for x in ZONE.split(","))
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_ENSEMBLE.blend")); SC = bpy.context.scene; CMD = bpy.data.objects["COMMANDES"]; print("commandes", sorted(k for k in CMD.keys() if not k.startswith("_")))
for q in ETAT.split(","):
    if q: k, v = q.split(":"); CMD[k] = type(CMD[k])(float(v)) if k in CMD else float(v)
CMD.update_tag(); SC.frame_set(SC.frame_current); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); R = np.eye(4)
if Q.get("repere"): m, n = Q["repere"].split("."); R = np.asarray(getattr(importlib.import_module(m), n), float)
L = []; tot = 0
for o in list(SC.objects):
    if o.type != "MESH" or o.hide_render or (Q.get("sans") and any(o.name.startswith(k) for k in Q["sans"].split("+"))): continue
    e = o.evaluated_get(dg)
    try: me = bpy.data.meshes.new_from_object(e, depsgraph=dg)
    except RuntimeError: continue
    n = len(me.vertices)
    if not n: bpy.data.meshes.remove(me); continue
    c = np.zeros(3 * n); me.vertices.foreach_get("co", c); B = np.array(e.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if H[:, 2].max() < amin or H[:, 2].min() > amax or np.abs(H).max() > 900: bpy.data.meshes.remove(me); continue
    H = H @ R[:3, :3].T + R[:3, 3]; me.vertices.foreach_set("co", (np.stack([H[:, 0], -H[:, 2], H[:, 1]], 1) * IN).ravel()); me.calc_loop_triangles(); tot += len(me.loop_triangles); L.append((o.name, me))
r = min(1.0, float(NT) / max(tot, 1)); print("triangles", tot, "ratio", round(r, 3), "pieces", len(L)); noms = [n for n, _ in L]
MAT = {}


def teinte(m):
    """couleur de base moyenne d'un materiau"""
    if m is None: return (.5, .5, .5)
    n = m.name.lower()
    if any(k in n for k in ("pare_brise", "hublot", "glace", "vitre", "verre")): return (.02, .03, .04)
    if "train" in n or "roue" in n: return (.55, .55, .55)
    if "moteur" in n or "alentour" in n: return (.2, .2, .2)
    if "helice" in n: return (.03, .03, .03)
    return (.72, .72, .72)


neufs = []
for n, me in L:
    c = teinte(me.materials[0] if len(me.materials) else None); k = "CTX_%d" % round(c[0] * 100)
    if k not in MAT: m = bpy.data.materials.new(k); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .4; MAT[k] = m
    me.materials.clear(); me.materials.append(MAT[k]); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); o = bpy.data.objects.new("CTX_" + n, me); neufs.append(o)
for o in list(bpy.data.objects):
    if o not in neufs: bpy.data.objects.remove(o)
for o in neufs:
    SC.collection.objects.link(o); n = len(o.data.polygons)
    if r < 1 and n > 60: m = o.modifiers.new("d", "DECIMATE"); m.ratio = max(r, 24 / n)
dg = bpy.context.evaluated_depsgraph_get(); dg.update(); s = 0
for o in neufs:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); o.data = me; s += len(me.polygons)
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; os.makedirs(os.path.dirname(SORTIE), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=SORTIE, compress=True); print("range", SORTIE, s, "faces", round(os.path.getsize(SORTIE) / 1e6, 1), "Mo")
