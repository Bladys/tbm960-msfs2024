# -*- coding: utf-8 -*-
"""Matieres du moteur, de son entourage et du capot : arbres de noeuds de Cycles, cuits par cuire_moteur.py, ou regardes tels quels par outils/matieres_video.py direct=1.

Valeurs : finitions.F, corrigees pour le seul moteur par finitions.MOTEUR (le train et l'helice gardent F). Coordonnees : l'attribut de sommet repos (position de la piece au repos, en metres), qui ne change ni quand les portes s'ouvrent ni quand les pieces
sont ecartees pour la cuisson ; et la couche POUCES : u, tour du tube en pouces (100 de plus par troncon), v, longueur en pouces : brossage, tresses et filets suivent ainsi le tube."""
import os, math
import bpy
import numpy as np
from finitions import F as _F, MOTEUR as _M
import decors as DE

IN = .0254; F = {**_F, **_M}
# rayon d'arete en pouces quand il differe de .040
ARRONDI_PLUS = {"olive_porte": .18}      # l'epaule des nervures des portes a un rayon de .25 in : usure visible sur toute leur longueur (v934, v877)
ARRONDI = {"fonte_grise": .07, "fonte_sombre": .06, "alu_coule": .06, "visserie": .022, "cable_blanc": .02, "gaine_noire": .02, "grille": .01, "capot_ext": .03, "composite_int": .06, "levre_polie": .03, "levre_interieure": .02, "tole_polie": .03, "composite_tisse": .03, "echappement": .03, "silicone_rouge": .03,
           "composite_semelle": .03, "fonte_reducteur": .07, "nylon_beige": .025, "inox_tube": .03, "inox_soudure": .02, "champagne": .035, "silicone_gaine": .03, "alu_barre": .025, "vert_crochet": .03, "gaine_rayee": .02, "thermo_gris": .02, "tresse_metal": .015, "vernis_rose": .012, "cadmium": .015}
# micro-relief : genre, taille du motif en pouces, hauteur en pouces.  fil : stries de brossage le long du tube ; veine : longs traits de brosse dans la longueur d'une plaque (u de ses UV) ou autour d'un corps tourne ; natte : tresse croisee a 45 degres autour du tube
GRAIN = {"fonte_grise": ("grain", .13, .0040), "fonte_sombre": ("grain", .12, .0036), "alu_coule": ("grain", .06, .0024), "alu_sable": ("grain", .05, .0022), "noir_mat": ("grain", .10, .0014), "peinture_blanche": ("grain", .55, .0006), "treillis": ("maille", .24, .0150), "isolant_alu": ("froisse", 1.1, .020),
         "beige_brosse": ("fil", .055, .0010), "champagne": ("veine", .11, .0011), "silicone_gaine": ("grain", 1.5, .0150), "vernis_rose": ("grain", .10, .0060), "inox_tube": ("fil", .055, .0004), "inox": ("fil", .055, .0005), "inox_poli": ("fil", .055, .0003), "inox_bleui": ("fil", .055, .0003), "alu_barre": ("fil", .050, .0005), "acier_usine": ("fil", .050, .0005), "alu_brut": ("fil", .050, .0005),
         "tresse_verte": ("natte", .085, .0085), "gaine_verte": ("natte", .075, .0070), "tresse_metal": ("natte", .070, .0070), "manchon_rouge": ("grain", .60, .0010), "manchon_rose": ("grain", .60, .0010), "ruban_brun": ("grain", .35, .0030), "composite_int": ("grain", .30, .0040), "composite_tisse": ("toile", .10, .0040),
         "composite_noir": ("grain", .25, .0030), "composite_semelle": ("toile", .10, .0040), "olive_porte": ("grain", .28, .0030), "primaire_vert": ("grain", .16, .0010), "primaire_charniere": ("grain", .16, .0010), "primaire_orange": ("grain", .16, .0012), "vert_crochet": ("grain", .16, .0010), "cloison": ("grain", 1.4, .0040),
         "plenum_beige": ("grain", .40, .0012), "silicone_rouge": ("grain", .45, .0010), "gris_radiateur": ("grain", .12, .0015), "fonte_reducteur": ("grain", .13, .0040), "nylon_beige": ("grain", .20, .0008), "patin_beige": ("grain", .25, .0010)}
STRIES = {"fil": (.09, .13)}                             # part de couleur et de rugosite portee par les stries


