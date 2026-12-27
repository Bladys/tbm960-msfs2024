# -*- coding: utf-8 -*-
"""Fichier maitre du fuselage : materiaux MSFS 2024, noeuds articules et animes, cables a deux os, lumieres et camera.
blender --background --python finaliser_fus.py -- <dossier de travail> <dossier du projet>

Ligne de temps du fichier obtenu : chaque ouvrant s'ouvre puis se referme, l'un apres l'autre (reperes poses), puis les gouvernes et leurs compensateurs. Image 0 : tout est ferme."""
import sys, os, json, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import msfs, presentation as PR, articulation_fus as AF, jeux_fus as JF
from exportation import vers_blender, IN, A_
from squelette import courbes

T, PROJET = sys.argv[-2], sys.argv[-1]; msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(T, "fus1.blend")); SC = bpy.context.scene; TEX = os.path.join(PROJET, "texture"); M = msfs.materiaux_fuselage(TEX); H2B = lambda p: Vector((A_ @ np.r_[np.asarray(p, float), 1])[:3])
f = os.path.join(T, "feux.json"); shutil.copyfile(f, os.path.join(PROJET, "feux.json")) if os.path.exists(f) else None      # lu par exporter_fus.py
f = os.path.join(T, "etiquettes.json"); PL = json.load(open(f)) if os.path.exists(f) else None

