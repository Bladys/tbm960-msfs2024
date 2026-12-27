# vues.py -- <projet> <sortie> <vues.json> [remplace=<module.blend>:NOM,NOM ...] : plusieurs vues libres de l'ensemble en une seule ouverture ; les pieces nommees sont remplacees par celles d'un module fraichement construit
import sys, os, json
sys.dont_write_bytecode = True
BASE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion"; ICI = BASE + "/corr/queue/src/fuselage"; sys.path.insert(0, ICI)
ARG = sys.argv[sys.argv.index("--") + 1:]; VUES = json.load(open(ARG[2], encoding="utf-8")); REMP = [a.split("=", 1)[1] for a in ARG if a.startswith("remplace=")]; CACHE = sum([a.split("=", 1)[1].split(",") for a in ARG if a.startswith("cache=")], []); LARG = next((a.split("=")[1] for a in ARG if a.startswith("larg=")), "1100"); BR = [a for a in ARG if a.startswith("brut=")]
src = open(BASE + "/src/rendre_avion.py", encoding="utf-8").read(); src = src[:src.index("OUVERT = dict(PORTE_CABINE")]
sys.argv = ["blender", "--", ARG[0], ARG[1], "-", LARG, "40"]; exec(compile(src, "rendre_avion_debut", "exec"))
import numpy as np
from finitions import F as FINI
import atlas as AT
TEINTE = {"fuselage_ext": (.50, .515, .53), "ventre_ext": (.035, .035, .04)}      # teintes de la livree autour des pieces remplacees
def mat(n):
    k = "N_" + n; m = bpy.data.materials.get(k)
    if m is None:
        c, r, me = FINI[n][:3]; m = bpy.data.materials.new(k); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*TEINTE.get(n, c), 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
        if n == "fuselage_ext": b.inputs["Base Color"].default_value = (.42, .44, .47, 1); b.inputs["Metallic"].default_value = .85; b.inputs["Roughness"].default_value = .24
    return m
for q in REMP:
    f, noms = q.rsplit(":", 1); noms = noms.split(",")
    with bpy.data.libraries.load(f, link=False) as (s_, d_): d_.objects = [n for n in s_.objects if any(n.startswith(x) for x in noms)]; charges = list(d_.objects)
    for n, o in zip(charges, d_.objects):
        SC.collection.objects.link(o); bpy.context.view_layer.update(); AT.normales_ponderees(o)
        for i, sl in enumerate(o.material_slots): b = sl.material.name; b = b[:-4] if b[-4:-3] == "." else b; o.data.materials[i] = mat(b)
        v = bpy.data.objects.get(n)
        if v is not None and v is not o: v.hide_render = True; v.hide_viewport = True
        print("REMPLACE", n, "->", o.name, len(o.data.polygons), "faces")
for n in CACHE:
    for o in bpy.data.objects:
        if o.name.startswith(n): o.hide_render = True

from mathutils.bvhtree import BVHTree
import math, importlib
import pieces_fus_peau as PF
G_ = PF.__dict__; S = G_["S"]; IV = VB.transposed()
def maillages(amin=-78.0, amax=-68.0):
    dg = bpy.context.evaluated_depsgraph_get(); R = {}
    for o in SC.objects:
        if o.type != "MESH" or o.hide_render or o.name == "SOL": continue
        bb = [IV @ (o.matrix_world @ Vector(c)) / IN for c in o.bound_box]
        if max(b[2] for b in bb) < amin or min(b[2] for b in bb) > amax: continue
        e = o.evaluated_get(dg); m = e.to_mesh(); n = len(m.vertices); c = np.zeros(3 * n); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = (c @ M[:3, :3].T + M[:3, 3]) @ np.array(IV).T / IN
        m.calc_loop_triangles(); t = np.zeros(3 * len(m.loop_triangles), int); m.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); q = c[t][:, :, 2]; g = (q.max(1) > amin) & (q.min(1) < amax); e.to_mesh_clear()
        if g.any(): R[o.name] = (c, t[g])
    return R
TMAX = float(S.theta_x(G_["F"].PUITS_X(G_["F"].A_JOINT) + .3, G_["F"].A_JOINT, True))
def arbre(R):
    V, T, N, k = [], [], [], 0
    for n, (c, t) in R.items(): V.append(c); T.append(t + k); N += [n] * len(t); k += len(c)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist(), all_triangles=True), N
