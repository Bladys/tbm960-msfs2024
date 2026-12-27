# -*- coding: utf-8 -*-
"""coin_porte.py (Blender) -- ancien|neuf [ech=40] [w=1440] [coin] : la vue de la photo du joueur (cale_coin.json), une lampe a l'oeil ; et qui est touche sous chaque point note sur la photo.
ancien : porte de la 0.7.0 (avion/projet) ; neuf : porte de la refonte (essai de 9 h 58, cadre et habillage relus dans leur code du jour)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
from monte import *
import math, glob; from mathutils import Matrix, Vector
A_ = sys.argv[sys.argv.index("--") + 1:]; NEUF = "neuf" in A_; ECH = ([int(a[4:]) for a in A_ if a.startswith("ech=")] or [40])[0]; T_ = "H:/TBM 980/TBM 960/TBM projet tempo/"; D_ = T_ + "cockpit_d/"
F_ = T_ + ("refonte/essais/porte_pilote/projet/" if NEUF else "avion/projet/") + "TBM960_FUSELAGE.blend"; bpy.ops.wm.open_mainfile(filepath=F_)
G_ = ("PP_", "ETIQUETTE_PP", "VITRE_PILOTE", "VITRE_PB_", "PEAU_AV", "PEAU_", "CABLE_PP")
for o in list(bpy.data.objects):
    if o.type == "MESH" and (not o.name.startswith(G_) or o.name in ("VITRE_PILOTE", "VITRE_PB_D", "VITRE_PB_G", "PP_PHARE_VERRE", "PP_VOYANTS_VERRE", "VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT")): bpy.data.objects.remove(o)
    elif o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o)
def plat(nom, c, r=.6, m=0):
    x = bpy.data.materials.get("plat_" + nom) or bpy.data.materials.new("plat_" + nom); A = MA.Arbre(x); p = A.N("ShaderNodeBsdfPrincipled"); o = A.N("ShaderNodeOutputMaterial"); A.L(p.outputs[0], o.inputs[0]); p.inputs["Base Color"].default_value = (*c, 1); p.inputs["Roughness"].default_value = r; p.inputs["Metallic"].default_value = m; return x
if NEUF:
    C = dict(garniture_claire=(.56, .535, .48), z_moule_paroi=(.376, .309, .238), joint_caoutchouc=(.012, .012, .013), fond_vis=(.02, .02, .02), cadre_porte_gris=(.42, .418, .405), peinture_noire=(.012, .012, .013)); P = np.load(W + "porte_refonte.npz")
    for n in ("PP_CADRE", "PP_CADRE_JOINT", "PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS", "PP_SEUIL", "PP_CAISSON", "PP_JOINT_TUBE"):
        o = bpy.data.objects.get(n); par = (o.parent, o.matrix_world.copy()) if o else None
        if o: bpy.data.objects.remove(o)
        me = bpy.data.meshes.new(n); me.from_pydata(B_(P[n + "|v"]).tolist(), [], P[n + "|t"].tolist()); u = sorted(set(P[n + "|m"].tolist())); [me.materials.append(plat(x, C.get(x, (.35, .35, .35)), .55)) for x in u]; me.polygons.foreach_set("material_index", [u.index(x) for x in P[n + "|m"].tolist()]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
        s = o.modifiers.new("arete", "EDGE_SPLIT"); s.split_angle = math.radians(35)
for z in ("coque", "planche_cotes", "planche_centre", "console", "volants", "plafond", "sieges"):
    f = (W + "essai/coque_bas.blend") if z == "coque" and "essai" in A_ else D_ + "zones/%s/sortie/%s_bas.blend" % (z, z); av = set(bpy.data.objects)
    with bpy.data.libraries.load(f, link=False) as (s, d): d.collections = ["BAS"] if "BAS" in s.collections else []
    for o in [o for o in bpy.data.objects if o not in av]:
        if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
        o["zone"] = z
        if o.type == "MESH" and z == "coque" and o.name.startswith("COQ_ARRIERE"): o.hide_render = False
bpy.context.view_layer.update()
def cherche(n): L = [x for x in glob.glob(D_ + "zones/*/sortie/texture/" + n) + glob.glob(D_ + "socle/atlas/" + n) + glob.glob(D_ + "g3000/captures/" + n)]; return L[0] if L else None
for i in bpy.data.images:
    if i.source == "FILE" and not os.path.exists(bpy.path.abspath(i.filepath)):
        g = cherche(os.path.basename(i.filepath.replace("\\", "/")))
        if g: i.filepath = g; i.reload()
        else: print("image absente", i.name, i.filepath)
def neuve(m, S_):
    A = MA.Arbre(m); p = A.N("ShaderNodeBsdfPrincipled"); o = A.N("ShaderNodeOutputMaterial"); A.L(p.outputs[0], o.inputs[0]); t = {}
    for s in ("ALBD", "COMP", "NORM"): i = bpy.data.images.load(S_ + s + ".png", check_existing=True); i.colorspace_settings.name = "sRGB" if s == "ALBD" else "Non-Color"; t[s] = A.N("ShaderNodeTexImage"); t[s].image = i
    A.L(t["ALBD"].outputs[0], p.inputs["Base Color"]); c = A.N("ShaderNodeSeparateColor"); A.L(t["COMP"].outputs[0], c.inputs[0]); A.L(c.outputs[1], p.inputs["Roughness"]); A.L(c.outputs[2], p.inputs["Metallic"]); g = A.N("ShaderNodeSeparateColor"); A.L(t["NORM"].outputs[0], g.inputs[0]); k = A.N("ShaderNodeCombineColor"); v = A.N("ShaderNodeMath"); v.operation = "SUBTRACT"; v.inputs[0].default_value = 1.0; A.L(g.outputs[1], v.inputs[1]); A.L(g.outputs[0], k.inputs[0]); A.L(v.outputs[0], k.inputs[1]); k.inputs[2].default_value = 1; n = A.N("ShaderNodeNormalMap"); A.L(k.outputs[0], n.inputs["Color"]); A.L(n.outputs[0], p.inputs["Normal"])
for m in bpy.data.materials:
    if m.name.startswith("CKP_COQUE"): neuve(m, (W + "essai/" if "essai" in A_ else Z + "sortie/") + "texture/CKP_COQUE_")
vitre_simple()
K = json.load(open(W + "cale_coin.json")); R_ = np.array(K["R"]); O_ = np.array(K["oeil"]); hb = lambda v: Vector((v[0], -v[2], v[1]))
w = ([int(a[2:]) for a in A_ if a.startswith("w=")] or [1440])[0]; JOUR = "jour" in A_; RE.prepare("jour" if JOUR else "nuit", ECH, (w, w * 810 // 1440)); S = bpy.context.scene; S.cycles.device = "CPU"; S.cycles.denoising_use_gpu = False
o = bpy.data.objects.new("cam_coin", bpy.data.cameras.new("cam_coin")); S.collection.objects.link(o); x, y, zc = hb(R_[0]), hb(R_[1]), -hb(R_[2]); M = Matrix((x, y, zc)).transposed().to_4x4(); M.translation = Vector(B_(O_).tolist()); o.matrix_world = M; c = o.data; c.sensor_fit = "HORIZONTAL"; c.angle = 2 * math.atan(720 / K["f"]); c.clip_start = .005; S.camera = o
if "sansporte" in A_:      # porte ouverte : ses pieces mobiles ne sont pas dessinees, reste le cadre
    for o_ in bpy.data.objects:
        if o_.name.startswith(("PP_", "ETIQUETTE_PP", "VITRE_PILOTE", "CABLE_PP")) and not o_.name.startswith(("PP_CADRE", "PP_HABILLAGE", "PP_SEUIL", "PP_GACHES", "PP_FERRURES_CADRE", "PP_POCHES", "PP_BAGUE_PICOTS", "PP_BOSSAGES", "PP_CORDON", "PP_JOINT_TUBE")): o_.hide_render = True
if "coin" in A_: S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = 205 / 1440, 665 / 1440, 0, 1
if "gros" in A_: S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = 420 / 1440, 560 / 1440, 1 - 660 / 810, 1 - 400 / 810
rayon = lambda u, v: hb(np.array([(u - 720) / K["f"], (405 - v) / K["f"], 1]) @ R_).normalized()
l = bpy.data.lights.new("torche", "SPOT"); l.energy = 0 if JOUR else (22 if "large" in A_ else 9); l.spot_size = math.radians(150 if "large" in A_ else 44); l.spot_blend = .45; l.shadow_soft_size = .012; l.color = (1, .93, .80); q = bpy.data.objects.new("torche", l); S.collection.objects.link(q); q.location = Vector(B_(O_ + np.array([0, .6, 0])).tolist()); q.rotation_euler = rayon(500, 330).to_track_quat("-Z", "Y").to_euler()
dg = bpy.context.evaluated_depsgraph_get(); ori = Vector(B_(O_).tolist())
PT = dict(or_haut=(372, 143), or_haut2=(374, 158), loquet=(478, 460), loquet_bout=(488, 468), fente_loquet=(470, 451), ligne1_haut=(366, 165), ligne1_milieu=(397, 255), ligne1_bas=(432, 372), ligne2_haut=(415, 120), ligne2_milieu=(444, 215), ligne2_bas=(494, 420), plaque=(290, 400), plaque_bord=(338, 345), pastille=(445, 541), fente_courbe=(410, 660), trou_accoudoir=(376, 620), bord_accoudoir=(392, 620), casquette_pointe=(508, 455), langue=(503, 570), langue_bas=(515, 605), entre=(510, 500), montant_a=(471, 217), montant_b=(425, 220), montant_c=(495, 300), sous_langue=(500, 640), carton=(370, 765), joue_bas=(515, 700))
for n, (u, v) in PT.items():
    a = ori.copy(); L = []
    for _ in range(4):
        ok, p, no, _i, ob, _m = S.ray_cast(dg, a, rayon(u, v))
        if not ok: break
        mt = ob.data.materials[ob.data.polygons[_i].material_index].name if ob.data.materials and _i < len(ob.data.polygons) else ""; h = np.array(p) / .0254; L.append("%s [%s] (%.2f %.2f %.2f)" % (ob.name, mt, h[0], h[2], -h[1])); a = p + rayon(u, v) * 2e-4
    print("POINT %-18s %s" % (n, " | ".join(L)))
if "rasant" in A_:      # une seule source rasante, le long du montant, depuis le plafond
    for w_ in [bpy.context.scene.world]: 
        for n_ in w_.node_tree.nodes:
            if n_.type == "BACKGROUND": n_.inputs[1].default_value *= .12
    for o_ in list(bpy.data.objects):
        if o_.type == "LIGHT": bpy.data.objects.remove(o_)
    l = bpy.data.lights.new("rasante", "AREA"); l.energy = 1.6; l.size = .10; q = bpy.data.objects.new("rasante", l); S.collection.objects.link(q); a_, b_ = np.array([16.6, 25.6, -133.0]), np.array([20.3, 19.5, -119.5]); q.location = Vector(B_(a_).tolist()); q.rotation_euler = (Vector(B_(b_).tolist()) - q.location).to_track_quat("-Z", "Y").to_euler()
if "sans" not in A_: RE.fait(W + "images/coin_%s%s.png" % ("neuf" if NEUF else "ancien", ("_large" if "large" in A_ else "") + ("_essai" if "essai" in A_ else "") + ("_ouverte" if "sansporte" in A_ else "") + ("_jour" if JOUR else "") + ("_rasant" if "rasant" in A_ else "")))
