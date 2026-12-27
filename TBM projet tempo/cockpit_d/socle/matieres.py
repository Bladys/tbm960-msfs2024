# -*- coding: utf-8 -*-
"""matieres.py : finitions du poste. Une finition = une matiere Blender du meme nom, avec ses noeuds de rendu et de cuisson.

F[nom] = (sRVB 0-255, rugosite, metal, variation de couleur, variation de rugosite, (sRVB usure, force), salete des creux, (genre de grain, taille mm, hauteur mm) ou None, libelle)
Couleurs : faits_photos ch. 4 ramenees en lumiere neutre [M], le reste [E]. Bornes de la consigne : sRVB 18 a 235."""
import math, os
import bpy
import numpy as np

F = {
    # toles et plaques
    "planche": ((45, 46, 49), .62, 0, .06, .05, ((92, 92, 94), .22), .20, ("grain", .22, .010), "peinture anthracite mate a grain tres fin"),
    "planche_satin": ((40, 40, 44), .48, 0, .05, .05, ((88, 88, 92), .22), .18, ("grain", .30, .006), "peinture anthracite satinee (panneau superieur)"),
    "fond_joint": ((20, 20, 21), .85, 0, .05, .03, ((30, 30, 30), 0), .10, None, "joint noir entre deux plaques"),
    "plastique_anthracite": ((44, 45, 47), .58, 0, .06, .05, ((80, 80, 82), .20), .22, ("grain", .55, .030), "plastique moule grene"),
    "console_grain": ((34, 35, 34), .60, 0, .06, .05, ((76, 76, 76), .20), .25, ("grain", .70, .035), "habillage de console, grain moyen"),
    "peinture_satinee": ((30, 30, 32), .42, 0, .06, .05, ((92, 92, 94), .28), .18, ("grain", .35, .005), "peinture noire satinee"),
    "noir_satin": ((27, 27, 29), .42, 0, .08, .05, ((78, 78, 80), .22), .18, ("grain", .28, .004), "plastique noir satine"),
    "noir_mat": ((26, 26, 27), .74, 0, .08, .05, ((62, 62, 62), .20), .18, ("grain", .25, .008), "plastique noir mat"),
    "noir_brillant": ((20, 20, 21), .15, 0, .05, .04, ((60, 60, 60), .10), .10, None, "plastique noir brillant"),
    "alu_anodise_noir": ((30, 30, 32), .36, .25, .08, .06, ((150, 150, 152), .45), .18, ("brosse", .05, .0015), "aluminium anodise noir"),
    "cadre_garmin": ((56, 57, 60), .66, 0, .07, .05, ((96, 96, 98), .18), .20, ("grain", .40, .024), "cadre granite des ecrans Garmin"),
    "touche_garmin": ((34, 34, 36), .55, 0, .06, .05, ((74, 74, 76), .20), .18, ("grain", .30, .008), "touche Garmin en caoutchouc dur"),
    "dalle_eteinte": ((18, 19, 23), .07, 0, 0, .02, ((18, 18, 18), 0), 0, None, "dalle d'ecran eteinte"),
    "tete_disj": ((28, 28, 29), .40, 0, .06, .05, ((84, 84, 84), .25), .15, None, "tete de disjoncteur"),
    # metaux
    "alu_satine": ((206, 206, 206), .30, 1, .03, .06, ((230, 230, 230), .25), .15, ("brosse", .06, .0012), "aluminium satine"),
    "alu_peint_gris": ((186, 190, 197), .46, 0, .04, .05, ((205, 205, 205), .25), .18, ("grain", .30, .004), "tige de manette, gris clair mat"),
    "chrome": ((225, 225, 226), .09, 1, .01, .03, ((232, 232, 232), .1), .08, None, "chrome"),
    "acier": ((186, 184, 180), .30, 1, .05, .07, ((222, 221, 219), .35), .25, ("brosse", .05, .0010), "acier inoxydable"),
    "acier_zingue": ((178, 176, 170), .36, 1, .07, .08, ((215, 214, 210), .35), .30, None, "acier zingue gris clair"),
    "laiton": ((208, 176, 110), .30, 1, .06, .07, ((232, 208, 150), .35), .30, None, "laiton"),
    "bronze_noirci": ((74, 62, 52), .40, .85, .14, .08, ((176, 128, 88), .55), .25, None, "visserie bronze noirci, tete patinee cuivre"),
    # plastiques de couleur, elastomeres
    "caoutchouc": ((29, 29, 30), .80, 0, .08, .05, ((48, 48, 48), .18), .18, ("grain", .45, .018), "caoutchouc"),
    "blanc_poussoir": ((226, 226, 222), .34, 0, .01, .03, ((230, 230, 228), .0), .10, None, "pastille blanche des poussoirs"),
    "anneau_blanc": ((198, 199, 203), .34, 0, .01, .03, ((205, 205, 205), .0), .06, None, "anneau lumineux eteint"),
    "serigraphie": ((206, 205, 206), .55, 0, .02, .03, ((190, 190, 190), .0), .05, None, "encre blanche"),
    "rouge_garde": ((140, 20, 30), .46, 0, .08, .06, ((190, 72, 70), .25), .22, ("grain", .45, .020), "garde rouge bordeaux granitee"),
    "rouge_dump": ((214, 44, 52), .38, 0, .05, .05, ((228, 92, 90), .2), .18, None, "cadre rouge de DUMP"),
    "orange_barre": ((222, 142, 42), .38, 0, .04, .05, ((230, 176, 96), .2), .15, None, "bagues orange de la barre de coupure"),
    "orange_rouge": ((214, 72, 34), .42, 0, .04, .05, ((226, 118, 82), .2), .15, None, "manchon rouge orange d'AP / TRIMS"),
    "rouge_poussoir": ((172, 40, 48), .34, 0, .04, .04, ((198, 90, 90), .15), .12, None, "poussoir DISPLAY BACKUP"),
    "rouge_vif": ((206, 24, 40), .40, 0, .04, .05, ((222, 90, 90), .2), .12, None, "rouge vif (extincteur, etiquettes)"),
    "rouge_collerette": ((196, 30, 42), .42, 0, .04, .05, ((214, 90, 90), .2), .15, None, "collerette rouge (FADEC)"),
    "bleu_collerette": ((32, 92, 140), .42, 0, .04, .05, ((90, 140, 176), .2), .15, None, "collerette bleue (RUD TRIM)"),
    "blanc_collerette": ((214, 214, 208), .42, 0, .03, .05, ((222, 222, 218), .1), .20, None, "collerette blanche (LDG GEAR)"),
    "vert_collerette": ((44, 112, 84), .42, 0, .04, .05, ((100, 150, 128), .2), .15, None, "collerette verte (MASTER)"),
    "verre_vert": ((26, 52, 36), .16, 0, .03, .03, ((40, 60, 48), 0), .05, None, "voyant vert eteint"), "verre_rouge": ((126, 14, 26), .22, 0, .03, .03, ((140, 40, 46), 0), .05, None, "voyant rouge eteint"), "verre_ambre": ((150, 56, 24), .22, 0, .03, .03, ((160, 80, 50), 0), .05, None, "voyant ambre eteint"), "verre_gris": ((104, 102, 104), .25, 0, .03, .03, ((110, 110, 110), 0), .05, None, "voyant gris eteint (GEAR UNSAFE)"),
    # garnissage
    "similicuir_noir": ((31, 31, 33), .60, 0, .07, .05, ((60, 60, 61), .18), .22, ("cuir", 1.3, .110), "similicuir noir de la casquette"),
    "cuir_noir": ((32, 31, 31), .46, 0, .07, .06, ((66, 64, 62), .20), .22, ("cuir", 1.6, .120), "cuir noir des volants"),
    "cuir_beige": ((206, 194, 178), .48, 0, .05, .06, ((214, 204, 190), .15), .28, ("cuir", 1.8, .130), "cuir beige des sieges"),
    "garniture_beige": ((198, 183, 162), .56, 0, .04, .05, ((208, 196, 178), .12), .24, ("cuir", 1.1, .060), "garniture beige des flancs"),
    "garniture_creme": ((210, 204, 190), .60, 0, .03, .04, ((216, 212, 200), .10), .20, ("cuir", .9, .040), "garniture creme du plafond"),
    "couture": ((190, 178, 160), .70, 0, .05, .05, ((200, 190, 174), .1), .25, ("torsade", .55, .080), "fil de couture beige"), "couture_noire": ((38, 38, 39), .70, 0, .05, .05, ((60, 60, 60), .1), .20, ("torsade", .55, .080), "fil de couture noir"),
    "moquette": ((106, 88, 71), .93, 0, .22, .04, ((122, 104, 86), .10), .30, ("moquette", 2.4, .900), "moquette brune"), "sangle": ((58, 58, 60), .78, 0, .06, .05, ((90, 90, 90), .12), .20, ("toile", 1.6, .160), "sangle tissee"),
    "encre_noire": ((22, 22, 23), .50, 0, .03, .04, ((60, 60, 60), .1), .05, None, "encre noire"), "etiquette_jaune": ((206, 184, 24), .42, 0, .03, .04, ((214, 200, 90), .1), .10, None, "etiquette jaune")}
