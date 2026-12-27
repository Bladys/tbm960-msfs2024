# -*- coding: utf-8 -*-
"""Cuisson des textures, commune au moteur, au capot, au train et au fuselage : matieres procedurales d'apres finitions.py, puis une image par carte.

Cartes d'un jeu <nom> : <nom>_couleur (sRGB), <nom>_orm (rugosite, metal), <nom>_normale (DirectX), <nom>_ao ; facultatives : <nom>_finition (numero, voir
finitions_ordre.txt), <nom>_position.npy (pouces, repere de Blender) et <nom>_orient (normale, (n + 1) / 2). Les cartes sortent sans debord : les scripts de peinture comblent ensuite le fond entre les ilots."""
import os, math, time
import bpy
import numpy as np
from finitions import F

IN = .0254; T0 = time.time(); TA = int(os.environ.get("ATLAS", "4096")); q = max(1, 4096 // TA)      # ATLAS=1024 : essai rapide
POS_D, POS_E = 150.0, 600.0                                              # carte des positions : (valeur + POS_D) / POS_E, en pouces ; le fuselage va jusqu'a 404 in derriere l'helice

# rayon d'arete en pouces quand il differe de .040
ARRONDI = {"fonte_grise": .07, "fonte_sombre": .06, "alu_coule": .06, "visserie": .022, "cable_blanc": .02, "gaine_noire": .02, "grille": .01, "capot_ext": .03, "composite_int": .06, "levre_polie": .03, "levre_interieure": .02, "tole_polie": .03, "composite_tisse": .03, "echappement": .03, "silicone_rouge": .03,
           # train avant
           "train_blanc": .035, "chrome": .03, "acier_nu": .028, "acier_phosphate": .025, "cadmium_jaune": .022, "or_verin": .03, "bronze": .025, "mastic_noir": .05, "mastic_creme": .05, "rouge_brique": .03, "jante_argent": .04, "pneu": .05, "pneu_use": .05,
           # fuselage
           "fuselage_ext": .03, "vis_peinte": .015, "fond_vis": .01, "inox": .03, "joint_noir": .03, "joint_caoutchouc": .05, "garniture_claire": .10, "garniture_grise": .10, "garniture_noire": .07, "cadre_porte_gris": .05, "cuir_noir": .12, "cuir_clair": .12,
           "couture_claire": .015, "moquette": .05, "antiderapant": .03, "plastique_noir": .04, "plastique_blanc": .05, "ecran": .02, "bois_vernis": .05, "autocollant_blanc": .01, "plaque_alu": .015, "degivreur": .06, "composite_blanc": .06, "antenne_blanche": .05,
           "tresse_metal": .015, "phare_corps": .025, "phare_optique": .015, "phare_fond": .015, "phare_diode": .01, "phare_glace": .02, "teflon": .025, "ventre_noir": .03, "caoutchouc_noir": .035, "flexible_noir": .03}
# micro-relief : genre, taille du motif en pouces, hauteur en pouces
GRAIN = {"fonte_grise": ("grain", .13, .0040), "fonte_sombre": ("grain", .12, .0036), "alu_coule": ("grain", .11, .0036), "noir_mat": ("grain", .10, .0014), "peinture_blanche": ("grain", .30, .0010), "treillis": ("maille", .24, .0150), "isolant_alu": ("froisse", 1.1, .020),
         "manchon_rouge": ("tresse", .16, .0050), "manchon_rose": ("tresse", .16, .0050), "gaine_verte": ("tresse", .15, .0060), "ruban_brun": ("grain", .35, .0030), "composite_int": ("grain", .30, .0040), "composite_tisse": ("toile", .10, .0040), "composite_noir": ("grain", .25, .0030),
         "primaire_vert": ("grain", .16, .0010), "primaire_orange": ("grain", .16, .0012), "cloison": ("grain", 1.4, .0040), "plenum_beige": ("grain", .40, .0012), "silicone_rouge": ("grain", .30, .0015), "gris_radiateur": ("grain", .12, .0015),
         # fuselage
         "garniture_claire": ("grain", .16, .0014), "garniture_grise": ("grain", .14, .0022), "garniture_noire": ("grain", .10, .0026), "cadre_porte_gris": ("grain", .22, .0010), "cuir_noir": ("grain", .12, .0050), "cuir_clair": ("grain", .12, .0050), "couture_claire": ("tresse", .06, .0050),
         "moquette": ("grain", .085, .0140), "antiderapant": ("grain", .07, .0100), "plastique_noir": ("grain", .08, .0016), "plastique_blanc": ("grain", .18, .0008), "joint_caoutchouc": ("grain", .14, .0014), "joint_noir": ("grain", .20, .0018), "degivreur": ("grain", .30, .0010),
         "composite_blanc": ("grain", .32, .0010), "antenne_blanche": ("grain", .26, .0010), "feutre": ("grain", .08, .0080),
         # train avant : peinture tendue sur fonderie, caoutchouc, tresses, mastic pose a la main
         "train_blanc": ("grain", .22, .0011), "jante_argent": ("grain", .14, .0020), "pneu": ("grain", .09, .0020), "pneu_use": ("grain", .11, .0050), "mastic_noir": ("grain", .24, .0070), "mastic_creme": ("grain", .22, .0060), "silicone_orange": ("grain", .30, .0015),
         "tresse_metal": ("tresse", .09, .0045), "flexible_noir": ("tresse", .10, .0022), "caoutchouc_noir": ("grain", .14, .0014), "soute_kaki": ("grain", .18, .0014), "soute_blanc": ("grain", .20, .0012), "acier_phosphate": ("grain", .09, .0010), "teflon": ("grain", .20, .0008)}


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
    bpy.context.scene.cycles.device = "GPU" if any(d.type != "CPU" for d in pr.devices) else "CPU"


class Arbre:
    """Petite aide a l'ecriture des noeuds."""

    def __init__(self, m):
        m.use_nodes = True; self.nt = m.node_tree; self.nt.nodes.clear(); self.L = self.nt.links.new; self.tc = self.N("ShaderNodeTexCoord").outputs["Object"]

    def N(self, t):
        return self.nt.nodes.new(t)

    def met(self, s, v):
        if hasattr(v, "links"):
            self.L(v, s)
        else:
            s.default_value = v if not hasattr(v, "__len__") else (tuple(v[:3]) + ((1,) if len(s.default_value) == 4 else ()))

    def bruit(self, ech, det=4.0, dist=0.0, vec=None):
        n = self.N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist
        self.L(vec or self.tc, n.inputs["Vector"]); return n.outputs["Factor"] if "Factor" in n.outputs else n.outputs["Fac"]

    def math(self, op, a, b=0.0, c=None, borne=False):
        n = self.N("ShaderNodeMath"); n.operation = op; n.use_clamp = borne
        for i, x in enumerate((a, b, c)):
            if x is not None:
                self.met(n.inputs[i], x)
        return n.outputs[0]

    def plage(self, x, a, b, c, d):
        n = self.N("ShaderNodeMapRange"); n.clamp = True; self.met(n.inputs[0], x)
        for i, v in enumerate((a, b, c, d)):
            n.inputs[i + 1].default_value = v
        return n.outputs[0]

    def mix(self, f, a, b, typ="MIX"):
        n = self.N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = typ
        ent = [s for s in n.inputs if s.type == "RGBA"]; fac = [s for s in n.inputs if s.type == "VALUE"][0]
        for s, v in ((fac, f), (ent[0], a), (ent[1], b)):
            self.met(s, v)
        return [s for s in n.outputs if s.type == "RGBA"][0]

    def xyz(self):
        s = self.N("ShaderNodeSeparateXYZ"); self.L(self.tc, s.inputs[0]); return s.outputs

    def fin(self, coul, orm, normale=None):
        """Sorties communes : COULEUR, ORM, EXTRA (position ou numero), EMISSION, PBR, SORTIE, CIBLE."""
        em = self.N("ShaderNodeEmission"); em.name = "EMISSION"; pr = self.N("ShaderNodeBsdfPrincipled"); pr.name = "PBR"
        if normale is not None:
            self.L(normale, pr.inputs["Normal"])
        self.N("ShaderNodeOutputMaterial").name = "SORTIE"; im = self.N("ShaderNodeTexImage"); im.name = "CIBLE"; self.nt.nodes.active = im; im.select = True
        for nom, s in (("COULEUR", coul), ("ORM", orm)):
            r = self.N("NodeReroute"); r.name = nom; self.L(s, r.inputs[0])
        # position en pouces ramenee entre 0 et 1
        X = self.xyz(); c = self.N("ShaderNodeCombineXYZ")
        for i in range(3):
            self.L(self.math("ADD", self.math("MULTIPLY", X[i], 1 / IN / POS_E), POS_D / POS_E), c.inputs[i])
        r = self.N("NodeReroute"); r.name = "POSITION"; self.L(c.outputs[0], r.inputs[0])
        # orientation de la surface dans le repere de Blender, (n + 1) / 2 : sert a la patine (poussiere sur les dessus, coulures)
        g = self.N("ShaderNodeNewGeometry"); d = self.N("ShaderNodeVectorMath"); d.operation = "MULTIPLY_ADD"; self.L(g.outputs["Normal"], d.inputs[0]); d.inputs[1].default_value = (.5, .5, .5); d.inputs[2].default_value = (.5, .5, .5); r = self.N("NodeReroute"); r.name = "ORIENT"; self.L(d.outputs[0], r.inputs[0])
        v = self.N("ShaderNodeCombineColor"); k = self.N("ShaderNodeValue"); k.name = "NUMERO"; self.L(k.outputs[0], v.inputs[0]); r = self.N("NodeReroute"); r.name = "FINITION"; self.L(v.outputs[0], r.inputs[0])


def relief(A, nom):
    genre, p, h = GRAIN[nom]; k = 1 / (p * IN); teinte = None
    if genre == "grain":
        x = A.bruit(k, 3.0)
    elif genre == "toile":                                   # armure toile : meches dessus dessous, dans la trame posee a la construction
        u = A.N("ShaderNodeUVMap"); u.uv_map = "TISSU"; sp = A.N("ShaderNodeSeparateXYZ"); A.L(u.outputs[0], sp.inputs[0]); X = [A.math("DIVIDE", sp.outputs[i], p) for i in (0, 1)]; pair = A.math("ABSOLUTE", A.math("MODULO", A.math("ADD", A.math("FLOOR", X[0]), A.math("FLOOR", X[1])), 2.0))
        c_ = [A.math("SUBTRACT", 1.0, A.math("MULTIPLY", A.math("POWER", A.math("ABSOLUTE", A.math("SUBTRACT", A.math("FRACT", v), .5)), 2.0), 4.0)) for v in X]; x = A.math("ADD", A.math("MULTIPLY", pair, c_[0]), A.math("MULTIPLY", A.math("SUBTRACT", 1.0, pair), c_[1])); teinte = A.math("MULTIPLY", A.plage(x, 0, .8, .35, 1.0), A.plage(pair, 0, 1, .62, 1.30))
    elif genre == "froisse":
        v = A.N("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = k; A.L(A.tc, v.inputs["Vector"]); x = A.math("ADD", A.plage(v.outputs["Distance"], 0, .35, 0, 1), A.math("MULTIPLY", A.bruit(k * 3, 4, 1.2), .6))
    else:
        X = A.xyz(); w = 2 * math.pi * k; a = A.math("ADD", A.math("ADD", X[0], X[1]), X[2]); b = A.math("SUBTRACT", A.math("SUBTRACT", X[0], X[1]), X[2]) if genre == "tresse" else A.math("SUBTRACT", A.math("ADD", X[0], X[1]), X[2])
        s = A.math("ABSOLUTE", A.math("SINE", A.math("MULTIPLY", a, w / 2))); t = A.math("ABSOLUTE", A.math("SINE", A.math("MULTIPLY", b, w / 2)))
        x = A.math("MULTIPLY", s, t) if genre == "tresse" else A.math("SUBTRACT", 1.0, A.math("MINIMUM", A.math("MULTIPLY", s, 2.2), A.math("MULTIPLY", t, 2.2), borne=True))
    b = A.N("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = h * IN; A.L(x, b.inputs["Height"]); return b.outputs["Normal"], x, teinte


def arbre(m, p):
    """Finition : couleur modulee par bruit, usure des aretes saillantes, crasse des creux, micro-relief."""
    coul, rug, met, vc, vr, (cu, fu), cr = p[:7]; A = Arbre(m); ma = A.math
    n1, n2, n3 = A.bruit(13, 5, .6), A.bruit(95, 6), A.bruit(420, 3); ray = ARRONDI.get(m.name, .040) * IN
    geo = A.N("ShaderNodeNewGeometry"); bv = A.N("ShaderNodeBevel"); bv.samples = 12; bv.inputs["Radius"].default_value = ray
    vm = A.N("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; A.L(geo.outputs["Normal"], vm.inputs[0]); A.L(bv.outputs["Normal"], vm.inputs[1]); arete = A.plage(vm.outputs["Value"], .995, .90, 0, 1)
    ao = A.N("ShaderNodeAmbientOcclusion"); ao.samples = 24; ao.only_local = True; ao.inputs["Distance"].default_value = .55 * IN; occ = ao.outputs["AO"]
    dd = A.N("ShaderNodeAmbientOcclusion"); dd.samples = 16; dd.only_local = True; dd.inside = True; dd.inputs["Distance"].default_value = .14 * IN; saillant = A.plage(dd.outputs["AO"], .97, .80, 0, 1)
    var = ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n1, .5), .8), ma("MULTIPLY", ma("SUBTRACT", n2, .5), .7))
    c = A.mix(1.0, coul, A.plage(var, -.5, .5, 1 - vc, 1 + vc), "MULTIPLY") if vc else A.mix(0.0, coul, coul); norm = bv.outputs["Normal"]; creux = None
    if m.name in GRAIN:
        nb, h, teinte = relief(A, m.name); b2 = A.N("ShaderNodeBevel"); b2.samples = 12; b2.inputs["Radius"].default_value = ray; A.L(nb, b2.inputs["Normal"]); norm = b2.outputs["Normal"]
        if teinte is not None:
            c = A.mix(1.0, c, teinte, "MULTIPLY")
        if GRAIN[m.name][0] in ("maille", "tresse"):      # les creux du motif sont plus sombres
            c = A.mix(1.0, c, A.plage(h, 0, .7, .50 if GRAIN[m.name][0] == "maille" else .72, 1.0), "MULTIPLY")
    usure = ma("MULTIPLY", ma("MULTIPLY", ma("MULTIPLY", arete, saillant), A.plage(occ, .55, .85, 0, 1)), A.plage(ma("ADD", n2, ma("MULTIPLY", n3, .35)), .52, .78, 0, fu)); c = A.mix(usure, c, cu)
    sale = ma("MULTIPLY", A.plage(occ, .30, .92, 1, 0), A.plage(n1, .25, .7, .55 * cr * 1.6, cr * 1.6), borne=True); c = A.mix(sale, c, tuple(x * .28 + .006 for x in coul))
    r = ma("ADD", rug, ma("MULTIPLY", ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n2, .5), 1.2), ma("MULTIPLY", ma("SUBTRACT", n1, .5), .4)), vr * 2))
    r = ma("ADD", ma("SUBTRACT", r, ma("MULTIPLY", usure, .10)), ma("MULTIPLY", sale, .22)); r = ma("MINIMUM", ma("MAXIMUM", r, .04), .95)
    mt = ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", 1.0, ma("MULTIPLY", sale, .55)), float(met)), ma("MULTIPLY", usure, .8 if max(cu) > .3 else 0.0))
    cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1]); A.L(mt, cb.inputs[2]); A.fin(c, cb.outputs[0], norm)