class Arbre:
    """Petite aide a l'ecriture des noeuds."""

    def __init__(self, m):
        m.use_nodes = True; self.nt = m.node_tree; self.nt.nodes.clear(); self.L = self.nt.links.new; a = self.N("ShaderNodeAttribute"); a.attribute_name = "repos"; self.tc = a.outputs["Vector"]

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

    def uv(self, couche):
        u = self.N("ShaderNodeUVMap"); u.uv_map = couche; s = self.N("ShaderNodeSeparateXYZ"); self.L(u.outputs[0], s.inputs[0]); return s.outputs[0], s.outputs[1]

    def vecteur(self, *x):
        c = self.N("ShaderNodeCombineXYZ")
        for i, v in enumerate(x):
            self.met(c.inputs[i], v)
        return c.outputs[0]

    def fin(self, coul, orm, normale=None):
        """Sorties communes : COULEUR, ORM, POSITION, FINITION, EMISSION, PBR, BOUCHE, SORTIE, CIBLE."""
        em = self.N("ShaderNodeEmission"); em.name = "EMISSION"; pr = self.N("ShaderNodeBsdfPrincipled"); pr.name = "PBR"
        if normale is not None:
            self.L(normale, pr.inputs["Normal"])
        self.N("ShaderNodeOutputMaterial").name = "SORTIE"; im = self.N("ShaderNodeTexImage"); im.name = "CIBLE"; self.nt.nodes.active = im; im.select = True
        for nom, s in (("COULEUR", coul), ("ORM", orm)):
            r = self.N("NodeReroute"); r.name = nom; self.L(s, r.inputs[0])
        # position de repos en pouces ramenee entre 0 et 1 : (valeur + 100) / 200
        X = self.xyz(); c = self.N("ShaderNodeCombineXYZ")
        for i in range(3):
            self.L(self.math("ADD", self.math("MULTIPLY", X[i], 1 / IN / 200), .5), c.inputs[i])
        r = self.N("NodeReroute"); r.name = "POSITION"; self.L(c.outputs[0], r.inputs[0])
        v = self.N("ShaderNodeCombineColor")
        for i, n in enumerate(("NUMERO", "CENTAINE")):
            k = self.N("ShaderNodeValue"); k.name = n; self.L(k.outputs[0], v.inputs[i])
        r = self.N("NodeReroute"); r.name = "FINITION"; self.L(v.outputs[0], r.inputs[0])
        # part du ciel bouchee par le dos d'une surface : un point enfoui dans une autre piece ne voit que cela
        g = self.N("ShaderNodeNewGeometry"); d = self.N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); e = self.N("ShaderNodeEmission"); b = self.N("ShaderNodeMixShader"); b.name = "BOUCHE"; self.L(g.outputs["Backfacing"], b.inputs[0]); self.L(d.outputs[0], b.inputs[1]); self.L(e.outputs[0], b.inputs[2])


