# -*- coding: utf-8 -*-
"""Liaison avec l'exporteur officiel « Asobo Studio MSFS2024 Blender I/O » du SDK."""
import sys, os
import bpy

SDK = os.environ.get("MSFS_SDK_BLENDER", r"C:\MSFS 2024 SDK\Tools\Blender")


def detaille(m, nom, detail, tex, ppi, cote):
    """copie de la matiere m avec un grain fin : memes images, plus un carreau raccordable repete. ppi : pixels par pouce de la planche, a densite 1."""
    import json, jeux_fus as JF
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    fichier, force = JF.DETAILS[detail]; q = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "details.json"), encoding="utf-8"))[detail]["cote_mm"]; d = m.copy(); d.name = nom; d.msfs_detail_normal_texture = image(os.path.join(tex, fichier), False); d.msfs_detail_normal_scale = force; c = os.path.join(tex, fichier.replace("_NORM", "_COMP"))
    if os.path.exists(c): d.msfs_detail_occlusion_metallic_roughness_texture = image(c, False)
    c = os.path.join(tex, fichier.replace("_NORM", "_ALBD"))
    if os.path.exists(c): d.msfs_detail_color_texture = image(c, True)
    d.msfs_detail_uv_scale = cote / ppi * 25.4 / q; print("  grain fin", nom, "carreau repete %.2f fois" % d.msfs_detail_uv_scale); return d


def immatricule(nom, apercu, image):
    """film ou le simulateur ecrit l'immatriculation."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    if not m.node_tree: m.use_nodes = True
    m.msfs_material_type = "msfs_decal"; m.msfs_base_color_factor = (1.0, 1.0, 1.0, 1.0); m.msfs_alpha_mode = "BLEND"; m.msfs_roughness_factor = .10; m.msfs_metallic_factor = 0.0
    for k, v in dict(msfs_normal_blend_factor=0.0, msfs_occlusion_blend_factor=0.0, msfs_emissive_blend_factor=0.0, msfs_no_cast_shadow=True).items():
        if hasattr(m, k): setattr(m, k, v)
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if os.path.exists(apercu) and b:                                               # apercu dans Blender seulement : l'exportateur lit les proprietes msfs_, pas ces noeuds
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image(apercu, True); m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"]); m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .10
    return m


def active():
    """Active l'exporteur depuis le dossier du SDK. A appeler avant d'ouvrir un fichier."""
    os.environ.setdefault("MSFS_HANDLERS_DISABLED", "1")
    for d in ("modules", "addons"):
        p = os.path.join(SDK, d)
        if p not in sys.path:
            sys.path.insert(0, p)
    bpy.ops.preferences.addon_enable(module="io_scene_gltf2_msfs_2024")
    try:                                              # l'exporteur 8.4.1 plante si Perforce est absent du PC
        from _addons_common import p4
        p4.get_client_workspaces = lambda: []
    except Exception as e:
        print("  Perforce : correctif non applique", e)


def image(chemin, srgb):
    im = bpy.data.images.load(chemin, check_existing=True); im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    return im


def materiau(nom, genre, tex, alb, comp, norm, ombre=True):
    """genre : msfs_propeller (pieces tournantes) ou msfs_standard."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    if not m.node_tree:
        m.use_nodes = True
    m.msfs_material_type = genre
    m.msfs_base_color_texture = image(os.path.join(tex, alb), True)
    m.msfs_occlusion_metallic_roughness_texture = image(os.path.join(tex, comp), False)
    m.msfs_normal_texture = image(os.path.join(tex, norm), False)
    for n, s in ((alb, "sRGB"), (comp, "Non-Color"), (norm, "Non-Color")):
        bpy.data.images[n].colorspace_settings.name = s
    if hasattr(m, "msfs_no_cast_shadow"):
        m.msfs_no_cast_shadow = not ombre
    return m


def couleur_blanche(me):
    """Couleur de sommet blanche et opaque : le materiau MSFS la multiplie par l'albedo."""
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    a = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER"); a.data.foreach_set("color", [1.0] * (4 * len(me.loops)))
    me.color_attributes.active_color = me.color_attributes["Color"]; me.color_attributes.render_color_index = 0