LISSE = {"noir_brillant", "chrome", "dalle_eteinte", "verre_vert", "verre_rouge", "verre_ambre", "verre_gris"}


def lin(c):
    """sRVB 0-255 -> lineaire."""
    x = np.asarray(c, float) / 255; return tuple(np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).tolist())


class Arbre:
    def __init__(self, m):
        if not m.node_tree: m.use_nodes = True
        self.nt = m.node_tree; self.nt.nodes.clear(); self.L = self.nt.links.new; self.tc = self.N("ShaderNodeTexCoord").outputs["Object"]

    def N(self, t): return self.nt.nodes.new(t)

    def met(self, s, v):
        if hasattr(v, "links"): self.L(v, s)
        else: s.default_value = v if not hasattr(v, "__len__") else (tuple(v[:3]) + ((1,) if len(s.default_value) == 4 else ()))

    def bruit(self, ech, det=3.0, dist=0.0, vec=None):
        n = self.N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist; self.L(vec or self.tc, n.inputs["Vector"]); return n.outputs["Factor"] if "Factor" in n.outputs else n.outputs["Fac"]

    def math(self, op, a, b=0.0, c=None, borne=False):
        n = self.N("ShaderNodeMath"); n.operation = op; n.use_clamp = borne
        for i, x in enumerate((a, b, c)):
            if x is not None: self.met(n.inputs[i], x)
        return n.outputs[0]

    def plage(self, x, a, b, c, d):
        n = self.N("ShaderNodeMapRange"); n.clamp = True; self.met(n.inputs[0], x)
        for i, v in enumerate((a, b, c, d)): n.inputs[i + 1].default_value = v
        return n.outputs[0]

    def mix(self, f, a, b, typ="MIX"):
        n = self.N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = typ; ent = [s for s in n.inputs if s.type == "RGBA"]; fac = [s for s in n.inputs if s.type == "VALUE"][0]
        for s, v in ((fac, f), (ent[0], a), (ent[1], b)): self.met(s, v)
        return [s for s in n.outputs if s.type == "RGBA"][0]

    def etire(self, v):
        n = self.N("ShaderNodeMapping"); n.vector_type = "POINT"; n.inputs["Scale"].default_value = v; self.L(self.tc, n.inputs["Vector"]); return n.outputs[0]