def relief(A, nom):
    """(normale, hauteur entre 0 et 1, teinte qui multiplie la couleur ou None)"""
    genre, p, h = GRAIN[nom]; k = 1 / (p * IN); teinte = None; ma = A.math
    if genre == "grain":
        x = A.bruit(k, 3.0)
    elif genre == "fil":                                     # stries fines dans le sens du tube, longues de quelques pouces, sur des bandes plus larges
        u, v = A.uv("POUCES"); x = ma("ADD", ma("MULTIPLY", A.bruit(1.0, 2.0, 0, A.vecteur(ma("MULTIPLY", u, 1 / p), ma("MULTIPLY", v, .30), 0.0)), .65), ma("MULTIPLY", A.bruit(1.0, 2.0, 0, A.vecteur(ma("MULTIPLY", u, .28 / p), ma("MULTIPLY", v, .12), 7.0)), .35)); x = A.plage(x, .28, .72, 0, 1); teinte = A.plage(x, 0, 1, 1 - STRIES["fil"][0], 1 + STRIES["fil"][0])
    elif genre == "veine":                                   # veine de bois : traits longs de deux a quatre pouces, au pas de p, plus sombres que le fond
        u, v = A.uv("POUCES"); x = A.bruit(1.0, 3.0, .35, A.vecteur(ma("MULTIPLY", u, .32), ma("MULTIPLY", v, 1 / p), 3.0)); y = A.bruit(1.0, 2.0, 0, A.vecteur(ma("MULTIPLY", u, .9), ma("MULTIPLY", v, 3.6 / p), 11.0)); x = ma("ADD", ma("MULTIPLY", A.plage(x, .36, .62, 0, 1), .72), ma("MULTIPLY", A.plage(y, .3, .7, 0, 1), .28)); teinte = A.plage(x, 0, 1, .60, 1.12)
    elif genre in ("toile", "natte"):                        # fils dessus dessous : dans la trame posee a la construction, ou croises a 45 degres autour du tube
        if genre == "toile":
            X = [ma("DIVIDE", s, p) for s in A.uv("TISSU")]
        else:
            u, v = A.uv("POUCES"); X = [ma("DIVIDE", ma("ADD", u, v), p * 1.414), ma("DIVIDE", ma("SUBTRACT", u, v), p * 1.414)]
        pair = ma("ABSOLUTE", ma("MODULO", ma("ADD", ma("FLOOR", X[0]), ma("FLOOR", X[1])), 2.0))
        c_ = [ma("SUBTRACT", 1.0, ma("MULTIPLY", ma("POWER", ma("ABSOLUTE", ma("SUBTRACT", ma("FRACT", v), .5)), 2.0), 4.0)) for v in X]; x = ma("ADD", ma("MULTIPLY", pair, c_[0]), ma("MULTIPLY", ma("SUBTRACT", 1.0, pair), c_[1]))
        teinte = ma("MULTIPLY", A.plage(x, 0, .8, .35, 1.0), A.plage(pair, 0, 1, .62, 1.30)) if genre == "toile" else ma("MULTIPLY", A.plage(x, 0, .8, .42, 1.12), A.plage(pair, 0, 1, .86, 1.12))
    elif genre == "froisse":
        v = A.N("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = k; A.L(A.tc, v.inputs["Vector"]); x = ma("ADD", A.plage(v.outputs["Distance"], 0, .35, 0, 1), ma("MULTIPLY", A.bruit(k * 3, 4, 1.2), .6))
    else:                                                    # maille d'un treillis
        X = A.xyz(); w = 2 * math.pi * k; a = ma("ADD", ma("ADD", X[0], X[1]), X[2]); b = ma("SUBTRACT", ma("ADD", X[0], X[1]), X[2]); s = ma("ABSOLUTE", ma("SINE", ma("MULTIPLY", a, w / 2))); t = ma("ABSOLUTE", ma("SINE", ma("MULTIPLY", b, w / 2)))
        x = ma("SUBTRACT", 1.0, ma("MINIMUM", ma("MULTIPLY", s, 2.2), ma("MULTIPLY", t, 2.2), borne=True)); teinte = A.plage(x, 0, .7, .50, 1.0)
    b = A.N("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = h * IN; A.L(x, b.inputs["Height"]); return b.outputs["Normal"], x, teinte


def arbre(m, p):
    """Finition : couleur modulee par bruit, usure des aretes saillantes, crasse des creux, micro-relief."""
    coul, rug, met, vc, vr, (cu, fu), cr = p[:7]; A = Arbre(m); ma = A.math
    n1, n2, n3 = A.bruit(13, 5, .6), A.bruit(95, 6), A.bruit(420, 3); ray = ARRONDI_PLUS.get(m.name, ARRONDI.get(m.name, .040)) * IN
    geo = A.N("ShaderNodeNewGeometry"); bv = A.N("ShaderNodeBevel"); bv.samples = 10; bv.inputs["Radius"].default_value = ray
    vm = A.N("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; A.L(geo.outputs["Normal"], vm.inputs[0]); A.L(bv.outputs["Normal"], vm.inputs[1]); arete = A.plage(vm.outputs["Value"], .995, .90, 0, 1)
    ao = A.N("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.only_local = True; ao.inputs["Distance"].default_value = .55 * IN; occ = ao.outputs["AO"]
    dd = A.N("ShaderNodeAmbientOcclusion"); dd.samples = 10; dd.only_local = True; dd.inside = True; dd.inputs["Distance"].default_value = .14 * IN; saillant = A.plage(dd.outputs["AO"], .97, .80, 0, 1)
    var = ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n1, .5), .8), ma("MULTIPLY", ma("SUBTRACT", n2, .5), .7))
    c = A.mix(1.0, coul, A.plage(var, -.5, .5, 1 - vc, 1 + vc), "MULTIPLY") if vc else A.mix(0.0, coul, coul); norm = bv.outputs["Normal"]; strie = None
    if m.name == "gaine_rayee":                              # deux filets blancs le long du cable
        u, _ = A.uv("PART"); f = ma("ADD", *[ma("MULTIPLY", ma("GREATER_THAN", u, a), ma("LESS_THAN", u, b)) for a, b in ((.20, .24), (.55, .59))], borne=True); c = A.mix(f, c, (.60, .60, .585))
    if m.name in GRAIN:
        nb, h, teinte = relief(A, m.name); b2 = A.N("ShaderNodeBevel"); b2.samples = 10; b2.inputs["Radius"].default_value = ray; A.L(nb, b2.inputs["Normal"]); norm = b2.outputs["Normal"]; strie = h if GRAIN[m.name][0] == "fil" else None
        if teinte is not None:
            c = A.mix(1.0, c, teinte, "MULTIPLY")
    usure = ma("MULTIPLY", ma("MULTIPLY", ma("MULTIPLY", arete, saillant), A.plage(occ, .55, .85, 0, 1)), A.plage(ma("ADD", n2, ma("MULTIPLY", n3, .35)), .52, .78, 0, fu)); c = A.mix(usure, c, cu)
    sale = ma("MULTIPLY", A.plage(occ, .30, .92, 1, 0), A.plage(n1, .25, .7, .55 * cr * 1.6, cr * 1.6), borne=True); c = A.mix(sale, c, tuple(x * .28 + .006 for x in coul))
    r = ma("ADD", rug, ma("MULTIPLY", ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n2, .5), 1.2), ma("MULTIPLY", ma("SUBTRACT", n1, .5), .8)), vr * 2))
    if strie is not None:
        r = ma("ADD", r, ma("MULTIPLY", ma("SUBTRACT", strie, .5), STRIES["fil"][1]))
    r = ma("ADD", ma("SUBTRACT", r, ma("MULTIPLY", usure, .10)), ma("MULTIPLY", sale, .22)); r = ma("MINIMUM", ma("MAXIMUM", r, .05), .95)
    mt = ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", 1.0, ma("MULTIPLY", sale, .55)), float(met)), ma("MULTIPLY", usure, .8 if max(cu) > .3 else 0.0))
    cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1]); A.L(mt, cb.inputs[2]); A.fin(c, cb.outputs[0], norm)


