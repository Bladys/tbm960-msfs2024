# -*- coding: utf-8 -*-
"""Controle independant du premier niveau de detail : des rayons partis de l'exterieur doivent toucher la meme surface que sur le modele maitre.
blender --background --python verifier_trous.py -- <dossier du projet> [nombre de rayons]
Quatre situations : portes fermees, portes ouvertes et bouchon d'huile retire, moteur sans capot, compartiment masque portes fermees. Un ecart signale une face visible retiree a tort."""
import sys, os
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]; PROJET = A[0]; NB = int(A[1]) if len(A) > 1 else 250000; IN = .0254; rng = np.random.default_rng(7)


def releve(objs):
    dg = bpy.context.evaluated_depsgraph_get(); V, F, N = [], [], []; n = 0
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); M = np.array(o.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles()
        t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); V.append(co); F.append(t.reshape(-1, 3) + n); N += [o.name] * (len(t) // 3); n += len(co); o.evaluated_get(dg).to_mesh_clear()
    return np.vstack(V), np.vstack(F), N


S = {}; OUV = "CONDUIT_ECHAPPEMENT TURBINE_PUISSANCE TUYERE_ADMISSION EQUIPEMENTS_PRISE CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR ARBRE_HELICE".split()
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend"))
C = bpy.data.objects["COMMANDES"]; T = [o for o in bpy.data.objects if o.type == "MESH"]; cap = [o for o in T if o.get("groupe") == "CAPOT"]; mot = [o for o in T if o.get("groupe") in ("MOTEUR", "ENTOURAGE")]
for k in (0, 100):
    C["PORTE_GAUCHE"] = C["PORTE_DROITE"] = C["BOUCHON_HUILE"] = float(k); C.update_tag(); bpy.context.view_layer.update(); S["maitre", k, "tout"] = releve(cap + mot)
    if k == 0: S["maitre", k, "moteur"], S["maitre", k, "capot"] = releve(mot), releve(cap + [o for o in mot if o.name in OUV])
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR_EXPORT.blend")); SC = bpy.context.scene
cap, mot = [[o for o in bpy.data.collections["TBM960_%s_LOD0" % m].objects if o.type == "MESH"] for m in ("CAPOT", "MOTEUR")]
for k in (0, 100):
    SC.frame_set(k); bpy.context.view_layer.update(); S["export", k, "tout"] = releve(cap + mot)
    if k == 0: S["export", k, "moteur"], S["export", k, "capot"] = releve(mot), releve(cap + [o for o in mot if o.name in ("MOTEUR_OUVERTURES", "ARBRE_HELICE_MESH")])

bon = True
for k, quoi, titre in ((0, "tout", "portes fermees"), (100, "tout", "portes ouvertes"), (0, "moteur", "moteur sans capot"), (0, "capot", "compartiment masque")):
    va, fa, na = S["maitre", k, quoi]; vb, fb, nb = S["export", k, quoi]; ta, tb = BVHTree.FromPolygons(va.tolist(), fa.tolist()), BVHTree.FromPolygons(vb.tolist(), fb.tolist())
    # points vises : tires au hasard sur la surface du modele maitre ; directions : toute la sphere
    q = va[fa]; aire = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1); i = rng.choice(len(fa), NB, p=aire / aire.sum()); w = rng.dirichlet((1, 1, 1), NB); P = (q[i] * w[:, :, None]).sum(1); D = rng.normal(size=(NB, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    n = np.cross(q[i, 1] - q[i, 0], q[i, 2] - q[i, 0]); D *= np.where((D * n).sum(1) < 0, 1, -1)[:, None]; O = P - D * 4.0; vus = trous = 0; ou = {}
    for o, d in zip(O.tolist(), D.tolist()):
        a = ta.ray_cast(Vector(o), Vector(d), 9)
        if a[0] is None: continue
        t_ = va[fa[a[2]]]
        if np.dot(np.cross(t_[1] - t_[0], t_[2] - t_[0]), d) > 0: continue            # dos d'une face : invisible dans le simulateur
        vus += 1; b = tb.ray_cast(Vector(o), Vector(d), 9)
        if b[0] is None or abs(b[3] - a[3]) > .04 * IN:
            trous += 1; x = ou.setdefault(na[a[2]], [0, None]); x[0] += 1; x[1] = tuple(round(float(z) / IN, 1) for z in a[0])
    part = 100 * trous / max(vus, 1); bon &= part < .02
    print("TROUS %-18s : %d rayons utiles, %d ecarts (%.4f %%) %s" % (titre, vus, trous, part, sorted(ou.items(), key=lambda z: -z[1][0])[:12]), flush=True)
print("TROUS RESULTAT :", "surface identique" if bon else "des faces visibles manquent")
