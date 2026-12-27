# -*- coding: utf-8 -*-
"""Cuit les textures du moteur (M), de l'entourage (N), de l'interieur (I) et de l'exterieur (K) du capot, depuis moteur1.blend.
blender --background --python cuire_moteur.py -- <dossier de travail> [lettres] [passes, par exemple POSITION,AO]        ATLAS=1024 pour un essai rapide

Cartes cuites par famille : couleur, orm (rugosite, metal), normale (DirectX), ao ; en plus pour K : position (s, y, x) et numero de finition,
que peindre_moteur.py utilise pour tracer la livree."""
import sys, os, time, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from finitions import F
import decors as DE

IN = .0254; ARGS = sys.argv[sys.argv.index("--") + 1:]; D = ARGS[0]; LETTRES = ARGS[1] if len(ARGS) > 1 else "MNIK"; PASSES = ARGS[2].split(",") if len(ARGS) > 2 else None; T0 = time.time()
TA = int(os.environ.get("ATLAS", "4096")); q = max(1, 4096 // TA)
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "moteur1.blend"))
SC = bpy.context.scene
NOMS = dict(M="moteur", N="entourage", I="capot_int", K="capot"); TAILLE = dict(M=TA, N=TA, I=TA // 2, K=TA)

# rayon d'arete en pouces quand il differe de .040
ARRONDI = {"fonte_grise": .07, "fonte_sombre": .06, "alu_coule": .06, "visserie": .022, "cable_blanc": .02, "gaine_noire": .02, "grille": .01, "capot_ext": .03, "composite_int": .06, "levre_polie": .03, "levre_interieure": .02, "tole_polie": .03, "composite_tisse": .03, "echappement": .03, "silicone_rouge": .03}
# micro-relief : genre, taille du motif en pouces, hauteur en pouces
GRAIN = {"fonte_grise": ("grain", .13, .0040), "fonte_sombre": ("grain", .12, .0036), "alu_coule": ("grain", .11, .0036), "noir_mat": ("grain", .10, .0014), "peinture_blanche": ("grain", .30, .0010), "treillis": ("maille", .24, .0150), "isolant_alu": ("froisse", 1.1, .020),
         "beige_brosse": ("brosse", .10, .0016), "manchon_rouge": ("tresse", .16, .0050), "manchon_rose": ("tresse", .16, .0050), "gaine_verte": ("tresse", .15, .0060), "ruban_brun": ("grain", .35, .0030), "composite_int": ("grain", .30, .0040), "composite_tisse": ("toile", .10, .0040), "composite_noir": ("grain", .25, .0030),
         "primaire_vert": ("grain", .16, .0010), "primaire_orange": ("grain", .16, .0012), "cloison": ("grain", 1.4, .0040), "plenum_beige": ("grain", .40, .0012), "silicone_rouge": ("grain", .30, .0015), "gris_radiateur": ("grain", .12, .0015)}
ARRONDI["composite_semelle"] = .03; GRAIN["composite_semelle"] = ("toile", .10, .0040); GRAIN["primaire_charniere"] = GRAIN["primaire_vert"]      # semelles tissees et charnieres des portes
GRAIN["tresse_verte"] = GRAIN["gaine_verte"]; ARRONDI["fonte_reducteur"] = ARRONDI["fonte_grise"]; GRAIN["fonte_reducteur"] = GRAIN["fonte_grise"]; ARRONDI["nylon_beige"] = .025; GRAIN["nylon_beige"] = ("grain", .20, .0008)      # grosse tresse, reducteur, colliers de nylon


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
        # position en pouces ramenee entre 0 et 1 : (valeur + 100) / 200
        X = self.xyz(); c = self.N("ShaderNodeCombineXYZ")
        for i in range(3):
            self.L(self.math("ADD", self.math("MULTIPLY", X[i], 1 / IN / 200), .5), c.inputs[i])
        r = self.N("NodeReroute"); r.name = "POSITION"; self.L(c.outputs[0], r.inputs[0])
        v = self.N("ShaderNodeCombineColor"); k = self.N("ShaderNodeValue"); k.name = "NUMERO"; self.L(k.outputs[0], v.inputs[0]); r = self.N("NodeReroute"); r.name = "FINITION"; self.L(v.outputs[0], r.inputs[0])


def relief(A, nom):
    genre, p, h = GRAIN[nom]; k = 1 / (p * IN); teinte = None
    if genre == "grain":
        x = A.bruit(k, 3.0)
    elif genre == "brosse":                                  # stries de brossage : bruit tres etire
        X = A.xyz(); c = A.N("ShaderNodeCombineXYZ"); c.inputs[0].default_value = 0
        for i, q in enumerate((A.math("MULTIPLY", A.math("ADD", X[0], X[1]), .06), A.math("MULTIPLY", X[1], .06), X[2])):
            A.met(c.inputs[i], q)
        x = A.bruit(k, 3.0, 0, c.outputs[0])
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


def arbre_decor(m, d):
    """Plaque ou etiquette : image lue par la couche UV DECOR."""
    A = Arbre(m); u = A.N("ShaderNodeUVMap"); u.uv_map = "DECOR"; t = A.N("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(D, "decors", d["nom"] + ".png"), check_existing=True); t.interpolation = "Cubic"; t.extension = "EXTEND"; A.L(u.outputs[0], t.inputs[0])
    n = A.bruit(95, 5); r = A.math("ADD", d["rug"], A.math("MULTIPLY", A.math("SUBTRACT", n, .5), .10)); cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1])
    # sur une plaque metallique, l'encre n'est pas metallique
    lum = A.N("ShaderNodeRGBToBW"); A.L(t.outputs[0], lum.inputs[0]); A.L(A.math("MULTIPLY", A.plage(lum.outputs[0], .10, .35, 0, 1), float(d["met"])), cb.inputs[2]); A.fin(t.outputs[0], cb.outputs[0])