def materiaux(tex):
    H = ("TBM960_HELICE_ALBD.png", "TBM960_HELICE_COMP.png", "TBM960_HELICE_NORM.png")
    K = ("TBM960_CONE_ALBD.png", "TBM960_CONE_COMP.png", "TBM960_CONE_NORM.png")
    return dict(helice=materiau("TBM960_HELICE", "msfs_propeller", tex, *H),                              # a l'arret : ombre normale
                cone=materiau("TBM960_CONE", "msfs_propeller", tex, *K),
                rotation=materiau("TBM960_HELICE_ROTATION", "msfs_propeller", tex, *H, ombre=False),      # en rotation : pas d'ombre qui clignote
                ombre=materiau("TBM960_CONE_OMBRE", "msfs_standard", tex, *K),                            # cone d'ombre de la version en rotation
                interne=materiau("TBM960_HELICE_INTERNE", "msfs_standard", tex, *H))


def materiaux_moteur(tex):
    """Un materiau par famille du moteur et du capot (lettres des atlas) ; le tamis est decoupe par transparence."""
    J = lambda n: ("%s_ALBD.png" % n, "%s_COMP.png" % n, "%s_NORM.png" % n)
    M = {l: materiau(n, "msfs_standard", tex, *J(n)) for l, n in dict(M="TBM960_MOTEUR", N="TBM960_ALENTOUR", K="TBM960_CAPOT", I="TBM960_CAPOT_INT", G="TBM960_TAMIS").items()}
    g = M["G"]; g.msfs_alpha_mode = "MASK"; g.msfs_alpha_cutoff = .33; g.msfs_double_sided = True; return M


