# -*- coding: utf-8 -*-
"""Cuit les textures du moteur (M), de l'entourage (N), de l'interieur (I) et de l'exterieur (K) du capot, depuis moteur1.blend.
blender --background --python cuire_moteur.py -- <dossier de travail> [lettres] [passes, par exemple COULEUR,AO]        ATLAS=1024 pour un essai rapide ; SEULS=PIECE1,PIECE2 : ne cuit que ces pieces, le reste de la planche reste vide

Chaque passe est cuite d'un seul tenant (Blender compte deux secondes par objet et par passe) :
  - couleur, orm (rugosite, metal), normale (DirectX) : les pieces sont ecartees de trois metres les unes des autres, car les noeuds d'arete et de crasse ne doivent voir que la piece elle-meme ;
  - ciel (part de la lumiere d'un ciel blanc uniforme qui arrive sur la surface, quatre rebonds compris, chaque piece renvoyant sa couleur), contact (0,35 pouce : crasse au pied des colliers), dedans (part du ciel bouchee par le dos d'une surface : pixel enfoui dans une autre piece) : pieces en place, PORTES OUVERTES et barres accrochees, avec tout ce qui les entoure ;
  - position (x, station, y, en pouces, au repos) et finition (numero de matiere) : pour la livree du capot, les traces de chaleur et les reglages par matiere.
Aucun debord autour des ilots : ils se touchent presque ; peindre_moteur.py comble les vides avec le pixel cuit le plus proche. Les faces que personne ne voit ont leurs UV reduites a un point et ne coutent rien ; un ilot partage par des vis identiques n'est cuit qu'une fois."""
import sys, os, time, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix
import matieres_moteur as MM, articulations as AR, faces_moteur as FM

IN = .0254; ARGS = sys.argv[sys.argv.index("--") + 1:]; D = ARGS[0]; LETTRES = ARGS[1] if len(ARGS) > 1 else "MNIK"; PASSES = ARGS[2].split(",") if len(ARGS) > 2 else None; T0 = time.time()
TA = int(os.environ.get("ATLAS", "4096")); q = max(1, 4096 // TA); SEULS = tuple(x for x in os.environ.get("SEULS", "").split(",") if x)
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "moteur1.blend"))
SC = bpy.context.scene; NOMS = dict(M="moteur", N="entourage", I="capot_int", K="capot"); ART = AR.liste(SC["portes"])
# passe : (suffixe du fichier, genre d'image, rayons par pixel, part de la taille pour M, N, I, portee en pouces)
TOUTES = dict(COULEUR=("couleur", "srgb", 24, 1, 0), ORM=("orm", "lin", 24, 2, 0), NORMALE=("normale", "lin", 40, 1, 0), CIEL=("ciel", "lin", 192, 2, 0), CONTACT=("contact", "lin", 24, 1, .35), DEDANS=("dedans", "lin", 12, 1, 0), POSITION=("position", "flottant", 1, 2, 0), FINITION=("finition", "lin", 1, 2, 0))
ECLATEES = ("COULEUR", "ORM", "NORMALE")


def gpu():
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            pr.compute_device_type = t; pr.get_devices()
            if any(d.type == t for d in pr.devices):
                break
        except Exception:
            pass
    for d in pr.devices:
        d.use = d.type != "CPU"
    SC.cycles.device = "GPU" if any(d.type != "CPU" for d in pr.devices) else "CPU"


SC.render.engine = "CYCLES"; gpu()
if SC.world is None:
    SC.world = bpy.data.worlds.new("monde")
SC.world.use_nodes = True; w = SC.world.node_tree; w.nodes.clear(); FOND = w.nodes.new("ShaderNodeBackground"); w.links.new(FOND.outputs[0], w.nodes.new("ShaderNodeOutputWorld").inputs[0]); FOND.inputs[0].default_value = (1, 1, 1, 1); FOND.inputs[1].default_value = 0      # noir, sauf pour la passe ciel
for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(o)
ORDRE = MM.pose_matieres(D); open(os.path.join(D, "finitions_ordre.txt"), "w", encoding="utf-8").write("\n".join(ORDRE))
PIECES = [o for o in bpy.data.objects if o.type == "MESH" and "groupe" in o and len(o.data.polygons)]
for o in PIECES:
    MM.repos(o.data)
