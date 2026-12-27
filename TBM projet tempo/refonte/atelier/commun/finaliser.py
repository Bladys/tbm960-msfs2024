# -*- coding: utf-8 -*-
"""Fichier maitre d'une famille : materiaux MSFS 2024, noeuds articules et animes, cables a deux os ou plus, les deux cotes de l'avion si la famille en a deux (FA.COTES).
blender --background --python finaliser.py -- <dossier de travail> <dossier du projet>

Ligne de temps : chaque commande va au bout puis revient, l'une apres l'autre (reperes poses). Image 0 : tout est au repos. FA.FICHIER : nom du fichier obtenu."""
import sys, os, json, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, file_attente, famille as FA
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import msfs, presentation as PR, articulation as AF, mouvement as K, miroir as MI
from exportation import vers_blender, IN, A_
from squelette import courbes

A = sys.argv[sys.argv.index("--") + 1:]; T, PROJET = A[0], A[1]; msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(T, "ens1.blend")); SC = bpy.context.scene; TEX = os.path.join(PROJET, "texture"); M = msfs.materiaux_famille(TEX, FA); COTES = tuple(getattr(FA, "COTES", ("",)))
f = os.path.join(T, "feux.json"); shutil.copyfile(f, os.path.join(PROJET, "feux_%s.json" % FA.NOM)) if os.path.exists(f) else None; f = os.path.join(T, "etiquettes.json"); PL = json.load(open(f)) if os.path.exists(f) else None
H = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]] / IN; COLL = bpy.data.collections[FA.COLLECTION]

# ------------------------------------------------------------------ une matiere par glace ou par lampe : une piece qui en porte plusieurs se partage, la deuxieme prend le nom de sa matiere
def garde(me, k):
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != k], context="FACES"); b.to_mesh(me); b.free()


for o in [x for x in bpy.data.objects if x.type == "MESH" and x.get("atlas") in ("V", "L") and len(x.data.polygons)]:
    us = sorted({p.material_index for p in o.data.polygons})
    for k in us[1:]:
        d = o.copy(); d.data = o.data.copy(); COLL.objects.link(d); d.name = "%s_%s" % (o.name, o.data.materials[k].name.split("_")[-1].upper()); garde(d.data, k); print("partage :", o.name, "->", d.name)
    if len(us) > 1: garde(o.data, us[0])

# ------------------------------------------------------------------ les deux cotes
if len(COTES) == 2:
    pire = 0
    for o in [x for x in bpy.data.objects if x.type == "MESH" and len(x.data.polygons)]:
        c = o.get("cote", "")
        if c != "g":                                                             # piece de l'aile droite : copie retournee
            d = o.copy(); d.data = o.data.copy(); COLL.objects.link(d); d.name = o.name + "_D"; d["cote"] = "d"; pire = max(pire, MI.maillage(d.data, o["atlas"] == "E"))
        if c == "d": bpy.data.objects.remove(o)
        else: o.name += "_G"; o["cote"] = "g"
    print("deux ailes ; part des normales a l'envers apres la symetrie : %.4f" % pire); assert pire < .02