def arbre_decor(m, D, d):
    """Plaque ou etiquette : image lue par la couche UV DECOR. d : dict(nom, rug, met)."""
    A = Arbre(m); u = A.N("ShaderNodeUVMap"); u.uv_map = "DECOR"; t = A.N("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(D, "decors", d["nom"] + ".png"), check_existing=True); t.interpolation = "Cubic"; t.extension = "EXTEND"; A.L(u.outputs[0], t.inputs[0])
    n = A.bruit(95, 5); r = A.math("ADD", float(d.get("rug", .36)), A.math("MULTIPLY", A.math("SUBTRACT", n, .5), .10)); cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1])
    # sur une plaque metallique, l'encre n'est pas metallique
    lum = A.N("ShaderNodeRGBToBW"); A.L(t.outputs[0], lum.inputs[0]); A.L(A.math("MULTIPLY", A.plage(lum.outputs[0], .10, .35, 0, 1), float(d.get("met", 0))), cb.inputs[2]); A.fin(t.outputs[0], cb.outputs[0])


def prepare(D, decors):
    """Donne a chaque matiere ses noeuds de cuisson. decors : liste de dict(nom, rug, met). Ecrit finitions_ordre.txt (numero = rang + 1)."""
    SC = bpy.context.scene; SC.render.engine = "CYCLES"; gpu(); SC.world = SC.world or bpy.data.worlds.new("monde"); ordre = [k for k in sorted(F) if k in bpy.data.materials] + ["decor_" + d["nom"] for d in decors]; assert len(ordre) < 126, "trop de finitions dans une famille : %d" % len(ordre); T = {d["nom"]: d for d in decors}
    for m in bpy.data.materials:
        if m.name in F:
            arbre(m, F[m.name])
        elif m.name.startswith("decor_"):
            arbre_decor(m, D, T[m.name[6:]])
        else:
            continue
        m.node_tree.nodes["NUMERO"].outputs[0].default_value = ((ordre.index(m.name) + 1) * 2 + .5) / 255 if ordre.index(m.name) < 126 else 0
    open(os.path.join(D, "finitions_ordre.txt"), "w", encoding="utf-8").write("\n".join(ordre))


