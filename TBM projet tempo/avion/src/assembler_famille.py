# -*- coding: utf-8 -*-
"""Ajoute une famille de pieces (groupe de parc, cales de roue, ailes et train principal) a TBM960_ENSEMBLE.blend, menee comme le reste par l'objet COMMANDES.
FAMILLE=<gpu|cales|aile> blender --background --python assembler_famille.py -- <outils communs> <projet de la famille> <projet de l'avion>

A lancer apres assembler.py, une fois par famille, les ailes d'abord. Commandes ajoutees :
  gpu    GROUPE_DE_PARC (0 cache, 100 montre), PARC_DISTANCE, PARC_CABLE, PARC_PORTE et les boutons du pupitre
  cales  CALES_DE_ROUE (0 cachees, 100 posees)
  aile   VOLETS (degres), AILERONS (pour cent, positif : roulis a droite), COMPENSATEUR_AILERON (degres) ; TRAIN, AMORTISSEUR et ROTATION_ROUE mènent aussi le train principal"""
import sys, os, re, inspect, math
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; CO, PF, PROJET = A[:3]; sys.path.insert(0, CO)
import chemin, famille as FA, articulation as AF, mouvement as K, miroir as MI
import bpy
import numpy as np
from mathutils import Matrix, Vector
from exportation import vers_blender, IN, A_

FICHIER = os.path.join(PROJET, "TBM960_ENSEMBLE.blend"); bpy.ops.wm.open_mainfile(filepath=FICHIER); SC = bpy.context.scene; cmd = bpy.data.objects["COMMANDES"]; art = bpy.data.collections["ARTICULATIONS"]; COTES = tuple(getattr(FA, "COTES", ("",)))
NOM = {"gpu": "GROUPE_DE_PARC", "cales": "CALES_DE_ROUE", "aile": "AILES"}[FA.NOM]; assert NOM not in bpy.data.collections, "deja dans l'ensemble : " + NOM


def commande(nom, valeur, bas, haut, texte):
    if nom in cmd: return
    cmd[nom] = float(valeur); cmd.id_properties_ui(nom).update(min=float(bas), max=float(haut), soft_min=float(bas), soft_max=float(haut), description=texte); cmd.update_tag(); bpy.context.view_layer.update()


def variable(d, k, nom): v = d.variables.new(); v.name = k; v.targets[0].id = cmd; v.targets[0].data_path = '["%s"]' % nom


def mene(o, chemin_, X, Y, expr, noms):
    """canaux de o.<chemin> : la valeur de l'expression (abscisse) donne le canal (ordonnee), entre des cles lineaires."""
    X, Y = np.asarray(X, float), np.asarray(Y, float).reshape(len(X), -1); od = np.argsort(X, kind="stable"); X, Y = X[od], Y[od]
    for i in range(Y.shape[1]):
        f = o.driver_add(chemin_, i); d = f.driver; d.type = "SCRIPTED"
        for k, n in enumerate(noms): variable(d, "abc"[k], n)
        d.expression = expr
        for m in list(f.modifiers): f.modifiers.remove(m)
        while len(f.keyframe_points): f.keyframe_points.remove(f.keyframe_points[0], fast=True)
        f.keyframe_points.add(len(X)); f.keyframe_points.foreach_set("co", np.stack([X, Y[:, i]], 1).ravel())
        for p in f.keyframe_points: p.interpolation = "LINEAR"
        f.update(); f.extrapolation = "CONSTANT"; assert d.is_simple_expression, expr


def suite(poses):
    P, Q, der = [], [], None
    for M in poses:
        q = M.to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; der = q; P.append(M.translation[:]); Q.append(q[:])
    return P, Q


def cache(o, expr, noms):
    """la piece se cache quand l'expression est vraie"""
    for ch in ("hide_viewport", "hide_render"):
        d = o.driver_add(ch).driver; d.type = "SCRIPTED"
        for k, n in noms: variable(d, k, n)
        d.expression = expr; assert d.is_simple_expression, expr