ORDRE = sorted(F) + ["decor_" + d["nom"] for d in DE.DECORS]
for m in bpy.data.materials:
    if m.name in F:
        arbre(m, F[m.name])
    elif m.name.startswith("decor_"):
        arbre_decor(m, next(d for d in DE.DECORS if d["nom"] == m.name[6:]))
    else:
        continue
    m.node_tree.nodes["NUMERO"].outputs[0].default_value = ((ORDRE.index(m.name) + 1) * 2 + .5) / 255


def image(nom, taille, genre):
    im = bpy.data.images.new(nom, taille, taille, alpha=False, float_buffer=genre == "flottant"); im.colorspace_settings.name = "sRGB" if genre == "srgb" else "Non-Color"
    im.generated_color = (.5, .5, 1, 1) if "normale" in nom else (1, 1, 1, 1) if nom.endswith("ao") else (0, 0, 0, 1); return im


def cuit(objs, im, mode, ech, marge=6):
    t = time.time()
    for o in bpy.data.objects:
        o.select_set(False)
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        nt = m.node_tree; nt.nodes["CIBLE"].image = im; nt.nodes.active = nt.nodes["CIBLE"]
        for l in list(nt.nodes["SORTIE"].inputs[0].links):
            nt.links.remove(l)
        if mode in ("COULEUR", "ORM", "POSITION", "FINITION"):
            nt.links.new(nt.nodes[mode].outputs[0], nt.nodes["EMISSION"].inputs[0]); nt.links.new(nt.nodes["EMISSION"].outputs[0], nt.nodes["SORTIE"].inputs[0])
        else:
            nt.links.new(nt.nodes["PBR"].outputs[0], nt.nodes["SORTIE"].inputs[0])
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; SC.cycles.samples = max(1, ech); SC.cycles.use_denoising = False
    b = SC.render.bake; b.use_clear = False; b.margin = max(1, marge // q) if marge else 0; b.margin_type = "EXTEND"; b.use_selected_to_active = False; b.target = "IMAGE_TEXTURES"
    if mode == "NORMALE":
        b.normal_space = "TANGENT"; b.normal_r, b.normal_g, b.normal_b = "POS_X", "NEG_Y", "POS_Z"       # convention DirectX de MSFS
    bpy.ops.object.bake(type={"NORMALE": "NORMAL", "AO": "AO"}.get(mode, "EMIT")); print("  cuit %-8s %-20s %3d objets  %.0f s (total %.0f s)" % (mode, im.name, len(objs), time.time() - t, time.time() - T0), flush=True)


def sauve(im):
    if im.is_float:
        a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); np.save(os.path.join(D, im.name + ".npy"), (a.reshape(im.size[1], im.size[0], 4)[..., :3] * 200 - 100).astype(np.float32))
    else:
        im.filepath_raw = os.path.join(D, im.name + ".png"); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)