def image(nom, taille, genre):
    im = bpy.data.images.new(nom, taille, taille, alpha=False, float_buffer=genre == "flottant"); im.colorspace_settings.name = "sRGB" if genre == "srgb" else "Non-Color"
    im.generated_color = (.5, .5, 1, 1) if "normale" in nom else (1, 1, 1, 1) if nom.endswith("ao") else (0, 0, 0, 1); return im


def cuit(objs, im, mode, ech, marge=0):
    """Cuit une carte des objets dans l'image, sans effacer ce qui y est deja."""
    t = time.time(); SC = bpy.context.scene
    for o in bpy.data.objects:
        o.select_set(False)
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        nt = m.node_tree; nt.nodes["CIBLE"].image = im; nt.nodes.active = nt.nodes["CIBLE"]
        for l in list(nt.nodes["SORTIE"].inputs[0].links):
            nt.links.remove(l)
        if mode in ("COULEUR", "ORM", "POSITION", "FINITION", "ORIENT"):
            nt.links.new(nt.nodes[mode].outputs[0], nt.nodes["EMISSION"].inputs[0]); nt.links.new(nt.nodes["EMISSION"].outputs[0], nt.nodes["SORTIE"].inputs[0])
        else:
            nt.links.new(nt.nodes["PBR"].outputs[0], nt.nodes["SORTIE"].inputs[0])
    for o in objs:
        o.hide_set(False); o.hide_render = False; o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; SC.cycles.samples = max(1, ech); SC.cycles.use_denoising = False
    b = SC.render.bake; b.use_clear = False; b.margin = max(1, marge // q) if marge else 0; b.margin_type = "EXTEND"; b.use_selected_to_active = False; b.target = "IMAGE_TEXTURES"
    if mode == "NORMALE":
        b.normal_space = "TANGENT"; b.normal_r, b.normal_g, b.normal_b = "POS_X", "NEG_Y", "POS_Z"       # convention DirectX de MSFS
    bpy.ops.object.bake(type={"NORMALE": "NORMAL", "AO": "AO"}.get(mode, "EMIT")); print("  cuit %-8s %-20s %3d objets  %.0f s (total %.0f s)" % (mode, im.name, len(objs), time.time() - t, time.time() - T0), flush=True)


def sauve(im, D):
    if im.is_float:
        a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); np.save(os.path.join(D, im.name + ".npy"), (a.reshape(im.size[1], im.size[0], 4)[..., :3] * POS_E - POS_D).astype(np.float32))
    else:
        im.filepath_raw = os.path.join(D, im.name + ".png"); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)