def uni(nom, couleur, rugosite, metal, alpha=1.0, emission=None, force=0.0, genre="msfs_standard"):
    """Materiau sans image : diodes allumees, ou glace d'un feu (genre msfs_glass : la matiere verre du simulateur, dont le reflet ne s'efface pas avec la transparence [D] page FlightSim Materials)."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    if not m.node_tree:
        m.use_nodes = True
    m.msfs_material_type = genre; m.msfs_base_color_factor = (*couleur, alpha); m.msfs_metallic_factor = metal; m.msfs_roughness_factor = rugosite
    if alpha < 1:
        m.msfs_alpha_mode = "BLEND"; m.msfs_no_cast_shadow = True
    if emission:
        m.msfs_emissive_factor = emission; m.msfs_emissive_scale = force
    return m


def materiaux_train(tex):
    """Lettres des atlas du train, plus V (glace du phare) et L (diodes : materiau LIGHTS, que le simulateur allume)."""
    J = lambda n: ("%s_ALBD.png" % n, "%s_COMP.png" % n, "%s_NORM.png" % n)
    M = {l: materiau(n, "msfs_standard", tex, *J(n)) for l, n in dict(T="TBM960_TRAIN", S="TBM960_SOUTE", R="TBM960_ROUE").items()}
    M["V"] = uni("TBM960_GLACE_PHARE", (.60, .64, .66), .05, 0.0, .16); M["L"] = uni("LIGHTS", (.95, .93, .86), .30, 0.0, 1.0, (1.0, .97, .90), 60.0); return M


def materiaux_fuselage(tex):
    """Lettres des atlas du fuselage ; E : planche d'etiquettes (decalcomanie) ; vitrages : le pare-brise et les hublots recoivent la pluie ; L : pieces lumineuses (materiau LIGHTS)."""
    J = lambda n: ("%s_ALBD.png" % n, "%s_COMP.png" % n, "%s_NORM.png" % n); M = {}
    import jeux_fus as JF
    for l, n in ((l, j["mat"]) for l, j in JF.JEUX.items()):
        if os.path.exists(os.path.join(tex, J(n)[0])): M[l] = materiau(n, "msfs_standard", tex, *J(n))
    if os.path.exists(os.path.join(tex, JF.BANDES[0])):                          # bandes : la meme planche, une fois opaque, une fois en decalcomanie
        M["R"] = materiau("TBM960_BANDES", "msfs_standard", tex, *JF.BANDES); M["U"] = u = materiau("TBM960_COUTURES", "msfs_decal", tex, *JF.BANDES, ombre=False); u.msfs_alpha_mode = "BLEND"
        for k, v in dict(msfs_normal_blend_factor=1.0, msfs_occlusion_blend_factor=0.0, msfs_emissive_blend_factor=0.0).items():
            if hasattr(u, k): setattr(u, k, v)
    if os.path.exists(os.path.join(tex, JF.TOLE[0])):                            # toles peintes : relief et ombre poses sur la peinture, dont la couleur, la rugosite et le metal restent
        for l, n, c in (("H", "TBM960_TOLE", 0.0), ("N", "TBM960_TOLE_NOIRE", 1.0)):
            M[l] = u = materiau(n, "msfs_decal", tex, *JF.TOLE, ombre=False); u.msfs_alpha_mode = "BLEND"
            for k, v in dict(msfs_base_color_blend_factor=c, msfs_roughness_blend_factor=c, msfs_metallic_blend_factor=c, msfs_normal_blend_factor=1.0, msfs_occlusion_blend_factor=1.0, msfs_emissive_blend_factor=0.0).items():
                if hasattr(u, k): setattr(u, k, v)
    for l, n in JF.RACCORD.items():
        if os.path.exists(os.path.join(tex, "TBM960_%s_ALBD.png" % n)): M[l] = materiau("TBM960_" + n, "msfs_standard", tex, *J("TBM960_" + n))
    e = os.path.join(tex, "TBM960_ETIQUETTES_ALBD.png")
    if os.path.exists(e):
        m = bpy.data.materials.get("TBM960_ETIQUETTES") or bpy.data.materials.new("TBM960_ETIQUETTES")
        if not m.node_tree: m.use_nodes = True
        m.msfs_material_type = "msfs_decal"; m.msfs_base_color_texture = image(e, True); m.msfs_alpha_mode = "BLEND"; m.msfs_roughness_factor = .34; m.msfs_metallic_factor = 0.0
        for k, v in dict(msfs_normal_blend_factor=0.0, msfs_occlusion_blend_factor=0.0, msfs_emissive_blend_factor=0.0, msfs_no_cast_shadow=True).items():
            if hasattr(m, k): setattr(m, k, v)
        M["E"] = m
    for lettre, nom, image_ in (("I", "Registration_Number", "TBM960_IMMATRICULATION_APERCU_ALBD.png"), ("J", "Registration_Number_Derive", "TBM960_IMMATRICULATION_DERIVE_APERCU_ALBD.png")): M[lettre] = immatricule(nom, os.path.join(tex, image_), image)      # texte ecrit par le simulateur : panel.cfg du module, [VPainting01] pour les flancs, [VPainting02] pour la derive de la livree NOIR_INTEGRAL
    for cle, nom, teinte, alpha in (("vitre", "TBM960_PARE_BRISE", (.86, .92, .90), .05), ("vitre_cabine", "TBM960_HUBLOTS", (.020, .055, .180), .45)):
        m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
        if not m.node_tree: m.use_nodes = True
        m.msfs_material_type = "msfs_windshield"; m.msfs_base_color_factor = (*teinte, alpha); m.msfs_roughness_factor = .01; m.msfs_metallic_factor = 0.0; m.msfs_receive_rain = True; m.msfs_no_cast_shadow = True; M[cle] = m
        a = os.path.join(tex, nom + "_ALBD.png")
        if os.path.exists(a): m.msfs_base_color_texture = image(a, True); m.msfs_base_color_factor = (1.0, 1.0, 1.0, 1.0)      # hublots : teinte dans une image, qu'une livree remplace
    M["verre_feu"] = uni("TBM960_GLACE_FEUX", (.010, .011, .013), .03, 0.0, .05, genre="msfs_glass"); M["L"] = uni("LIGHTS", (.95, .94, .90), .30, 0.0, 1.0, (1.0, .97, .92), 60.0); return M


def invisible(nom):
    """Materiau invisible, reconnu comme volume de contact."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    if not m.node_tree:
        m.use_nodes = True
    m.msfs_material_type = "msfs_invisible"; m.msfs_collision_material = True; return m