# ------------------------------------------------------------------ commandes : cle de la famille -> commande de l'avion
def lin(a, b): return lambda i, n: a + (b - a) * i / n


if FA.NOM == "gpu":
    commande(NOM, 0, 0, 100, "Groupe de parc : 0 caché, 100 montré à côté de l'avion")
    T = {c: dict(nom=n, x=lin(0, 100), expr="a", autres=[]) for c, n in dict(approche="PARC_DISTANCE", porte="PARC_PORTE", cable="PARC_CABLE", arret="PARC_ARRET_URGENCE", marche="PARC_BOUTON_MARCHE", selecteur="PARC_SELECTEUR", sectionneur="PARC_SECTIONNEUR", ventilo="PARC_VENTILATEUR").items()}
    TEXTE = dict(approche="Groupe de parc : 0 à sa place, 100 trois mètres plus loin", porte="Porte de visite du groupe : 0 fermée, 100 ouverte", cable="Câble du groupe : 0 enroulé, 100 branché ; ouvrir d'abord PRISE_DE_PARC", arret="Arrêt d'urgence : 100 enfoncé", marche="Bouton de marche : 100 enfoncé", selecteur="Sélecteur de sortie : 100 sur 28 V", sectionneur="Sectionneur rouge : 0 en service, 100 coupé", ventilo="Ventilateur : un tour")
    for c, t in T.items(): commande(t["nom"], 0, 0, 100, TEXTE[c])
elif FA.NOM == "cales": commande(NOM, 0, 0, 100, "Cales de roue : 0 enlevées, 100 posées"); T = {}
else:
    commande("VOLETS", 0, 0, 34, "Volets, en degrés : 10 au décollage, 34 à l'atterrissage"); commande("AILERONS", 0, -100, 100, "Ailerons, en pour cent : positif pour un roulis à droite"); commande("COMPENSATEUR_AILERON", 0, -14, 14, "Compensateur de l'aileron gauche, en degrés : positif, bord de fuite vers le haut")
    T = dict(volet=dict(nom="VOLETS", x=lin(0, 34), expr="a", autres=[]), aileron=dict(nom="AILERONS", x=lin(100, -100), expr="a", autres=[]), tab=dict(nom="COMPENSATEUR_AILERON", x=lin(-14, 14), expr="a", autres=[]), train=dict(nom="TRAIN", x=lin(100, 0), expr="a", autres=[]),
             amorti=dict(nom="AMORTISSEUR", x=lambda i, n: float(np.interp(i / n, [0, .8, 1], [0, 68, 100])), expr="a if b > 99.9 else 0", autres=["TRAIN"]), roue=dict(nom="ROTATION_ROUE", x=lin(0, 360), expr="a", autres=[]))
    for c, t in dict(TRAIN="Train d'atterrissage : 0 rentré, 100 sorti et verrouillé", AMORTISSEUR="Amortisseurs : 0 détendus, 100 comprimés à fond, 68 avion posé", ROTATION_ROUE="Rotation des trois roues, en degrés").items(): cmd.id_properties_ui(c).update(description=t)

# ------------------------------------------------------------------ chargement
with bpy.data.libraries.load(os.path.join(PF, getattr(FA, "FICHIER", FA.COLLECTION + ".blend")), link=False) as (src, dst): noms = list(src.objects); dst.objects = list(noms)
DEJA = {i.name for i in bpy.data.images if i.library is None and i.filepath.startswith("//")}; col = bpy.data.collections.new(NOM); SC.collection.children.link(col); O = {}
for n, o in zip(noms, dst.objects):
    if o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o); continue
    if o.name != n: o.name = NOM + "_" + n
    O[n] = o; o.animation_data_clear(); (col if o.type == "MESH" else art).objects.link(o)
    if o.type == "ARMATURE" and o.data.animation_data: o.data.animation_data_clear()