CARTES = dict(COULEUR=("couleur", "srgb", 24), ORM=("orm", "lin", 24), NORMALE=("normale", "lin", 48), AO=("ao", "lin", 160), POSITION=("position", "flottant", 1), FINITION=("finition", "lin", 1), ORIENT=("orient", "lin", 1))


def reunis(objs):
    """Copie temporaire en un seul maillage. A chaque objet cuit, Blender recopie l'image entiere (3 a 5 s en 4096) : pour les cartes qui ne regardent pas les voisins, un seul maillage suffit."""
    C = []
    for o in bpy.data.objects: o.select_set(False)
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.hide_set(False); c.data.uv_layers.active = c.data.uv_layers["UVMap"]; c.select_set(True); C.append(c)
    bpy.context.view_layer.objects.active = C[0]
    if len(C) > 1: bpy.ops.object.join()
    return C[0]


def double(im, nom, taille):
    """Image deux fois plus fine, interpolee : occlusion cuite a moitie (AO_DEMI=1), quatre fois plus vite, un peu plus floue autour des petites vis."""
    n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[..., :3]; r = taille // n; x = (np.arange(taille) + .5) / r - .5; i = np.clip(np.floor(x).astype(int), 0, n - 1); j = np.clip(i + 1, 0, n - 1); f = np.clip(x - i, 0, 1).astype(np.float32)
    b = a[i] * (1 - f)[:, None, None] + a[j] * f[:, None, None]; b = b[:, i] * (1 - f)[None, :, None] + b[:, j] * f[None, :, None]; s = np.ones((taille, taille, 4), np.float32); s[..., :3] = b
    bpy.data.images.remove(im); g = image(nom, taille, "lin"); g.pixels.foreach_set(s.ravel()); g.update(); return g