def coins(objs):
    """UV et normale de tous les coins, ranges : temoin que la reunion des objets n'a rien change."""
    q = []
    for o in objs:
        m = o.data; u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers["UVMap"].data.foreach_get("uv", u); n = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get("vector", n); q.append(np.c_[np.round(u.reshape(-1, 2) * 65536), np.round(n.reshape(-1, 3), 2) + 0.0])
    q = np.vstack(q); return q[np.lexsort(q.T[::-1])]


def reunit(groupes):
    """Joint les objets de chaque groupe : une cuisson coute deux secondes de mise en place par objet, quelle que soit sa taille."""
    out = []; avant = coins([o for g in groupes for o in g])
    for g in groupes:
        for o in bpy.data.objects:
            o.select_set(False)
        for o in g:
            o.hide_set(False); o.select_set(True)
        bpy.context.view_layer.objects.active = g[0]
        if len(g) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; o.data.uv_layers["UVMap"].active_render = True; out.append(o)
    apres = coins(out); assert apres.shape == avant.shape and np.abs(apres - avant).max() < .03, "la reunion a change les normales ou les UV"
    return out


def groupes_loin(objs, d=.7):
    """Range les objets en groupes ou chacun est a plus de d pouces des autres : les noeuds d'arete et d'occlusion ne regardent que l'objet lui-meme, deux voisins doivent rester separes."""
    from mathutils.bvhtree import BVHTree
    P = {}; G = []
    for o in objs:
        c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); P[o] = (c, BVHTree.FromPolygons(c.tolist(), [tuple(p.vertices) for p in o.data.polygons]))
    def pres(a, b):
        r = d * IN
        for x, y in ((a, b), (b, a)):
            c = P[x][0]; k = P[y][0]; c = c[((c > k.min(0) - r) & (c < k.max(0) + r)).all(1)]
            if any(P[y][1].find_nearest(v, r)[0] is not None for v in c.tolist()):
                return True
        return False
    for o in sorted(objs, key=lambda o: -len(o.data.polygons)):
        g = next((g for g in G if not any(pres(o, x) for x in g)), None)
        G.append([o]) if g is None else g.append(o)
    return G


ls = SC.world.light_settings
for L in LETTRES:
    TOUT = [o for o in bpy.data.objects if o.type == "MESH"]; n, T = NOMS[L], TAILLE[L]; objs = [o for o in TOUT if o["atlas"] == L and len(o.data.polygons)]
    # ce qui projette de l'ombre ambiante : moteur et entourage sans le capot ; capot seul, avec le conduit d'admission
    for o in TOUT:
        moteur = o["groupe"] != "CAPOT"; o.hide_render = (not moteur if L in "MN" else moteur and o.name not in ("CONDUIT_ADMISSION", "TUYERE_ADMISSION", "CONDUIT_ECHAPPEMENT", "SORTIES_SEPARATEUR")) or o["atlas"] == "G"
    for mode, suf, genre, ech in (("COULEUR", "couleur", "srgb", 24), ("ORM", "orm", "lin", 24), ("NORMALE", "normale", "lin", 48), ("AO", "ao", "lin", 160)) + ((("POSITION", "position", "flottant", q), ("FINITION", "finition", "lin", q)) if L == "K" else ()):
        ls.distance = (3.0 if L in "MN" else 2.2) * IN
        if PASSES and mode not in PASSES:
            continue
        if L == "K":                                          # capot : cuisson par groupes, puis d'un seul tenant quand le voisinage ne compte pas ou compte en entier
            assert all(np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-6) for o in objs)
            if mode in ("COULEUR", "ORM", "NORMALE") and len(objs) > 12:
                objs = reunit(groupes_loin(objs)); print("  capot : %d groupes d'objets" % len(objs), flush=True)
            elif mode in ("AO", "POSITION", "FINITION") and len(objs) > 1:
                objs = reunit([objs])
        im = image(n + "_" + suf, T, genre); cuit(objs, im, mode, ech // q, 0 if L == "I" or mode == "POSITION" else 6); sauve(im)      # les panneaux du capot se touchent dans l'atlas : un debord ecraserait le bord du voisin
open(os.path.join(D, "finitions_ordre.txt"), "w", encoding="utf-8").write("\n".join(ORDRE))
print("cuisson finie en %.0f s" % (time.time() - T0))