def grain(A, genre, p, h):
    """Hauteur du micro-relief (0..1 environ) et teinte eventuelle. p, h en mm."""
    k = 1000 / p
    if genre == "grain": return A.bruit(k, 3.0), None
    if genre == "brosse": return A.bruit(1.0, 2.0, 0, A.etire((k * .02, k, k * .02))), None
    if genre in ("cuir", "moquette"):
        d = A.N("ShaderNodeVectorMath"); d.operation = "ADD"; n = A.N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = k * .6; A.L(A.tc, n.inputs["Vector"]); s = A.N("ShaderNodeVectorMath"); s.operation = "SCALE"; s.inputs[3].default_value = .55 / k; A.L(n.outputs["Color"], s.inputs[0]); A.L(A.tc, d.inputs[0]); A.L(s.outputs[0], d.inputs[1])
        v = A.N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = k; A.L(d.outputs[0], v.inputs["Vector"])
        if genre == "cuir": v.feature = "DISTANCE_TO_EDGE"; x = A.plage(v.outputs["Distance"], 0, .16, 0, 1); x = A.math("SUBTRACT", A.math("MULTIPLY", A.math("POWER", x, .6), .8), A.math("MULTIPLY", A.bruit(k * 5, 2), -.25)); return x, A.plage(x, 0, .7, .80, 1.0)
        x = A.math("ADD", A.math("SUBTRACT", 1.0, v.outputs["Distance"]), A.math("MULTIPLY", A.bruit(k * 5, 3), .7)); return x, A.plage(x, .55, 1.25, .45, 1.15)
    X = A.N("ShaderNodeSeparateXYZ"); A.L(A.tc, X.inputs[0]); w = math.pi * k; s_ = lambda e: A.math("ABSOLUTE", A.math("SINE", e))
    if genre == "torsade": return s_(A.math("MULTIPLY", A.math("ADD", A.math("ADD", X.outputs[0], X.outputs[1]), X.outputs[2]), w)), None
    a, b = s_(A.math("MULTIPLY", A.math("ADD", X.outputs[0], A.math("ADD", X.outputs[1], X.outputs[2])), w)), s_(A.math("MULTIPLY", A.math("SUBTRACT", X.outputs[0], A.math("ADD", X.outputs[1], X.outputs[2])), w)); x = A.math("MULTIPLY", a, b); return x, A.plage(x, 0, .6, .60, 1.0)