for o in [x for x in bpy.data.objects if x.type == "MESH" and len(x.data.polygons)]:
    me = o.data; l = o["atlas"]; us = sorted({p.material_index for p in me.polygons}); noms = [me.materials[k].name for k in us]; o["finitions"] = "|".join(noms); n = len(me.polygons)
    if l == "E":
        x, y, w, h = PL["places"][o["decor"]]; c = PL["cote"]; d = me.uv_layers["DECOR"].data; uv = np.zeros(len(me.loops) * 2, np.float32); d.foreach_get("uv", uv); uv = np.clip(uv.reshape(-1, 2), 0, 1); uv = np.stack([(x + uv[:, 0] * w) / c, 1 - (y + (1 - uv[:, 1]) * h) / c], 1); (me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")).data.foreach_set("uv", uv.astype(np.float32).ravel()); m = M["E"]
    elif l in "VL": assert len(noms) == 1, (o.name, noms); m = M.get(noms[0]) or M[l]
    else: m = M[l]
    me.attributes.new("sorte", "INT", "FACE").data.foreach_set("value", np.full(n, 1 if l in "EHN" else 0, np.int32)); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set("material_index", [0] * n); me.update()
    for a in [a.name for a in me.uv_layers if a.name != "UVMap"]: me.uv_layers.remove(me.uv_layers[a])
    for a in [a.name for a in me.attributes if a.name in ("prim", "ilot")]: me.attributes.remove(me.attributes[a])
    msfs.couleur_blanche(me)
for m in list(bpy.data.materials):
    if m.name not in {x.name for x in M.values()}: bpy.data.materials.remove(m)

# ------------------------------------------------------------------ scenario : une commande apres l'autre
PAUSE = 15; SUITE, t = {}, 0; UTILES = {d["cle"] for d in AF.NOEUDS.values()} | {d["cle"] for d in AF.ETIRES.values()} | {c["cle"] for c in K.CHAINES.values()}
for c, (nom, n) in AF.ANIMS.items():
    if c not in UTILES: continue
    SC.timeline_markers.new(nom, frame=t); L = [(t, AF.repos_image(c))]
    if c in AF.GOUV: L += [(t + n // 2, 0), (t + n // 2 + n, n), (t + 2 * n, n // 2)]; t += 2 * n + PAUSE
    else: L += [(t + n, n), (t + n + PAUSE, n), (t + 2 * n + PAUSE, 0)]; t += 2 * n + 2 * PAUSE
    SUITE[c] = L
FIN = t; commande = lambda c, i: AF.valeur(c, float(np.interp(i, [a for a, _ in SUITE[c]], [b for _, b in SUITE[c]])))
def cles(c): return sorted({a + k for (a, x), (b, y) in zip(SUITE[c], SUITE[c][1:]) for k in range(0, b - a + 1, 2)} | {a for a, _ in SUITE[c]})


art = bpy.data.collections.new("ARTICULATIONS"); SC.collection.children.link(art); VIDES = {}; X4 = np.eye(4); X4[:3, :3] = np.array(A_)[:3, :3] / IN; X4 = Matrix(X4.tolist()); H2B = lambda p: Vector((A_ @ np.r_[np.asarray(p, float), 1])[:3]); sens = lambda c, B: MI.matrice(B) if c == "d" else np.asarray(B, float)


def deplacement(n, v, c):
    B = sens(c, AF.local(n, v)); R = Matrix(B.tolist()); R.translation = Vector(B[:3, 3]) * IN; return R


for c_ in COTES:
    for n, d in AF.NOEUDS.items():
        h = bpy.data.objects.new("AXE_%s%s" % (n, "_" + c_.upper() if c_ else ""), None); h.empty_display_type = "ARROWS"; h.empty_display_size = .06; h.rotation_mode = "QUATERNION"; art.objects.link(h); VIDES[c_, n] = h; racine = d["parent"] is None
        if not racine: h.parent = VIDES[c_, d["parent"]]; h.matrix_parent_inverse = Matrix()
        der = None
        for i in cles(d["cle"]):
            v = commande(d["cle"], i); v = AF.oppose(d["cle"], v) if c_ == "d" else v; L = deplacement(n, v, c_); L = X4 @ L if racine else L; q = L.to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; der = q; h.location, h.rotation_quaternion = L.translation, q; h.keyframe_insert("location", frame=i); h.keyframe_insert("rotation_quaternion", frame=i)
SC.frame_set(0); bpy.context.view_layer.update(); REPOS = {n: h.matrix_world.copy() for n, h in VIDES.items()}


def squelette(nom, pere, os_, cle, c_):
    """armature : os_ = [(nom, tete, bout)] en H ; poses(v) -> matrices absolues (par rapport au repos) de chaque os."""
    arm = bpy.data.armatures.new(nom); rig = bpy.data.objects.new(nom, arm); art.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for k, a, b in os_: e = arm.edit_bones.new(k); e.head, e.tail = H2B(a), H2B(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    if pere: rig.parent = VIDES[c_, pere]; rig.matrix_parent_inverse = REPOS[c_, pere].inverted()
    return rig


def pose_os(rig, noms, cle, poses, c_):
    for i in cles(cle):
        v = commande(cle, i); v = AF.oppose(cle, v) if c_ == "d" else v
        for k, B in zip(noms, poses(v)):
            pb = rig.pose.bones[k]; pb.rotation_mode = "QUATERNION"; R = pb.bone.matrix_local; L = R.inverted() @ vers_blender(sens(c_, B)) @ R; q = L.to_quaternion(); q = -q if i and pb.rotation_quaternion.dot(q) < 0 else q; pb.location, pb.rotation_quaternion = L.translation, q; pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)


def lie(P, rig, noms, poids):
    for o in P:
        W = poids(H(np.array([v.co for v in o.data.vertices])))
        for j, k in enumerate(noms):
            G = o.vertex_groups.new(name=k)
            for i in np.nonzero(W[:, j] > 1e-4)[0]: G.add([int(i)], float(W[i, j]), "REPLACE")
        md = o.modifiers.new("Squelette", "ARMATURE"); md.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()


for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    g = o["os"]; c_ = o["cote"] if len(COTES) == 2 else ""
    if g in AF.ETIRES or g in K.CHAINES: continue
    n = AF.PORTEUR.get(g)
    if n: o.parent = VIDES[c_, n]; o.matrix_parent_inverse = REPOS[c_, n].inverted(); o.matrix_basis = Matrix()
for c_ in COTES:
    s_ = np.array([-1.0, 1, 1]) if c_ == "d" else np.ones(3); suf = "_" + c_.upper() if c_ else ""; du = lambda g: [o for o in bpy.data.objects if o.type == "MESH" and o["os"] == g and (len(COTES) < 2 or o["cote"] == c_)]
    for g, d in AF.ETIRES.items():
        P = du(g)
        if not P: continue
        V = np.vstack([H(np.array([v.co for v in o.data.vertices])) for o in P]) * s_; u = AF.axe_etire(g); m0 = V.mean(0); s = (V - m0) @ u; pA, pB = m0 + s.min() * u, m0 + s.max() * u; long_ = float(s.max() - s.min()); noms = ["%s_%s" % (g, k) for k in "AB"]
        rig = squelette("CABLE_" + g + suf, d["parent"], [(noms[0], pA * s_, (pA + u) * s_), (noms[1], pB * s_, (pB + u) * s_)], d["cle"], c_); pose_os(rig, noms, d["cle"], lambda v: AF.bouts(g, v, pA, pB), c_)
        def w2(Q): t_ = np.clip((Q * s_ - pA) @ u / long_, 0, 1); return np.stack([1 - t_, t_], 1)
        lie(P, rig, noms, w2)
    for g, ch in K.CHAINES.items():
        P = du(g)
        if not P: continue
        R0 = np.asarray(ch["repos"], float); noms = ["%s_%02d" % (g, k) for k in range(len(R0))]; O = R0[:, :3, 3]; bout = np.vstack([O[1:], [2 * O[-1] - O[-2]]]); inv = np.linalg.inv(R0)
        rig = squelette("CHAINE_" + g + suf, AF.PORTEUR.get(ch["parent"]) if ch.get("parent") else None, [(k, a * s_, (a + .6 * (b - a)) * s_) for k, a, b in zip(noms, O, bout)], ch["cle"], c_); pose_os(rig, noms, ch["cle"], lambda v: np.asarray(ch["poses"](v), float) @ inv, c_); lie(P, rig, noms, lambda Q: K.poids(g, Q * s_))
for a in bpy.data.actions:
    for c in courbes(a):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
CACHES = getattr(FA, "CACHES", {})
if CACHES:                                                                      # pieces cachees selon l'etat
    E_ = [{**K.CLES, **{c: commande(c, i) for c in SUITE}} for i in range(FIN + 1)]
    for deb, fn in CACHES.items():
        cache = [bool(fn(e)) for e in E_]; bord = [0] + [i for i in range(1, FIN + 1) if cache[i] != cache[i - 1]]
        for o in [x for x in bpy.data.objects if x.type == "MESH" and x["os"] == deb]:
            for i in bord: o.hide_viewport = o.hide_render = cache[i]; o.keyframe_insert("hide_viewport", frame=i); o.keyframe_insert("hide_render", frame=i)
            for c in courbes(o.animation_data.action):
                for k in c.keyframe_points: k.interpolation = "CONSTANT"
SC.frame_start, SC.frame_end = 0, max(FIN, 1); SC.render.fps, SC.render.fps_base = 30, 1.0; SC.frame_set(0); bpy.context.view_layer.update()
ec = max([max(abs(x) for r in (o.matrix_world - Matrix()) for x in r) for o in bpy.data.objects if o.type == "MESH"]); print("ecart de repos le plus grand : %.2e m" % ec); assert ec < 2e-4
pire = (0.0, None)
for i in np.linspace(0, FIN, 24).astype(int):
    SC.frame_set(int(i)); bpy.context.view_layer.update()
    for c_ in COTES:
        E = AF.etat(**{c: AF.oppose(c, commande(c, i)) if c_ == "d" else commande(c, i) for c in SUITE})
        for (c2, n), h in VIDES.items():
            if c2 != c_ or AF.PORTEUR.get(AF.NOEUDS[n]["groupe"]) != n: continue
            B = vers_blender(sens(c_, E[AF.NOEUDS[n]["groupe"]])) @ REPOS[c_, n]; d = max((h.matrix_world.translation - B.translation).length, max(abs(x) for r in (h.matrix_world.to_3x3() - B.to_3x3()) for x in r) * .5)
            if d > pire[0]: pire = (d, c_, n, int(i))
print("ecart de pose le plus grand :", pire, "; %d noeuds, %d cables, %d chaines, %d images" % (len(VIDES), len(AF.ETIRES), len(K.CHAINES), FIN)); SC.frame_set(0)
v = getattr(FA, "CAMERA", ((-2.5, 2.2, 1.2), (0, .8, .7), 35, (0, .8, .6), 1.6)); PR.installe(*v); PR.enregistre(os.path.join(PROJET, getattr(FA, "FICHIER", FA.COLLECTION + ".blend")))