def arbre_decor(m, d, dossier):
    """Plaque ou etiquette : image lue par la couche UV DECOR."""
    A = Arbre(m); u = A.N("ShaderNodeUVMap"); u.uv_map = "DECOR"; t = A.N("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(dossier, "decors", d["nom"] + ".png"), check_existing=True); t.interpolation = "Cubic"; t.extension = "EXTEND"; A.L(u.outputs[0], t.inputs[0])
    n = A.bruit(95, 5); r = A.math("ADD", d["rug"], A.math("MULTIPLY", A.math("SUBTRACT", n, .5), .10)); cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1])
    # sur une plaque metallique, l'encre n'est pas metallique
    lum = A.N("ShaderNodeRGBToBW"); A.L(t.outputs[0], lum.inputs[0]); A.L(A.math("MULTIPLY", A.plage(lum.outputs[0], .10, .35, 0, 1), float(d["met"])), cb.inputs[2]); A.fin(t.outputs[0], cb.outputs[0])


def ordre():
    """Numeros des finitions : celles du capot d'abord, sa carte des numeros n'a que 126 valeurs ; les autres planches ont une seconde couleur pour les centaines."""
    O = sorted(F) + ["decor_" + d["nom"] for d in DE.DECORS]; K = {q.material.name for o in bpy.data.objects if o.type == "MESH" and o.get("atlas") == "K" for q in o.material_slots if q.material}; O.sort(key=lambda n: (n not in K, n)); assert len(K) < 126; return O


def pose_matieres(dossier):
    """Donne leur arbre a toutes les matieres du fichier ouvert ; rend la liste ordonnee des finitions."""
    O = ordre(); inconnues = {(q.material.name, o.name) for o in bpy.data.objects if o.type == "MESH" and "atlas" in o for q in o.material_slots if q.material and q.material.name not in F and not q.material.name.startswith("decor_")}
    assert not inconnues, "matieres inconnues (a ajouter dans finitions.MOTEUR) : %s" % sorted(inconnues)
    for m in bpy.data.materials:
        if m.name in F:
            arbre(m, F[m.name])
        elif m.name.startswith("decor_"):
            arbre_decor(m, next(d for d in DE.DECORS if d["nom"] == m.name[6:]), dossier)
        else:
            continue
        i = O.index(m.name); m.node_tree.nodes["NUMERO"].outputs[0].default_value = ((i % 126 + 1) * 2 + .5) / 255; m.node_tree.nodes["CENTAINE"].outputs[0].default_value = (i // 126 * 50 + 25.5) / 255
    return O


def repos(me, co=None):
    """Attribut repos : position de chaque sommet, piece au repos."""
    a = me.attributes.get("repos") or me.attributes.new("repos", "FLOAT_VECTOR", "POINT")
    if co is None:
        co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    a.data.foreach_set("vector", np.asarray(co, np.float32).ravel())
