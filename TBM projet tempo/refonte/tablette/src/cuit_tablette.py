# -*- coding: utf-8 -*-
"""Deplie le niveau 0 de la tablette et cuit sa planche depuis les pieces entieres du fichier de l'utilisateur (relief, matieres, ombre).
blender --background --python cuit_tablette.py -- <dossier travail> [taille=4096] [etapes=du] [ech=64]      d : deplie (uv_tablette.npz), u : cuit (tab_*.npy)
Lit travail/a_cuire.pkl, ecrit par fabrique_tablette.py. La planche garde en haut une rangee de cases de couleur pour les niveaux 1 a 3."""
import sys, os, math, pickle, time
sys.dont_write_bytecode = True
import bpy, bmesh
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; T = A[0]; O = dict(x.split("=", 1) for x in A[1:]); TA = int(O.get("taille", 4096)); ET = O.get("etapes", "du"); ECH = int(O.get("ech", 64)); T0 = time.time()
Z = pickle.load(open(os.path.join(T, "a_cuire.pkl"), "rb")); PAL = Z["pal"]; NOMS = list(PAL); TX, CP, RANG = Z["planche"]; N3 = ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"); GROUPE = {"T": "TAB_CORPS", "G": "TAB_GRIFFES"}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
SC = bpy.context.scene; SC.render.engine = "CYCLES"; SC.world = SC.world or bpy.data.worlds.new("m"); CENTRE = Z["axes"][1]
pr = bpy.context.preferences.addons["cycles"].preferences
try:
    pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print("carte graphique indisponible", e)


def matiere(nom):
    m = bpy.data.materials.get(nom)
    if m: return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); (c, me, ru) = PAL[nom]; so = nt.nodes.new("ShaderNodeOutputMaterial"); so.name = "SORTIE"; em = nt.nodes.new("ShaderNodeEmission"); em.name = "EM"; bs = nt.nodes.new("ShaderNodeBsdfDiffuse"); bs.name = "BS"; im = nt.nodes.new("ShaderNodeTexImage"); im.name = "CIBLE"; nt.nodes.active = im
    m["coul"] = list(c); m["rm"] = [ru, me, 0.0]; m["id"] = NOMS.index(nom); return m


def maillage(nom, X, F, M, N=None, angle=61.0):
    me = bpy.data.meshes.new(nom); me.from_pydata((np.asarray(X) - CENTRE).tolist(), [], [list(f) for f in F]); u = list(dict.fromkeys(M))
    for m in u: me.materials.append(matiere(m))
    me.polygons.foreach_set("material_index", [u.index(m) for m in M]); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    if N is not None: me.normals_split_custom_set(np.asarray(N, float).reshape(-1, 3).tolist())
    else: me.set_sharp_from_angle(angle=math.radians(angle))
    o = bpy.data.objects.new(nom, me); SC.collection.objects.link(o); return o


def basse():
    """un maillage par noeud, triangles dans l'ordre du modele ; sommets reunis par piece pour que le depliage voie les surfaces"""
    R = {}
    for n in N3:
        V, N, U, o = Z["basse"][n]; k = np.c_[np.repeat(o, 3), np.round(V.reshape(-1, 3) / 1e-6)].astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1, 3); uv = U[:, 0] * [TX, TX]; ma = [NOMS[int(a)] for a in uv[:, 0] // CP]
        b = maillage("BAS_" + n, V.reshape(-1, 3)[i], inv, ma, N); assert len(b.data.polygons) == len(V), (n, len(V), len(b.data.polygons)); b["noeud"] = n; at = b.data.attributes.new("piece", "INT", "FACE"); at.data.foreach_set("value", np.asarray(o, np.int32)); R[n] = b
    return R


def deplie(B):
    """coutures aux aretes vives, ilots poses a plat, premier rangement ; range_uv.py fait ensuite, hors de Blender, le rangement serre et les densites"""
    for o in bpy.data.objects: o.select_set(False)
    for o in B.values():
        o.data.uv_layers.new(name="UVMap"); o.select_set(True)
    bpy.context.view_layer.objects.active = B["TAB_CORPS"]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(float(O.get("angle", 64))), margin_method="FRACTION", island_margin=.001, area_weight=.4, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True, merge_overlap=False, margin_method="FRACTION", margin=3.0 / TX, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT"); s = 1 - RANG / TX; aire3 = aireu = 0.0; S = {}
    for n, o in B.items():
        me = o.data; uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(float) * s; me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel()); q = uv.reshape(-1, 3, 2); V = Z["basse"][n][0]
        aire3 += np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1).sum() / 2; aireu += np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() / 2; S[n + "_V"] = V; S[n + "_U"] = np.stack([q[..., 0], 1 - q[..., 1]], -1)
        a3 = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; a2 = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])) / 2; ou = a3 > 1e-8; print("  %-12s %5d triangles, %.2f px/mm (mediane)" % (n, len(V), np.median(np.sqrt(a2[ou] / a3[ou])) * TX / 1000)); assert uv.min() > -1e-4 and uv.max() < 1 + 1e-4, (n, uv.min(0), uv.max(0))
    np.savez(os.path.join(T, "uv_tablette.npz"), **S); print("depliage : planche remplie a %.0f %%, %.2f px/mm en %d ; %.0f s" % (100 * aireu, math.sqrt(aireu / aire3) * TX / 1000, TX, time.time() - T0), flush=True)


