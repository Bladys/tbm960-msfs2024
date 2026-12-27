# -*- coding: utf-8 -*-
"""pose_coque.py (Blender, par bl) : etape 2/3. Ouvre la coque livree EN LECTURE, donne a COQ_CLOISON sa place d'atlas a 0,73 px/mm et la matiere CKP_COQUE__MOQUETTE, enregistre dans src/poste/coque/sortie/coque_bas.blend.
Calcule aussi l'ombre douce du sol et de la cloison (sieges, console, palonniers, en position de repos) : travail/ombre.npz. N'appelle pas le socle, n'ecrit pas dans cockpit_d."""
import bpy, json, os
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; Q = T + "refonte/porte6/src/poste/coque/"; N = 4096
bpy.ops.wm.open_mainfile(filepath=T + "cockpit_d/zones/coque/sortie/coque_bas.blend", load_ui=False)
J = json.load(open(Q + "travail/place.json")); o = bpy.data.objects["COQ_CLOISON"]; me = o.data; m = bpy.data.materials["CKP_COQUE__MOQUETTE"]
if m.name not in [x.name for x in me.materials]: me.materials.append(m)
k = [x.name for x in me.materials].index(m.name); uv = me.uv_layers.active.data; Mw = o.matrix_world
aire = lambda q: .5 * sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))
for c in J["carreaux"]:
    f = me.polygons[c["face"]]; f.material_index = k; av = aire([tuple(uv[l].uv) for l in f.loop_indices]); lo, hi, e = np.array(c["lo"]), np.array(c["hi"]), J["dens"] * 1000
    for l in f.loop_indices:
        p = Mw @ me.vertices[me.loops[l].vertex_index].co; a, b = (hi[0] - p.x) * e, (hi[1] - p.z) * e      # a vers -x (la droite vue du siege), b vers le bas
        x, y = (a, b) if not c["rot"] else ((hi[1] - lo[1]) * e - b, a)                                      # quart de tour sans miroir
        uv[l].uv = ((c["x"] + J["marge"] + x) / N, 1 - (c["y"] + J["marge"] + y) / N)
    ap = aire([tuple(uv[l].uv) for l in f.loop_indices]); print("carreau", c["face"], "rot", c["rot"], "sens garde" if av * ap > 0 else "MIROIR", "rapport d'aire %.1f" % (ap / av))
X = np.load(Q + "travail/scene.npz")["P"].astype(float)[:, :, [0, 2, 1]] * [1, -1, 1]; B = BVHTree.FromPolygons([tuple(p) for p in X.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(X))])
r = np.random.default_rng(5); n = 96; u = (np.arange(n) + .5) / n; a = np.arange(n) * 2.399963; D = np.stack([np.sqrt(u) * np.cos(a), np.sqrt(u) * np.sin(a), np.sqrt(1 - u)], 1); R = .45
def ombre(pts, base):
    s = np.zeros(len(pts)); d = [Vector(v) for v in D @ np.array(base)]
    for i, p in enumerate(pts):
        q = Vector(p)
        for v in d:
            h = B.ray_cast(q, v, R)[3]
            if h is not None: s[i] += 1 - h / R
    return 1 - s / n
gx, gy, gz = np.arange(-.576, .577, .012), np.arange(2.43, 3.90, .012), np.arange(-.39, .36, .012)
S = ombre([(x, y, -.391) for y in gy for x in gx], [(1, 0, 0), (0, 1, 0), (0, 0, 1)]).reshape(len(gy), len(gx)); C = ombre([(x, 2.429, z) for z in gz for x in gx], [(1, 0, 0), (0, 0, 1), (0, 1, 0)]).reshape(len(gz), len(gx))
np.savez(Q + "travail/ombre.npz", gx=gx, gy=gy, gz=gz, sol=S, cloison=C); print("ombre sol", np.percentile(S, [5, 50, 95]).round(2), "cloison", np.percentile(C, [5, 50, 95]).round(2))
bpy.ops.wm.save_as_mainfile(filepath=Q + "sortie/coque_bas.blend", compress=True, copy=True); print("ecrit")