def jeu(D, nom, taille, objs, lots, distance, passes=("COULEUR", "ORM", "NORMALE", "AO"), marge=0):
    """Toutes les cartes d'un atlas. lots : [(objets a cuire, objets qui les ombrent)] pour l'occlusion ; distance en pouces."""
    tout = [o for o in bpy.data.objects if o.type == "MESH"]; bpy.context.scene.world.light_settings.distance = distance * IN
    for mode in passes:
        suf, genre, ech = CARTES[mode]; demi = 2 if mode == "AO" and taille >= 4096 and os.environ.get("AO_DEMI") == "1" else 1; im = image(nom + "_" + suf, taille // demi, genre); seul = [reunis(objs)] if mode in ("POSITION", "FINITION", "ORIENT") and len(objs) > 1 else None
        for cibles, ombres in lots if mode == "AO" else [(seul or objs, seul or objs)]:
            v = {o.name for o in ombres} | {o.name for o in cibles}
            for o in tout:
                o.hide_render = o.name not in v
            if cibles:
                cuit(cibles, im, mode, max(1, ech // q) if ech > 1 else 1, 0 if mode in ("POSITION", "FINITION", "ORIENT") else q if demi > 1 else marge)
        if seul: bpy.data.objects.remove(seul[0])
        if demi > 1: im = double(im, nom + "_" + suf, taille)
        sauve(im, D)
