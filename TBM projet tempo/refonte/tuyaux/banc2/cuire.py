# -*- coding: utf-8 -*-
"""Cuit les textures du mecanisme et du cone (Cycles) depuis etape1.blend.
blender --background --python cuire.py -- <dossier de travail>"""
import sys, os, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
IN = 0.0254
D = sys.argv[-1]; T0 = time.time()
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "etape1.blend"))
SC = bpy.context.scene

# finition : couleur, rugosite, metal, variation couleur, variation rugosite, usure d'arete (couleur, force), crasse
# avion entretenu : laque du cone unie (ni nuage ni moucheté de brillant), metaux a peine nuances, crasse au quart de ce qu'elle etait et seulement au fond des creux
F = {
    "alu_moyeu": ((.61, .58, .51), .52, 0, .015, .02, ((.70, .675, .61), .15), .055),      # peint en gris clair chaud : moyeu de la meme serie, manuel Hartzell 486 figure 3-3
    "alu_interne": ((.66, .67, .68), .30, 1, .02, .04, ((.80, .80, .81), .2), .075),
    "alu_brut": ((.60, .61, .62), .36, 1, .02, .04, ((.78, .79, .80), .3), .04),
    "alu_poli": ((.74, .75, .76), .30, 1, .015, .03, ((.84, .84, .84), .2), .02),      # jante de la cloison arriere : aluminium satine, seule bande claire derriere le bord du cone (photo 4ycod7)
    "peinture_noire": ((.0125, .0125, .0135), .36, 0, .04, .02, ((.06, .06, .063), .25), .025),
    "cadmium": ((.60, .455, .20), .36, 1, .05, .05, ((.76, .67, .48), .3), .10),
    "acier": ((.34, .335, .33), .38, 1, .05, .05, ((.56, .55, .54), .35), .09),
    "acier_usine": ((.50, .495, .485), .33, 1, .03, .05, ((.70, .69, .68), .3), .09),
    "acier_poli": ((.66, .66, .66), .22, 1, .02, .03, ((.78, .78, .78), .2), .04),
    "contrepoids": ((.42, .41, .39), .48, 1, .05, .05, ((.56, .55, .53), .3), .075),
    "bronze": ((.50, .315, .12), .33, 1, .04, .05, ((.68, .48, .24), .25), .075),
    "caoutchouc": ((.0135, .0135, .0135), .72, 0, .06, .02, ((.022, .022, .022), .2), .0),
    "gaine": ((.0165, .0165, .0175), .78, 0, .05, .02, ((.03, .03, .03), .2), .0),
    "fil_blanc": ((.60, .59, .55), .45, 0, .02, .02, ((.6, .6, .56), 0), .03),
    "fil_rouge": ((.42, .020, .014), .42, 0, .02, .02, ((.4, .02, .014), 0), .03),
    "fil_bleu": ((.018, .070, .30), .42, 0, .02, .02, ((.018, .07, .3), 0), .03),
    "cuivre_etame": ((.62, .61, .58), .30, 1, .03, .04, ((.7, .69, .66), .2), .05),
    "ressort": ((.075, .075, .085), .42, 1, .06, .05, ((.28, .28, .29), .3), .05),
    "bague_blanche": ((.62, .59, .50), .48, 0, .03, .03, ((.66, .63, .54), .1), .06),
    "isolant": ((.055, .032, .017), .52, 0, .05, .03, ((.08, .05, .03), .2), .025),
    "cuivre": ((.58, .255, .13), .28, 1, .05, .05, ((.76, .40, .24), .25), .06),
    "vis_cone": ((.64, .64, .64), .28, 1, .02, .03, ((.78, .78, .78), .3), .14),
    "cone": ((.0135, .0135, .0145), .33, 0, 0, 0, ((.0135, .0135, .0145), 0), .0),
    "cone_bord": ((.0125, .0125, .0132), .40, 0, 0, 0, ((.030, .030, .032), .4), .0),      # bord des decoupes : la meme laque, net et sombre
    "cone_interieur": ((.0110, .0110, .0115), .74, 0, .03, .01, ((.02, .02, .02), 0), .0),      # noir mat : sur toutes les photos, le dedans des decoupes est noir
    "etiquette": ((.7, .7, .68), .45, 0, 0, 0, ((.7, .7, .7), 0), 0),
    "pale": ((.018, .019, .021), .42, 0, 0, 0, ((.05, .05, .05), 0), 0),
}
REPETES = {"alu_brut", "isolant", "cuivre", "bague_blanche"}
ARRONDI = {"alu_moyeu": .10}                      # rayon des aretes en pouces (defaut .045) : conges de forge du moyeu
POLI = {"cone": ((.86, .865, .875), .070, 1, .004, .008, ((.90, .90, .90), 0), .0),
        "cone_bord": ((.80, .80, .81), .16, 1, .02, .03, ((.90, .90, .90), .2), .02)}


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