def bord(th, d=0.0): t = np.array([th]); return S.point(t, PF.bord_avant(t), np.array([d]))[0]
for ang in ((0,) if any(a == 'court' for a in ARG) else (0, 30)):
    pose(dict(PORTE_GAUCHE=ang, PORTE_DROITE=ang)); R = maillages(); bande = [n for n in R if n.startswith("PEAU_FEUILLURE") and "DROITE" not in n]; cb, tb = R[bande[0]]; B1 = BVHTree.FromPolygons(cb.tolist(), tb.tolist(), all_triangles=True); print("ANGLE", ang, "bande", bande, len(tb), "triangles ; objets voisins", len(R))
    for n, (c, t) in R.items():
        if n in bande: continue
        b2 = BVHTree.FromPolygons(c.tolist(), t.tolist(), all_triangles=True); ov = B1.overlap(b2)
        if ov: p = np.array([cb[tb[i]].mean(0) for i, j in ov]); print("   TRAVERSE", n, len(ov), "paires, x %.1f..%.1f y %.1f..%.1f a %.2f..%.2f" % (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max()))
    if ang: continue
    A, N = arbre(R); from collections import Counter; C, loin = Counter(), []
    for i in range(1440):
        if abs(-math.pi + (i + .5) * 2 * math.pi / 1440) > TMAX: continue
        th = -math.pi + (i + .5) * 2 * math.pi / 1440; p = bord(th); q = bord(th, -1.0); n = p - q; n[2] = 0; n /= np.linalg.norm(n); ax = np.array([0, 0, 1.0]); tg = np.cross(n, ax)
        for av in (.015, .042, .070):
            for inc in (-50, -25, 0, 8, 16, 25, 50):
                for lat in (-45, 0, 45):
                    d = -n * math.cos(math.radians(inc)) * math.cos(math.radians(lat)) + ax * math.sin(math.radians(inc)) + tg * math.sin(math.radians(lat)); d /= np.linalg.norm(d); o = p + ax * av + n * .001; h = A.ray_cast(Vector(o), Vector(d), 400)
                    if h[0] is None: C["CIEL"] += 1; loin.append((999, "CIEL", th, inc, lat, *p)); continue
                    C[N[h[2]]] += 1; prof = float(np.dot(p - np.array(h[0]), n))
                    if prof > .5: loin.append((prof, N[h[2]], th, inc, lat, *p))
    print("RAYONS par piece touchee :", C.most_common(14)); print("RAYONS allant a plus de .5 po de profondeur :", len(loin))
    H_ = [l for l in loin if l[1] not in ("CADRE_PORTES", "JOINT_ROUGE")]; print("dont hors cadre et bourrelet :", len(H_)); Z = {}
    for l in H_: k = ("%+.0f" % math.degrees(l[2]) if abs(l[2]) > 1.2 else "%+.0f" % math.degrees(l[2])); Z.setdefault(k, []).append(l)
    for k, g in sorted(Z.items(), key=lambda q: float(q[0])): print("    theta %s : %3d rayons, bord x %.2f..%.2f y %.2f..%.2f, inc/lat %s, vers %s" % (k, len(g), min(x[5] for x in g), max(x[5] for x in g), min(x[6] for x in g), max(x[6] for x in g), sorted({(x[3], x[4]) for x in g})[:9], Counter(x[1] for x in g).most_common(3)))
    if not os.path.exists(BASE + "/corr/queue/outils/coins.npz"):
        D_ = {}
        for n, (c, t) in R.items():
            q = c[t]; lo, hi = q.min(1), q.max(1); m = ((lo[:, 0] < 4.6) & (hi[:, 0] > 2.0) & (hi[:, 1] > 15.2)) | ((hi[:, 0] > 23.8) & (lo[:, 1] < -4.5) & (hi[:, 1] > -9.5)); m &= (lo[:, 2] < -72.4) & (hi[:, 2] > -75.4)
            if m.any(): D_[n] = q[m].astype(np.float32)
        tt = np.radians(np.arange(5, 125, .25)); D_["__bord"] = np.array([[t_, *bord(t_), *bord(t_, -1.0)] for t_ in tt]); np.savez_compressed(BASE + "/corr/queue/outils/coins.npz", **D_)
    for l in sorted(loin, reverse=True)[:12]: print("    prof %.2f %s theta %.1f inc %d lat %d  bord (%.1f, %.1f, %.1f)" % (l[0], l[1], math.degrees(l[2]), l[3], l[4], *l[5:]))
print("FENTE FINI")