for i in bpy.data.images:                                                        # toutes les images viennent du dossier texture de l'avion
    b = os.path.basename(bpy.path.abspath(i.filepath)) if i.filepath else ""
    if b and os.path.exists(os.path.join(PROJET, "texture", b)): i.filepath = "//texture/" + b
bpy.context.view_layer.update()

# ------------------------------------------------------------------ place de la famille : le chariot est decrit dans son propre repere
PLACE = np.eye(4)
if FA.NOM == "gpu":
    import cotes_gpu as G
    PLACE = np.asarray(G.VERS_AVION, float)
base = bpy.data.objects.new(NOM + "_PLACE", None); base.empty_display_size = .1; art.objects.link(base); base.matrix_world = vers_blender(PLACE); bpy.context.view_layer.update()
if FA.NOM != "cales":
    for o in O.values():
        if o.parent is None: o.parent = base; o.matrix_parent_inverse = Matrix()

# ------------------------------------------------------------------ noeuds, cables et chaines : chaque canal suit sa commande
X4 = np.eye(4); X4[:3, :3] = np.array(A_)[:3, :3] / IN; X4 = Matrix(X4.tolist()); sens = lambda c, B: MI.matrice(B) if c == "d" else np.asarray(B, float); nb = 0


def table(cle):
    n = AF.ANIMS[cle][1]; I = AF.images(cle); I = I if len(I) < 130 or cle in ("cable", "train", "volet") else I[::2] + ([I[-1]] if (len(I) - 1) % 2 else []); t = T[cle]; return [t["x"](i, n) for i in I], [AF.valeur(cle, i) for i in I], t["expr"], [t["nom"]] + t["autres"]


def pose(n, v, c): B = sens(c, AF.local(n, v)); R = Matrix(B.tolist()); R.translation = Vector(B[:3, 3]) * IN; return R


if FA.NOM != "cales":
    for c_ in COTES:
        suf = "_" + c_.upper() if c_ else ""
        for n, d in AF.NOEUDS.items():
            h = O.get("AXE_" + n + suf)
            if h is None: continue
            X, V, e, L = table(d["cle"]); W = []
            for v in V: v = AF.oppose(d["cle"], v) if c_ == "d" else v; M = pose(n, v, c_); W.append(X4 @ M if d["parent"] is None else M)
            P_, Q = suite(W); h.rotation_mode = "QUATERNION"; mene(h, "location", X, P_, e, L); mene(h, "rotation_quaternion", X, Q, e, L); nb += 1
        def os_menes(rig, noms_, cle, poses):
            global nb
            X, V, e, L = table(cle); W = {k: [] for k in noms_}
            for v in V:
                v = AF.oppose(cle, v) if c_ == "d" else v
                for k, B in zip(noms_, poses(v)): R = rig.pose.bones[k].bone.matrix_local; W[k].append(R.inverted() @ vers_blender(sens(c_, B)) @ R)
            for k in noms_: P_, Q = suite(W[k]); rig.pose.bones[k].rotation_mode = "QUATERNION"; ch = 'pose.bones["%s"].' % k; mene(rig, ch + "location", X, P_, e, L); mene(rig, ch + "rotation_quaternion", X, Q, e, L)
            nb += 1
        s_ = np.array([-1.0, 1, 1]) if c_ == "d" else np.ones(3); H = lambda b: np.array([b.bone.matrix_local.translation[i] for i in (0, 2, 1)]) * (1, 1, -1) / IN * s_
        for g, d in AF.ETIRES.items():
            rig = O.get("CABLE_" + g + suf)
            if rig is None: continue
            ns = ["%s_%s" % (g, k) for k in "AB"]; pA, pB = (H(rig.pose.bones[k]) for k in ns); os_menes(rig, ns, d["cle"], lambda v: AF.bouts(g, v, pA, pB))
        for g, ch in K.CHAINES.items():
            rig = O.get("CHAINE_" + g + suf)
            if rig is None: continue
            R0 = np.asarray(ch["repos"], float); inv = np.linalg.inv(R0); os_menes(rig, ["%s_%02d" % (g, k) for k in range(len(R0))], ch["cle"], lambda v: np.asarray(ch["poses"](v), float) @ inv)