def noeuds(m, p, fin=False):
    """Noeuds d'une finition. fin=False : images de travail, rapide. fin=True : aretes adoucies par le noeud Biseau (tres lent au processeur, un gros plan au plus). fin="cuisson" : grains lus dans l'attribut "loc" et masques d'usure."""
    coul, rug, met, vc, vr = p[:5]; gr = p[7]; coul = lin(coul); A = Arbre(m); cuit = fin == "cuisson"
    if cuit: a = A.N("ShaderNodeAttribute"); a.attribute_name = "loc"; A.tc = a.outputs["Vector"]
    ma = A.math; n1, n2 = A.bruit(28, 3, .5), A.bruit(170, 4); var = ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n1, .5), .9), ma("MULTIPLY", ma("SUBTRACT", n2, .5), .7)); c = A.mix(1.0, coul, A.plage(var, -.5, .5, 1 - vc, 1 + vc), "MULTIPLY"); norm = None
    if gr:
        x, teinte = grain(A, *gr); b = A.N("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = gr[2] * .001; A.L(x, b.inputs["Height"]); norm = b.outputs["Normal"]
        if teinte is not None: c = A.mix(1.0, c, teinte, "MULTIPLY")
        if m.name == "planche": c = A.mix(A.plage(A.bruit(5200, 1), .74, .80, 0, .35), c, lin((120, 121, 124)))      # petites paillettes vues de pres
    r = ma("ADD", rug, ma("MULTIPLY", ma("ADD", ma("SUBTRACT", n2, .5), ma("MULTIPLY", ma("SUBTRACT", n1, .5), .8)), vr * 2)); r = ma("MINIMUM", ma("MAXIMUM", r, .05), .96); mt = float(met); mq = None
    if fin:
        bv = A.N("ShaderNodeBevel"); bv.samples = 2 if cuit else 6; bv.inputs["Radius"].default_value = .00018 if not gr or gr[0] != "moquette" else .0005
        if norm is not None: A.L(norm, bv.inputs["Normal"])
        norm = bv.outputs["Normal"]
    if cuit:                                             # R : aretes saillantes ; V et B : bruits qui decoupent l'usure et la salete
        dd = A.N("ShaderNodeAmbientOcclusion"); dd.samples = 1; dd.only_local = True; dd.inside = True; dd.inputs["Distance"].default_value = .0014; k = A.N("ShaderNodeCombineColor"); A.L(ma("SUBTRACT", 1.0, dd.outputs["AO"]), k.inputs[0]); A.L(n2, k.inputs[1]); A.L(n1, k.inputs[2]); mq = k.outputs[0]
    cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1]); A.met(cb.inputs[2], mt); sorties(A, c, cb.outputs[0], norm, r, mt, mq); return A