def relit(B):
    U = np.load(os.path.join(T, "uv_tablette.npz"))
    for n, o in B.items():
        assert np.abs(U[n + "_V"] - Z["basse"][n][0]).max() < 3e-6; u = U[n + "_U"].reshape(-1, 2); l = o.data.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.c_[u[:, 0], 1 - u[:, 1]].astype(np.float32).ravel())


def image(nom, taille, couleur=(0, 0, 0, 1), flottant=False, srgb=False):
    im = bpy.data.images.new(nom, taille, taille, alpha=False, float_buffer=flottant); im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; im.generated_color = couleur; return im


def branche(quoi, im):
    for m in bpy.data.materials:
        if not m.use_nodes or "id" not in m: continue
        nt = m.node_tree; nt.nodes["CIBLE"].image = im; nt.nodes.active = nt.nodes["CIBLE"]; s = nt.nodes["SORTIE"].inputs[0]
        for l in list(s.links): nt.links.remove(l)
        if quoi in ("coul", "rm", "id", "pos"):
            e = nt.nodes["EM"].inputs[0]
            for l in list(e.links): nt.links.remove(l)
            if quoi == "pos":
                g = nt.nodes.get("GEO") or nt.nodes.new("ShaderNodeNewGeometry"); g.name = "GEO"; nt.links.new(g.outputs["Position"], e)
            else: v = m[quoi]; e.default_value = (*list(v), 1) if quoi != "id" else ((v + 1) / 255.0,) * 3 + (1,)
            nt.links.new(nt.nodes["EM"].outputs[0], s)
        else: nt.links.new(nt.nodes["BS"].outputs[0], s)


def cuit(quoi, im, bas, hauts, ech=1, typ="EMIT", marge=0):
    branche(quoi, im)
    for o in bpy.data.objects: o.select_set(False)
    for o in hauts: o.select_set(True); o.hide_render = False
    bas.select_set(True); bas.hide_render = False; bpy.context.view_layer.objects.active = bas; SC.cycles.samples = ech; b = SC.render.bake; b.use_clear = False; b.margin = marge; b.use_selected_to_active = bool(hauts); b.use_cage = False; b.cage_extrusion = float(O.get("cage", .0013)); b.max_ray_distance = float(O.get("rayon", .0028)); b.target = "IMAGE_TEXTURES"
    if typ == "NORMAL": b.normal_space = "TANGENT"; b.normal_r, b.normal_g, b.normal_b = "POS_X", "NEG_Y", "POS_Z"
    bpy.ops.object.bake(type=typ)


def sauve(im):
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]; np.save(os.path.join(T, im.name + ".npy"), a.astype(np.float32) if im.is_float else np.round(a * 255).astype(np.uint8)); print("  %s %s  %.0f s" % (im.name, im.size[:], time.time() - T0), flush=True); bpy.data.images.remove(im)


B = basse(); print({n: len(o.data.polygons) for n, o in B.items()}, "%.0f s" % (time.time() - T0), flush=True)
if "d" in ET: deplie(B)
else: relit(B)
if "u" in ET:
    H = {n: [] for n in N3}
    for k, g, X, F, M in Z["haute"]: o = maillage("HAUT_" + k, X, F, M); H[GROUPE.get(g, "TAB_SUPPORT")].append(o)
    for n in N3:                                                 # un seul objet par groupe : la cuisson lance chaque rayon contre chaque objet
        for o in bpy.data.objects: o.select_set(False)
        for o in H[n]: o.select_set(True)
        o = H[n][0]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); H[n] = [o]; o.name = "HAUTE_" + n; m = o.modifiers.new("p", "WEIGHTED_NORMAL"); m.mode = "FACE_AREA"; m.weight = 100; m.keep_sharp = True; bpy.ops.object.modifier_apply(modifier="p")      # une grande face plane garde sa normale jusqu'au bord ; le conge porte tout le degrade
    print("pieces hautes reunies", {n: len(o[0].data.polygons) for n, o in H.items()}, "%.0f s" % (time.time() - T0), flush=True)
    def montre(L):                                               # chaque groupe mobile est cuit seul
        for o in bpy.data.objects: o.hide_render = True
        for o in L: o.hide_render = False
    # chaque sorte de carte : d'abord la maille legere sur elle-meme (repli la ou aucun rayon ne touche), puis les pieces entieres
    for quoi, im in (("coul", image("tab_coul", TA, srgb=True)), ("rm", image("tab_rm", TA)), ("id", image("tab_id", TA))):
        for n, o in B.items(): montre([o]); cuit(quoi, im, o, []); montre([o] + H[n]); cuit(quoi, im, o, H[n])
        sauve(im)
    im = image("tab_norm", TA, (.5, .5, 1, 1), flottant=True)
    for n, o in B.items(): montre([o] + H[n]); cuit("bs", im, o, H[n], typ="NORMAL")
    sauve(im); im = image("tab_ao", TA // 2, (1, 1, 1, 1)); SC.world.light_settings.distance = .035
    for n, o in B.items(): montre([o]); cuit("bs", im, o, [], ech=ECH, typ="AO"); montre(H[n] + [o]); o.hide_render = True; cuit("bs", im, o, H[n], ech=ECH, typ="AO")
    sauve(im); im = image("tab_pos", TA // 2, (-9, -9, -9, 1), flottant=True)
    for n, o in B.items(): montre([o]); cuit("pos", im, o, [])
    sauve(im)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(T, "tablette_cuite.blend"), compress=True); print("cuisson de la tablette finie en %.0f s" % (time.time() - T0))