# ------------------------------------------------------------------ cales : une copie par roue, accrochee au tube coulissant ; celles du train principal seulement si les ailes sont la
if FA.NOM == "cales":
    garde_ = {k: cmd[k] for k in ("TRAIN", "AMORTISSEUR")}; cmd["TRAIN"], cmd["AMORTISSEUR"] = 100.0, 0.0; cmd.update_tag(); bpy.context.view_layer.update()      # jambes principales sorties, amortisseur detendu : la pose ou FA.PLACES_VISIONNEUR les decrit
    REPOS_ = {n: bpy.data.objects[n].matrix_world.copy() for n in ("AXE_COULISSE_G", "AXE_COULISSE_D") if n in bpy.data.objects}
    for k_, v_ in garde_.items(): cmd[k_] = v_
    cmd.update_tag(); bpy.context.view_layer.update(); gardes = []
    for cle, filtre, M, _, suit, c_ in FA.PLACES_VISIONNEUR():
        if suit.startswith("aile:"):
            a = bpy.data.objects.get("AXE_COULISSE_" + ("D" if c_ == "d" else "G"))
            if a is None: print("sans ailes : cales", cle, "laissees de cote"); continue
            r = REPOS_[a.name]; e_ = (r.translation / IN - Vector((-76.26 if c_ == "d" else 76.26, 161.08, -51.087))).length; assert e_ < .02, ("essieu mal place", a.name, e_)      # le noeud porte aussi le passage des axes du nez a ceux de Blender
        else: a = bpy.data.objects["AXE_COULISSANT"]; r = a.matrix_world.copy()
        for n, o in list(O.items()):
            if o.type != "MESH" or not filtre(n, o): continue
            k = o.copy(); k.name = "%s_%s" % (n, cle) if cle != "AV" else n + "_AVANT_ROUE"; col.objects.link(k); k.parent = a; k.matrix_parent_inverse = r.inverted(); k.matrix_basis = vers_blender(M); gardes.append(k)
    for o in list(O.values()): bpy.data.objects.remove(o)
    for o in gardes: cache(o, "a < 50", [("a", NOM)])

# ------------------------------------------------------------------ pieces cachees selon l'etat, visibilite de la famille
CACHES = getattr(FA, "CACHES", {})
if FA.NOM == "gpu":
    s = inspect.getsource(FA); REGLES = {g: re.search(r'"%s": lambda e: ([^,}]+)' % g, s).group(1) for g in CACHES}
    for o in [x for x in O.values() if x.type == "MESH"]:
        r = REGLES.get(o["os"]); v = [("a", NOM)]; x = "a < 50"
        if r:
            for k, c in enumerate(sorted(set(re.findall(r'e\["(\w+)"\]', r)))): v.append(("bc"[k], T[c]["nom"])); r = r.replace('e["%s"]' % c, "(%s / 100)" % "bc"[k])
            x += " or " + r
        cache(o, x, v)
    for o in bpy.data.objects:                                                   # cable du service standard du simulateur : jamais en meme temps que celui du chariot
        if o.type == "MESH" and "GPU_CABLE" in o.name and o.name not in {x.name for x in O.values()} and o.animation_data:
            for f in o.animation_data.drivers:
                if f.data_path in ("hide_viewport", "hide_render"): variable(f.driver, "b", NOM); f.driver.expression = "a < 70 or b >= 50"; assert f.driver.is_simple_expression
if FA.NOM == "aile":
    for o in [x for x in bpy.data.objects if "KARMAN_CARENAGE_NERVURE_" in x.name or "KARMAN_CARENAGE_RAIDISSEURS_" in x.name]: print("retire de l'ensemble :", o.name); bpy.data.objects.remove(o)      # la fermeture verte de l'emplanture n'a plus de sens, l'aile est la