def sorties(A, c, orm, norm, r, mt, masques=None):
    pr = A.N("ShaderNodeBsdfPrincipled"); pr.name = "PBR"; A.met(pr.inputs["Base Color"], c); A.met(pr.inputs["Roughness"], r); A.met(pr.inputs["Metallic"], mt)
    if norm is not None: A.L(norm, pr.inputs["Normal"])
    s = A.N("ShaderNodeOutputMaterial"); s.name = "SORTIE"; A.L(pr.outputs[0], s.inputs[0]); em = A.N("ShaderNodeEmission"); em.name = "EMISSION"; im = A.N("ShaderNodeTexImage"); im.name = "CIBLE"; A.nt.nodes.active = im
    for nom, x in (("COULEUR", c), ("ORM", orm), ("MASQUES", masques)):
        if x is None: continue
        if not hasattr(x, "links"): v = A.N("ShaderNodeRGB"); v.outputs[0].default_value = tuple(x[:3]) + (1,); x = v.outputs[0]
        q = A.N("NodeReroute"); q.name = nom; A.L(x, q.inputs[0])


def habille(fin=False, seulement=None):
    """Donne ses noeuds a chaque finition presente dans le fichier (fin : voir noeuds). Rend les noms inconnus."""
    inconnus = []
    for m in bpy.data.materials:
        if m.name in F:
            if seulement is None or m.name in seulement: noeuds(m, F[m.name], fin); m.diffuse_color = (*lin(F[m.name][0]), 1)
        elif m.name == "CKP_VERRE": verre(m)
        elif m.name.startswith("TBM960_ECRAN"): ecran(m)
        elif not m.name.startswith("CKP_") and m.users: inconnus.append(m.name)
    if inconnus: print("finitions inconnues :", sorted(inconnus), "- ajoutez-les avec matieres.ajoute(...)", flush=True)
    return inconnus


def ajoute(nom, srvb, rug, met=0, vc=.05, vr=.05, usure=None, sale=.18, grain_=None, libelle=""):
    """Finition propre a une zone."""
    F[nom] = (tuple(srvb), rug, met, vc, vr, usure or (tuple(min(235, v + 40) for v in srvb), .2), sale, grain_, libelle or nom)


def verre(m, teinte=(18, 19, 22), force=.10):
    """Vitre fine : reflets nets, presque transparente."""
    A = Arbre(m); g = A.N("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value = (*lin(teinte), 1); g.inputs["Roughness"].default_value = .04; t = A.N("ShaderNodeBsdfTransparent"); f = A.N("ShaderNodeFresnel"); f.inputs[0].default_value = 1.5; x = A.N("ShaderNodeMixShader"); A.L(A.math("ADD", f.outputs[0], force), x.inputs[0]); A.L(t.outputs[0], x.inputs[1]); A.L(g.outputs[0], x.inputs[2]); s = A.N("ShaderNodeOutputMaterial"); s.name = "SORTIE"; A.L(x.outputs[0], s.inputs[0]); m.diffuse_color = (*lin(teinte), .2)


def ecran(m, force=1.0):
    """Ecran : la page du G3000 (cockpit_d/g3000/captures/<matiere>.png si elle existe), sinon une vitre noire eteinte."""
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "g3000", "captures", m.name + ".png"); A = Arbre(m); g = A.N("ShaderNodeBsdfPrincipled"); g.name = "PBR"; g.inputs["Base Color"].default_value = (.004, .004, .005, 1); g.inputs["Roughness"].default_value = .16
    if os.path.exists(f): t = A.N("ShaderNodeTexImage"); t.image = image(f, True); t.extension = "EXTEND"; A.L(t.outputs[0], g.inputs["Emission Color"]); g.inputs["Emission Strength"].default_value = force
    s = A.N("ShaderNodeOutputMaterial"); s.name = "SORTIE"; A.L(g.outputs[0], s.inputs[0])