def arbre(m, p):
    coul, rug, met, vc, vr, (cu, fu), cr = p
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord")

    def bruit(ech, det=4.0, dist=0.0):
        n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist
        L(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs["Factor"] if "Factor" in n.outputs else n.outputs["Fac"]

    def math_(op, a, b=0.0, c=None, borne=False):
        n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = borne
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if hasattr(x, "links"):
                L(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return n.outputs[0]

    def plage(x, a, b, c, d):
        n = N("ShaderNodeMapRange"); n.clamp = True
        if hasattr(x, "links"):
            L(x, n.inputs[0])
        else:
            n.inputs[0].default_value = x
        for i, v in enumerate((a, b, c, d)):
            n.inputs[i + 1].default_value = v
        return n.outputs[0]

    def mix(f, a, b, typ="MIX"):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = typ
        ent = [s for s in n.inputs if s.type == "RGBA"]; fac = [s for s in n.inputs if s.type == "VALUE"][0]
        for s, v in ((fac, f), (ent[0], a), (ent[1], b)):
            if hasattr(v, "links"):
                L(v, s)
            else:
                s.default_value = v if not hasattr(v, "__len__") else (*v[:3], 1)
        return [s for s in n.outputs if s.type == "RGBA"][0]
    n1, n2, n3 = bruit(13, 5, .6), bruit(95, 6), bruit(420, 3)
    if m.name in REPETES:
        n1 = .5                                    # secteurs superposes dans l'atlas : pas de tache a cheval sur un raccord
    geo = N("ShaderNodeNewGeometry"); bv = N("ShaderNodeBevel"); bv.samples = 12; bv.inputs["Radius"].default_value = ARRONDI.get(m.name, .045) * IN
    vm = N("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; L(geo.outputs["Normal"], vm.inputs[0]); L(bv.outputs["Normal"], vm.inputs[1])
    arete = plage(vm.outputs["Value"], .995, .90, 0, 1)
    ao = N("ShaderNodeAmbientOcclusion"); ao.samples = 24; ao.only_local = True; ao.inputs["Distance"].default_value = .55 * IN
    occ = ao.outputs["AO"]
    dd = N("ShaderNodeAmbientOcclusion"); dd.samples = 16; dd.only_local = True; dd.inside = True; dd.inputs["Distance"].default_value = .14 * IN
    saillant = plage(dd.outputs["AO"], .97, .80, 0, 1)                       # 1 sur une arete saillante, 0 a plat et dans un creux
    var = math_("ADD", math_("MULTIPLY", math_("SUBTRACT", n1, .5), .8), math_("MULTIPLY", math_("SUBTRACT", n2, .5), .7))
    c = mix(1.0, coul, plage(var, -.5, .5, 1 - vc, 1 + vc) if vc else (1, 1, 1), "MULTIPLY") if vc else mix(0.0, coul, coul)
    usure = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", arete, saillant), plage(occ, .55, .85, 0, 1)), plage(math_("ADD", n2, math_("MULTIPLY", n3, .35)), .52, .78, 0, fu)) if fu else 0.0
    c = mix(usure, c, cu) if fu else c
    sale = math_("MULTIPLY", plage(occ, .30, .92, 1, 0), plage(n1, .25, .7, .55 * cr * 1.6, cr * 1.6), borne=True)
    c = mix(sale, c, tuple(x * .28 + .006 for x in coul))
    r = math_("ADD", rug, math_("MULTIPLY", math_("ADD", math_("MULTIPLY", math_("SUBTRACT", n2, .5), 1.2), math_("MULTIPLY", math_("SUBTRACT", n1, .5), .4)), vr * 2))
    r = math_("ADD", math_("SUBTRACT", r, math_("MULTIPLY", usure, .10)), math_("MULTIPLY", sale, .22))
    r = math_("MINIMUM", math_("MAXIMUM", r, .04), .95)
    mt = math_("MAXIMUM", math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("MULTIPLY", sale, .55)), float(met)), math_("MULTIPLY", usure, .8 if max(cu) > .3 else 0.0))
    cb = N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; L(r, cb.inputs[1]); L(mt, cb.inputs[2])
    em = N("ShaderNodeEmission"); em.name = "EMISSION"; pr = N("ShaderNodeBsdfPrincipled"); pr.name = "PBR"; L(bv.outputs["Normal"], pr.inputs["Normal"])
    out = N("ShaderNodeOutputMaterial"); out.name = "SORTIE"; img = N("ShaderNodeTexImage"); img.name = "CIBLE"; nt.nodes.active = img; img.select = True
    ca = N("NodeReroute"); ca.name = "COULEUR"; L(c, ca.inputs[0]); cm = N("NodeReroute"); cm.name = "ORM"; L(cb.outputs[0], cm.inputs[0])


for m in bpy.data.materials:
    if m.name in F:
        arbre(m, F[m.name])


def image(nom, taille, srgb):
    im = bpy.data.images.new(nom, taille, taille, alpha=False, float_buffer=False); im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    im.generated_color = (.5, .5, 1, 1) if "normale" in nom else ((1, 1, 1, 1) if "ao" in nom else (0, 0, 0, 1))
    return im


def cuit(objs, im, mode, ech, marge=6, **k):
    for o in bpy.data.objects:
        o.select_set(False)
    for m in {s.material for o in objs for s in o.material_slots}:
        nt = m.node_tree; nt.nodes["CIBLE"].image = im; nt.nodes.active = nt.nodes["CIBLE"]
        for l in list(nt.nodes["SORTIE"].inputs[0].links):
            nt.links.remove(l)
        if mode in ("COULEUR", "ORM"):
            nt.links.new(nt.nodes[mode].outputs[0], nt.nodes["EMISSION"].inputs[0]); nt.links.new(nt.nodes["EMISSION"].outputs[0], nt.nodes["SORTIE"].inputs[0])
        else:
            nt.links.new(nt.nodes["PBR"].outputs[0], nt.nodes["SORTIE"].inputs[0])
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; SC.cycles.samples = ech; SC.cycles.use_denoising = False
    b = SC.render.bake; b.use_clear = False; b.margin = marge; b.margin_type = "EXTEND"; b.use_selected_to_active = False; b.target = "IMAGE_TEXTURES"
    if mode == "NORMALE":
        b.normal_space = "TANGENT"; b.normal_r, b.normal_g, b.normal_b = "POS_X", "NEG_Y", "POS_Z"       # convention DirectX de MSFS
    bpy.ops.object.bake(type={"COULEUR": "EMIT", "ORM": "EMIT", "NORMALE": "NORMAL", "AO": "AO"}[mode])
    print("  cuit %-8s %-22s %3d objets  %.0f s" % (mode, im.name, len(objs), time.time() - T0), flush=True)


def sauve(im):
    im.filepath_raw = os.path.join(D, im.name + ".png"); im.file_format = "PNG"; im.save()


pieces = [o for o in bpy.data.objects if o.type == "MESH"]
uniques, vus = [], set()
for o in pieces:
    if o.data.name not in vus and o["atlas"] in "AB" and o["atlas"]:
        vus.add(o.data.name); uniques.append(o)
pale1 = bpy.data.objects["PALE_86DB01B_1"]; cone = [bpy.data.objects[n] for n in ("CONE_HELICE", "VIS_CONE", "CLOISON_AV")]
TA = int(os.environ.get("ATLAS", "4096")); TC = TA // 2; q = max(1, 4096 // TA)
for o in cone:
    o.hide_render = True                              # le cone ne cache que la lumiere : il revient pour l'occlusion

coul = image("meca_couleur", TA, True); orm = image("meca_orm", TA, False); nor = image("meca_normale", TA, False); ao = image("meca_ao", TA, False)
cuit(uniques, coul, "COULEUR", 24 // q); cuit(uniques, orm, "ORM", 24 // q); cuit(uniques, nor, "NORMALE", 48 // q)
ls = SC.world.light_settings
for o in pieces:                                      # occlusion avec le cone en place : le jeu ne calcule pas l'ombre d'un puits aussi ferme, et en photo le dedans des decoupes est noir
    o.hide_render = False
ls.distance = 9.0 * IN; cuit(uniques, ao, "AO", 256 // q); ls.distance = 3.2 * IN; cuit([pale1], ao, "AO", 192 // q)
for im in (coul, orm, nor, ao):
    sauve(im)

# cone : deux finitions, normales et occlusion communes
for o in pieces:
    o.hide_render = o["groupe"] != "CONE"
c1 = image("cone_couleur_noir", TC, True); o1 = image("cone_orm_noir", TC, False); cn = image("cone_normale", TC, False); ca = image("cone_ao", TC, False)
cuit(cone, c1, "COULEUR", 32 // q); cuit(cone, o1, "ORM", 32 // q); cuit(cone, cn, "NORMALE", 64 // q); ls.distance = 2.5 * IN; cuit(cone, ca, "AO", 192 // q)
for n, p in POLI.items():
    arbre(bpy.data.materials[n], p)
c2 = image("cone_couleur_poli", TC, True); o2 = image("cone_orm_poli", TC, False)
cuit(cone, c2, "COULEUR", 32 // q); cuit(cone, o2, "ORM", 32 // q)
for im in (c1, o1, cn, ca, c2, o2):
    sauve(im)
print("cuisson finie en %.0f s" % (time.time() - T0))