# ------------------------------------------------------------------ materiaux et groupes communs
def images(m): return sorted({n.image.filepath for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}) if m.node_tree else []


for g in list(bpy.data.node_groups):
    if g.name[-4:-3] == "." and g.name[:-4] in bpy.data.node_groups: g.user_remap(bpy.data.node_groups[g.name[:-4]]); bpy.data.node_groups.remove(g)
for m in list(bpy.data.materials):
    if m.name[-4:-3] == "." and m.name[:-4] in bpy.data.materials:
        g = bpy.data.materials[m.name[:-4]]; assert images(m) == images(g), ("deux materiaux de meme nom, images differentes", m.name, images(m), images(g)); m.user_remap(g); bpy.data.materials.remove(m)
for a in list(bpy.data.actions):
    if not a.users: bpy.data.actions.remove(a)
cmd.update_tag(); bpy.context.view_layer.update()

# ------------------------------------------------------------------ controle : la chaine de pilotes redonne-t-elle la cinematique ?
if FA.NOM != "cales":
    rng = np.random.default_rng(5); garde = {t["nom"]: cmd[t["nom"]] for t in T.values()}; pire = (0.0, None); B0 = vers_blender(PLACE)
    REP = {(c, n): (vers_blender(sens(c, np.block([[np.eye(3), np.asarray(d["origine"], float)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])))) for c in COTES for n, d in AF.NOEUDS.items()}
    for k in range(14):
        e = {}
        for c, t in T.items():
            if c not in AF.ANIMS: continue
            n = AF.ANIMS[c][1]; i = float(rng.uniform(0, n)) if k else float(AF.repos_image(c)); e[c] = AF.valeur(c, i); cmd[t["nom"]] = float(t["x"](i, n))
        if "train" in e and e["train"] > 0:
            if k % 2: e["train"] = 0.0; cmd["TRAIN"] = 100.0
            else: e["amorti"] = 0.0
        cmd.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for c_ in COTES:
            E = AF.etat(**{c: AF.oppose(c, v) if c_ == "d" else v for c, v in e.items()}); suf = "_" + c_.upper() if c_ else ""
            for n, d in AF.NOEUDS.items():
                h = O.get("AXE_" + n + suf)
                if h is None or AF.PORTEUR.get(d["groupe"]) != n: continue
                W = h.evaluated_get(dg).matrix_world; B = B0 @ vers_blender(sens(c_, E[d["groupe"]])) @ REP[c_, n]; x = (W.translation - B.translation).length
                if x > pire[0]: pire = (x, c_, n, k)
    print("ASSEMBLAGE %s : ecart de pose le plus grand %.2f mm %s" % (NOM, pire[0] * 1000, pire[1:])); assert pire[0] < .0015
    for n, v in garde.items(): cmd[n] = v
    if FA.NOM == "aile": cmd["AMORTISSEUR"] = 68.0
cmd.update_tag(); bpy.context.view_layer.update()
faux = [(o.name, c.data_path) for o in bpy.data.objects if o.animation_data for c in o.animation_data.drivers if not c.driver.is_valid]; assert not faux, faux[:6]
n = {c.name: sum(len(p.vertices) - 2 for o in c.all_objects if o.type == "MESH" for p in o.data.polygons) for c in SC.collection.children}
manque = sorted({i.filepath for i in bpy.data.images if i.filepath and not os.path.exists(bpy.path.abspath(i.filepath))}); assert not manque, manque
print("ASSEMBLAGE %s : %d noeuds ou chaines menes, triangles %s, objets %d, commandes %s" % (NOM, nb, n, len(bpy.data.objects), sorted(k for k in cmd.keys() if not k.startswith("_"))))
for o in bpy.data.objects: o.select_set(False)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=FICHIER, compress=True)