def image(chemin, srgb):
    im = bpy.data.images.load(chemin, check_existing=True); im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; im.reload(); return im


def texturee(nom, dossier, grain=None):
    """Matiere finale CKP_* lue dans ses trois cartes (couleur ; occlusion, rugosite, metal ; normale DirectX), pour voir la forme basse comme dans le jeu."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom); A = Arbre(m); T = []
    for suf, s in (("ALBD", True), ("COMP", False), ("NORM", False)): t = A.N("ShaderNodeTexImage"); t.image = image(os.path.join(dossier, "%s_%s.png" % (nom.split("__")[0], suf)), s); T.append(t)
    s = A.N("ShaderNodeSeparateColor"); A.L(T[1].outputs[0], s.inputs[0]); nx = T[2].outputs[0]
    if grain:                                            # carreau de grain commun : ses pentes s'ajoutent a celles de la carte, comme dans le jeu
        import grains as GR; uv = A.N("ShaderNodeUVMap"); mp = A.N("ShaderNodeMapping"); A.L(uv.outputs[0], mp.inputs[0]); mp.inputs["Scale"].default_value = (grain[1],) * 3; t = A.N("ShaderNodeTexImage"); t.image = image(os.path.join(GR.COMMUN, GR.images(grain[0])["NORM"]), False); A.L(mp.outputs[0], t.inputs[0]); f = GR.FORCES[grain[0]]; va = A.N("ShaderNodeVectorMath"); va.operation = "MULTIPLY_ADD"; A.L(t.outputs[0], va.inputs[0]); va.inputs[1].default_value = (f, f, 0); va.inputs[2].default_value = (-.5 * f, -.5 * f, 0); vb = A.N("ShaderNodeVectorMath"); vb.operation = "ADD"; A.L(T[2].outputs[0], vb.inputs[0]); A.L(va.outputs[0], vb.inputs[1]); nx = vb.outputs[0]
    teinte, rugo = T[0].outputs[0], s.outputs[1]
    if grain:                                            # couleur et rugosite du grain : 128 = neutre, comme dans le jeu
        I = GR.images(grain[0]); lu = lambda k: (lambda x: (setattr(x, "image", image(os.path.join(GR.COMMUN, I[k]), False)), A.L(mp.outputs[0], x.inputs[0]), x)[2])(A.N("ShaderNodeTexImage"))
        if "ALBD" in I: vm = A.N("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; A.L(lu("ALBD").outputs[0], vm.inputs[0]); vm.inputs[1].default_value = (2, 2, 2); vn = A.N("ShaderNodeVectorMath"); vn.operation = "MULTIPLY"; A.L(teinte, vn.inputs[0]); A.L(vm.outputs[0], vn.inputs[1]); teinte = vn.outputs[0]
        if "COMP" in I: sg = A.N("ShaderNodeSeparateColor"); A.L(lu("COMP").outputs[0], sg.inputs[0]); rugo = A.math("ADD", rugo, A.math("SUBTRACT", sg.outputs[1], .5))
    n = A.N("ShaderNodeSeparateColor"); A.L(nx, n.inputs[0]); q = A.N("ShaderNodeCombineColor"); A.L(n.outputs[0], q.inputs[0]); A.L(A.math("SUBTRACT", 1.0, n.outputs[1]), q.inputs[1]); A.L(n.outputs[2], q.inputs[2]); nm = A.N("ShaderNodeNormalMap"); A.L(q.outputs[0], nm.inputs["Color"])
    p = A.N("ShaderNodeBsdfPrincipled"); p.name = "PBR"; A.L(A.mix(1.0, teinte, A.plage(s.outputs[0], 0, 1, .35, 1), "MULTIPLY"), p.inputs["Base Color"]); A.L(rugo, p.inputs["Roughness"]); A.L(s.outputs[2], p.inputs["Metallic"]); A.L(nm.outputs[0], p.inputs["Normal"]); o = A.N("ShaderNodeOutputMaterial"); o.name = "SORTIE"; A.L(p.outputs[0], o.inputs[0]); return m