DENS = {}; A_OMBRER = []
for o in [x for x in bpy.data.objects if x.type == "MESH" and len(x.data.polygons)]:
    me = o.data; l = o["atlas"]; us = sorted({p.material_index for p in me.polygons}); noms = [me.materials[k].name for k in us]; o["finitions"] = "|".join(noms); n = len(me.polygons)
    if l == "E":                                                               # etiquette : place sur la planche commune
        nom = o["decor"]; x, y, w, h = PL["places"][nom]; c = PL["cote"]; d = me.uv_layers["DECOR"].data; uv = np.zeros(len(me.loops) * 2, np.float32); d.foreach_get("uv", uv); uv = np.clip(uv.reshape(-1, 2), 0, 1); uv = np.stack([(x + uv[:, 0] * w) / c, 1 - (y + (1 - uv[:, 1]) * h) / c], 1); me.uv_layers["UVMap"].data.foreach_set("uv", uv.astype(np.float32).ravel()); m = M["E"]
    elif l == "V":
        assert len(noms) == 1, (o.name, noms); m = M[noms[0]]
    else:
        m = M[l]
        if o.get("detail"):                                                      # grain fin : toutes les pieces d'une meme matiere detaillee ont la meme densite, sinon le grain change d'echelle
            k = JF.matiere_de(l, o["detail"]); d_ = DENS.setdefault(k, float(o.get("densite", 1.0))); assert abs(d_ - float(o.get("densite", 1.0))) < 1e-6, (o.name, "densite differente des autres pieces en", k); m = M.setdefault(k, msfs.detaille(m, k, o["detail"], TEX, SC["ppi_" + l] * d_, JF.JEUX[l]["cote"]))
    me.attributes.new("sorte", "INT", "FACE").data.foreach_set("value", np.full(n, 1 if l in JF.FILMS else 0, np.int32)); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set("material_index", [0] * n); me.update()
    for a in [a.name for a in me.uv_layers if a.name != "UVMap"]: me.uv_layers.remove(me.uv_layers[a])
    for a in [a.name for a in me.attributes if a.name in ("prim", "ilot")]: me.attributes.remove(me.attributes[a])
    msfs.couleur_blanche(me)
    if l in JF.RACCORD:                                                          # matiere repetee : UV de la piece en pouces -> tours du carreau
        q = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "matieres.json")))[JF.RACCORD[l]]["cote_mm"] / 25.4; u = np.empty(2 * len(me.loops), np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", u); me.uv_layers["UVMap"].data.foreach_set("uv", u / q); A_OMBRER.append(o)
for m in list(bpy.data.materials):
    if m.name not in {x.name for x in M.values()}: bpy.data.materials.remove(m)
import fermeture_karman
if "KARMAN_CARENAGE_NERVURE_G" in bpy.data.objects: fermeture_karman.ajoute()                              # paroi du carenage d'emplanture derriere le longeron, quand les ailes sont montees

if A_OMBRER: import ombre_sommets; ombre_sommets.pose(A_OMBRER)

# ------------------------------------------------------------------ scenario : un ouvrant apres l'autre
PAUSE = 15; SCENARIO, SUITE, t = [], {}, 0                     # (cle, debut, sens, longueur) ; tout le reste est au repos
for c, (nom, n) in AF.ANIMS.items():
    if not any(d["cle"] == c for d in AF.NOEUDS.values()) and not any(d["cle"] == c for d in AF.ETIRES.values()): continue
    SC.timeline_markers.new(nom, frame=t); L = [(t, AF.repos_image(c))]
    if c in AF.GOUV: L += [(t + n // 2, 0), (t + n // 2 + n, n), (t + 2 * n, n // 2)]; t += 2 * n + PAUSE
    else: L += [(t + n, n), (t + n + PAUSE, n), (t + 2 * n + PAUSE, 0)]; t += 2 * n + 2 * PAUSE
    SUITE[c] = L
FIN = t


def commande(c, i):
    """valeur de la commande c a l'image i du fichier maitre."""
    L = SUITE[c]; return AF.valeur(c, float(np.interp(i, [a for a, _ in L], [b for _, b in L])))


def cles(c): return sorted({a + k for (a, x), (b, y) in zip(SUITE[c], SUITE[c][1:]) for k in range(0, b - a + 1, 2 if c not in AF.GOUV else 5)} | {a for a, _ in SUITE[c]})


# ------------------------------------------------------------------ noeuds
art = bpy.data.collections.new("ARTICULATIONS"); SC.collection.children.link(art); VIDES = {}; Bm = lambda A: vers_blender(A) @ Matrix.Identity(4); X4 = np.eye(4); X4[:3, :3] = np.array(A_)[:3, :3] / IN; X4 = Matrix(X4.tolist())      # axes H exprimes dans Blender
locale = lambda n, v: X4.inverted() @ vers_blender(AF.local(n, v)) @ X4                   # repere des noeuds : axes de H (x gauche, y haut, z vers le nez)


def deplacement(n, v):
    """matrice locale Blender du vide n, exprimee dans le repere H (axes) de son pere : translations en metres."""
    A = AF.local(n, v); R = Matrix(A.tolist()); R.translation = Vector(A[:3, 3]) * IN; return R


for n, d in AF.NOEUDS.items():
    h = bpy.data.objects.new("AXE_" + n, None); h.empty_display_type = "ARROWS"; h.empty_display_size = .06; h.rotation_mode = "QUATERNION"; art.objects.link(h); VIDES[n] = h; racine = d["parent"] is None
    if not racine: h.parent = VIDES[d["parent"]]; h.matrix_parent_inverse = Matrix()
    der = None
    for i in cles(d["cle"]):
        L = deplacement(n, commande(d["cle"], i)); L = X4 @ L if racine else L; q = L.to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; der = q; h.location, h.rotation_quaternion = L.translation, q; h.keyframe_insert("location", frame=i); h.keyframe_insert("rotation_quaternion", frame=i)
SC.frame_set(0); bpy.context.view_layer.update(); REPOS = {n: h.matrix_world.copy() for n, h in VIDES.items()}
for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    g = o["os"]; n = AF.PORTEUR.get(g)
    if g in AF.ETIRES: continue
    if n: o.parent = VIDES[n]; o.matrix_parent_inverse = REPOS[n].inverted(); o.matrix_basis = Matrix()

# cables qui s'allongent : un squelette de deux os par groupe, un os a chaque bout
for g, d in AF.ETIRES.items():
    P = [o for o in bpy.data.objects if o.type == "MESH" and o["os"] == g]
    if not P: continue
    V = np.vstack([np.array([v.co for v in o.data.vertices]) for o in P]) / IN; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; u = AF.axe_etire(g); c = V.mean(0); s = (V - c) @ u; pA, pB = c + s.min() * u, c + s.max() * u; long_ = float(s.max() - s.min())
    arm = bpy.data.armatures.new("CABLE_" + g); rig = bpy.data.objects.new("CABLE_" + g, arm); art.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for k, p in (("A", pA), ("B", pB)): b = arm.edit_bones.new("%s_%s" % (g, k)); b.head = H2B(p); b.tail = H2B(p + 1.0 * u)
    bpy.ops.object.mode_set(mode="OBJECT")
    if d["parent"]: rig.parent = VIDES[d["parent"]]; rig.matrix_parent_inverse = REPOS[d["parent"]].inverted()
    for i in cles(d["cle"]):
        for k, B in zip("AB", AF.bouts(g, commande(d["cle"], i), pA, pB)):
            pb = rig.pose.bones["%s_%s" % (g, k)]; pb.rotation_mode = "QUATERNION"; R = pb.bone.matrix_local; L = R.inverted() @ vers_blender(B) @ R; pb.location, pb.rotation_quaternion = L.translation, L.to_quaternion(); pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
    for o in P:
        co = np.array([v.co for v in o.data.vertices]) / IN; w = np.clip((np.c_[co[:, 0], co[:, 2], -co[:, 1]] - pA) @ u / long_, 0, 1)
        for k, p in (("A", 1 - w), ("B", w)):
            G = o.vertex_groups.new(name="%s_%s" % (g, k))
            for j, x in enumerate(p): G.add([j], float(x), "REPLACE")
        md = o.modifiers.new("Squelette", "ARMATURE"); md.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
for a in bpy.data.actions:
    for c in courbes(a):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
if "gpu" in SUITE:                                                             # cable du groupe de parc : visible seulement quand sa trappe est ouverte a 70 % au moins
    vu = [commande("gpu", i) >= .7 for i in range(FIN + 1)]; bord = [0] + [i for i in range(1, FIN + 1) if vu[i] != vu[i - 1]]
    for o in [x for x in bpy.data.objects if x.type == "MESH" and x.name.startswith("GPU_CABLE")]:
        for i in bord:
            o.hide_viewport = o.hide_render = not vu[i]; o.keyframe_insert("hide_viewport", frame=i); o.keyframe_insert("hide_render", frame=i)
        for c in courbes(o.animation_data.action):
            for k in c.keyframe_points: k.interpolation = "CONSTANT"
SC.frame_start, SC.frame_end = 0, max(FIN, 1); SC.render.fps, SC.render.fps_base = 30, 1.0; SC.frame_set(0); bpy.context.view_layer.update()
ec = max([max(abs(x) for r in (o.matrix_world - Matrix()) for x in r) for o in bpy.data.objects if o.type == "MESH"]); print("ecart de repos le plus grand, tout ferme : %.2e m" % ec); assert ec < 2e-4
pire = (0.0, None)
for i in np.linspace(0, FIN, 24).astype(int):
    SC.frame_set(int(i)); bpy.context.view_layer.update(); e = {c: commande(c, i) for c in SUITE}; E = AF.etat(**e)
    for n, h in VIDES.items():
        if AF.PORTEUR.get(AF.NOEUDS[n]["groupe"]) != n: continue
        g = AF.NOEUDS[n]["groupe"]; A = vers_blender(E[g]) @ REPOS[n]; d = max((h.matrix_world.translation - A.translation).length, max(abs(x) for r in (h.matrix_world.to_3x3() - A.to_3x3()) for x in r) * .5)
        if d > pire[0]: pire = (d, n, int(i))
print("ecart de pose le plus grand :", pire, "; %d noeuds, %d cables, %d images" % (len(VIDES), len(AF.ETIRES), FIN)); SC.frame_set(0)
PR.installe((-6.5, 4.6, 1.5), (0, 5.2, -.1), 32, (0, 5.0, 0), 3.4); PR.enregistre(os.path.join(PROJET, "TBM960_FUSELAGE.blend"))