bpy.context.view_layer.update()


def image(nom, taille, genre):
    im = bpy.data.images.new(nom, taille, taille, alpha=False, float_buffer=genre == "flottant"); im.colorspace_settings.name = "sRGB" if genre == "srgb" else "Non-Color"
    im.generated_color = (.5, .5, 1, 1) if "normale" in nom else (1, 1, 1, 1) if nom.endswith(("ciel", "contact")) else (0, 0, 0, 1); return im


def coins(objs):
    """UV et normale de tous les coins, dans l'ordre des objets : temoin que la reunion des objets n'a rien change."""
    r = []
    for o in objs:
        m = o.data; u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers["UVMap"].data.foreach_get("uv", u); n = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get("vector", n); r.append(np.c_[np.round(u.reshape(-1, 2) * 65536), np.round(n.reshape(-1, 3), 2) + 0.0])
    return np.vstack(r)


def reunit(objs, nom, eclate):
    """Copie des pieces en un seul objet : ecartees de trois metres (eclate), ou en place portes ouvertes. Un ilot partage n'est garde qu'une fois : les UV de ses copies sortent de l'image."""
    L = []
    for i, o in enumerate(objs):
        c = o.copy(); c.data = o.data.copy(); SC.collection.objects.link(c); me = c.data; d = FM.lit(c, "double", 0) > 0
        if d.any():
            n = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", n); u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", u); u = u.reshape(-1, 2); u[np.repeat(d, n)] -= 9; me.uv_layers["UVMap"].data.foreach_set("uv", u.ravel())
        c.parent = None; c.hide_set(False); c.matrix_world = Matrix.Translation((3.0 * (i % 5 - 2), 3.0 * (i // 5 % 5 - 2), 3.0 * (i // 25))) if eclate else Matrix(FM.pose(o, ART, AR.IMAGES).tolist()); L.append(c)
    avant = coins(L) if eclate else None
    for o in bpy.data.objects:
        o.select_set(False)
    for c in L:
        c.select_set(True)
    a = bpy.data.objects.new(nom, bpy.data.meshes.new(nom)); SC.collection.objects.link(a); a.select_set(True); bpy.context.view_layer.objects.active = a; bpy.context.view_layer.update(); bpy.ops.object.join(); me = a.data; me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    if eclate:
        apres = coins([a]); assert apres.shape == avant.shape, "la reunion a perdu des coins"; faux = lambda x, y: float((np.abs(x - y).max(1) > .03).mean()); tri = lambda r: r[np.lexsort(r.T[::-1])]      # coin a coin ; a defaut (objets reunis dans un autre ordre), tries, mais une normale a cheval sur un arrondi change alors de rang
        ec = faux(apres, avant); ec = ec if ec < 1e-3 else min(ec, faux(tri(apres), tri(avant))); assert ec < 1e-3, "la reunion a change les normales ou les UV : %.4f des coins" % ec
    return a


def cuit(o, im, mode, ech, portee):
    t = time.time()
    for m in {s.material for s in o.material_slots if s.material}:
        nt = m.node_tree; nt.nodes["CIBLE"].image = im; nt.nodes.active = nt.nodes["CIBLE"]
    for m in bpy.data.materials:
        if not m.node_tree or "SORTIE" not in m.node_tree.nodes:
            continue
        nt = m.node_tree
        for l in list(nt.nodes["SORTIE"].inputs[0].links):
            nt.links.remove(l)
        if mode in ("COULEUR", "ORM", "POSITION", "FINITION"):
            nt.links.new(nt.nodes[mode].outputs[0], nt.nodes["EMISSION"].inputs[0]); nt.links.new(nt.nodes["EMISSION"].outputs[0], nt.nodes["SORTIE"].inputs[0])
        elif mode == "CIEL":                                 # chaque matiere renvoie sa couleur, metal compris
            if "CIEL" not in nt.nodes:
                d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.name = "CIEL"; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[0].default_value = .05; nt.links.new(nt.nodes["COULEUR"].outputs[0], x.inputs[6]); x.inputs[7].default_value = (1, 1, 1, 1); nt.links.new(x.outputs[2], d.inputs[0])
            nt.links.new(nt.nodes["CIEL"].outputs[0], nt.nodes["SORTIE"].inputs[0])
        else:
            nt.links.new(nt.nodes["BOUCHE" if mode == "DEDANS" else "PBR"].outputs[0], nt.nodes["SORTIE"].inputs[0])
    for x in bpy.data.objects:
        x.select_set(False)
    o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; C = SC.cycles; C.samples = max(1, ech); C.use_denoising = False; C.use_adaptive_sampling = False; C.max_bounces = C.diffuse_bounces = 4 if mode == "CIEL" else 1; FOND.inputs[1].default_value = mode == "CIEL"; C.glossy_bounces = C.transmission_bounces = C.volume_bounces = 0; SC.world.light_settings.distance = max(portee, .01) * IN
    b = SC.render.bake; b.use_clear = False; b.margin = 0; b.margin_type = "EXTEND"; b.use_selected_to_active = False; b.target = "IMAGE_TEXTURES"; b.use_pass_direct = mode == "CIEL"; b.use_pass_indirect = True; b.use_pass_color = False
    if mode == "NORMALE":
        b.normal_space = "TANGENT"; b.normal_r, b.normal_g, b.normal_b = "POS_X", "NEG_Y", "POS_Z"       # convention DirectX de MSFS
    bpy.ops.object.bake(type={"NORMALE": "NORMAL", "CONTACT": "AO", "CIEL": "DIFFUSE", "DEDANS": "DIFFUSE"}.get(mode, "EMIT")); print("  cuit %-8s %-20s %4d px, %3d rayons  %.0f s (total %.0f s)" % (mode, im.name, im.size[0], ech, time.time() - t, time.time() - T0), flush=True)


def sauve(im):
    if im.is_float:
        a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); np.save(os.path.join(D, im.name + ".npy"), (a.reshape(im.size[1], im.size[0], 4)[..., :3] * 200 - 100).astype(np.float32))
    else:
        im.filepath_raw = os.path.join(D, im.name + ".png"); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)


for o in PIECES:                                             # tout le compartiment, portes ouvertes ; la grille, percee, n'arrete pas la lumiere
    o.hide_render = o["atlas"] == "G"
    if o.get("os") in ART:
        o.matrix_world = Matrix(FM.pose(o, ART, AR.IMAGES).tolist())
for L in LETTRES:
    n = NOMS[L]; objs = [o for o in PIECES if o["atlas"] == L]; seuls = [o for o in objs if o.name.startswith(SEULS)] if SEULS else objs
    if SEULS:
        print("  essai :", [o.name for o in seuls], flush=True)
    if not seuls:
        continue
    for eclate in (True, False):
        P = [m for m in TOUTES if (m in ECLATEES) == eclate and (not PASSES or m in PASSES)]
        if not P:
            continue
        t = time.time(); a = reunit(seuls, "CUISSON_" + L, eclate); print("  %s : %d pieces en un objet, %s, %d faces, %.0f s" % (n, len(seuls), "ecartees" if eclate else "en place, portes ouvertes", len(a.data.polygons), time.time() - t), flush=True); cache = {o: o.hide_render for o in PIECES}
        for o in PIECES:
            o.hide_render = True if eclate else cache[o] or o in seuls
        for mode in P:
            suf, genre, ech, part, portee = TOUTES[mode]; im = image(n + "_" + suf, TA if L == "K" and mode != "CIEL" else TA // part, genre); cuit(a, im, mode, max(1, ech // (q if mode not in ("CIEL", "DEDANS") else 1)), portee); sauve(im)
        for o, h in cache.items():
            o.hide_render = h
        me = a.data; bpy.data.objects.remove(a); bpy.data.meshes.remove(me)
print("cuisson finie en %.0f s" % (time.time() - T0))
