# -*- coding: utf-8 -*-
"""Assemblage de l'avion : helice, moteur, entourage, capot, puis train avant et fuselage s'ils existent, dans TBM960_ENSEMBLE.blend. Les fichiers
maitres ont la meme origine (axe de l'helice, plan des pieds de pale) et les memes axes : rien n'est deplace.
Dans le fichier obtenu, l'objet COMMANDES porte PORTE_GAUCHE, PORTE_DROITE, BOUCHON_HUILE (0 a 100) et ROTATION_HELICE (degres) ; avec le train,
TRAIN (0 rentre, 100 sorti), AMORTISSEUR (0 detendu, 100 a fond, 68 avion pose), BRAQUAGE et ROTATION_ROUE (degres) ; avec le fuselage, un reglage
de 0 a 100 par ouvrant et les gouvernes en degres. Chaque canal anime y est une courbe dont l'entree est la commande : aucune contrainte.
Le pas des pales suit la ligne de temps : image = 90 - calage (petit pas 70, drapeau 4, inversion 99).
blender --background --python assembler.py -- <dossier du projet>"""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import cotes as C, presentation as PR

PROJET = sys.argv[-1]; GROUPES = ["PALES", "MECANISME", "INTERNE", "CONE", "SQUELETTE"]
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend")); SC = bpy.context.scene; deja = {g.name for g in bpy.data.node_groups}
with bpy.data.libraries.load(os.path.join(PROJET, "TBM960_HELICE.blend"), link=False) as (src, dst):
    assert set(GROUPES) <= set(src.collections), src.collections
    dst.collections = GROUPES
racine = bpy.data.collections.new("HELICE"); SC.collection.children.link(racine)
for c in dst.collections:
    racine.children.link(c)
SC.collection.children.unlink(racine); autres = list(SC.collection.children)                 # l'helice en tete de liste
for c in autres:
    SC.collection.children.unlink(c)
for c in [racine] + [c for c in autres if c.objects or c.children]:
    SC.collection.children.link(c)
for g in list(bpy.data.node_groups):                                                       # groupes de noeuds identiques dans les deux fichiers
    n = g.name[:-4]
    if g.name not in deja and g.name[-4:-3] == "." and n in deja:
        g.user_remap(bpy.data.node_groups[n])

# rotation de l'helice, de son cone et de l'arbre, sens horaire vu du poste de pilotage
cmd = bpy.data.objects["COMMANDES"]; cmd["ROTATION_HELICE"] = 0.0; cmd.update_tag(); bpy.context.view_layer.update()
cmd.id_properties_ui("ROTATION_HELICE").update(soft_min=0.0, soft_max=360.0, description="Rotation de l'hélice, du cône et de l'arbre, en degrés")
incline = Matrix(C.calage_blender().tolist()); cal = bpy.data.objects.new("CALAGE_HELICE", None); cal.empty_display_size = .05; bpy.data.collections["ARTICULATIONS"].objects.link(cal); cal.matrix_world = incline      # axe tourne vers la droite et le bas
axe = bpy.data.objects.new("AXE_HELICE", None); axe.parent = cal; axe.empty_display_type = "CIRCLE"; axe.empty_display_size = C.R_HELICE * .0254; bpy.data.collections["ARTICULATIONS"].objects.link(axe)
f = axe.driver_add("rotation_euler", 1); v = f.driver.variables.new(); v.name = "v"; v.targets[0].id = cmd; v.targets[0].data_path = '["ROTATION_HELICE"]'; f.driver.expression = "-radians(v)"
bpy.context.view_layer.update(); avant = {o.name: o.matrix_world.copy() for o in bpy.data.objects}
tournants = [o for c in dst.collections for o in c.objects if o.parent is None] + [bpy.data.objects["ARBRE_HELICE"]]
for o in tournants:
    o.parent = axe
bpy.context.view_layer.update(); tourne_ = set(axe.children_recursive); avant.pop("AXE_HELICE", None); avant.pop("CALAGE_HELICE", None)
ec = max(max(abs(a - b) for r, s in zip(o.matrix_world, incline @ avant[o.name] if o in tourne_ else avant[o.name]) for a, b in zip(r, s)) for o in bpy.data.objects if o.name in avant)
print("ASSEMBLAGE tournants :", sorted(o.name for o in tournants), " ecart de repos %.1e m" % ec, " pilote simple :", f.driver.is_simple_expression)
assert ec < 1e-6 and f.driver.is_simple_expression



# ------------------------------------------------------------------ train avant et fuselage : chaque noeud suit sa commande par une courbe
def commande(nom, valeur, bas, haut, texte):
    cmd[nom] = float(valeur); cmd.id_properties_ui(nom).update(min=float(bas), max=float(haut), soft_min=float(bas), soft_max=float(haut), description=texte)
    cmd.update_tag(); bpy.context.view_layer.update()                                      # la copie evaluee doit connaitre la commande avant le premier pilote, sinon il reste marque invalide


def mene(o, chemin, X, Y, expr, noms):
    """canaux de o.<chemin> : la valeur de l'expression (abscisse) donne le canal (ordonnee), entre des cles lineaires."""
    X, Y = np.asarray(X, float), np.asarray(Y, float).reshape(len(X), -1); od = np.argsort(X, kind="stable"); X, Y = X[od], Y[od]
    for i in range(Y.shape[1]):
        f = o.driver_add(chemin, i); d = f.driver; d.type = "SCRIPTED"
        for k, n in enumerate(noms):
            v = d.variables.new(); v.name = "abc"[k]; v.targets[0].id = cmd; v.targets[0].data_path = '["%s"]' % n
        d.expression = expr
        for m in list(f.modifiers): f.modifiers.remove(m)
        while len(f.keyframe_points): f.keyframe_points.remove(f.keyframe_points[0], fast=True)
        f.keyframe_points.add(len(X)); f.keyframe_points.foreach_set("co", np.stack([X, Y[:, i]], 1).ravel())
        for p in f.keyframe_points: p.interpolation = "LINEAR"
        f.update(); f.extrapolation = "CONSTANT"; assert d.is_simple_expression, expr


def suite(poses):
    """positions et quaternions d'une liste de matrices, sans saut de signe."""
    P, Q, der = [], [], None
    for M in poses:
        q = M.to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; der = q; P.append(M.translation[:]); Q.append(q[:])
    return P, Q


def charge(fichier, nom):
    """ajoute tout le contenu d'un fichier maitre dans une collection, sans ses lumieres, sa camera ni ses animations."""
    with bpy.data.libraries.load(os.path.join(PROJET, fichier), link=False) as (src, dst): noms = list(src.objects); dst.objects = list(noms)
    col = bpy.data.collections.new(nom); SC.collection.children.link(col); art = bpy.data.collections["ARTICULATIONS"]; out = {}
    for n, o in zip(noms, dst.objects):                                                    # n : nom d'origine ; Blender renomme ce qui existe deja (AXE_PORTE_G du capot)
        if o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o); continue
        if o.name != n: o.name = nom + "_" + n
        out[n] = o; o.animation_data_clear(); (col if o.type == "MESH" else art).objects.link(o)
    return out


DEJA = {o.name for o in bpy.data.objects}; ACTIONS = {a.name for a in bpy.data.actions}
if os.path.exists(os.path.join(PROJET, "TBM960_TRAIN.blend")):
    import cotes_train as KT, mouvement_train as MV
    from exportation import vers_blender, repos
    O = charge("TBM960_TRAIN.blend", "TRAIN"); R = {"FIXE": Matrix()}; R.update({g: repos(p, x, z) for g, (_, _, p, z, x) in MV.NOEUDS.items()})
    commande("TRAIN", 100, 0, 100, "Train avant : 0 rentré, 100 sorti et verrouillé"); commande("AMORTISSEUR", 100 * (MV.STATIQUE - MV.SORTI) / (MV.IMAGES - MV.SORTI), 0, 100, "Amortisseur avant : 0 détendu, 100 comprimé à fond, 68 avion posé")
    commande("BRAQUAGE", 0, -28, 28, "Direction, en degrés : positif à gauche"); commande("ROTATION_ROUE", 0, 0, 360, "Rotation de la roue avant, en degrés")

    def locale(g, E):
        p = MV.NOEUDS[g][0]; W = vers_blender(E[g]) @ R[g]; return W if p == "FIXE" else (vers_blender(E[p]) @ R[p]).inverted() @ W
    G = [i for i in range(0, MV.SORTI + 1, 2)] + [i for i in range(MV.SORTI + 4, MV.IMAGES + 1, 4)]; D = list(range(-28, 29, 2)); EG = [MV.etat_image("G", i) for i in G]; ED = [KT.etat(1.0, 0.0, b, 0) for b in D]
    for g, (_, an, _, _, _) in MV.NOEUDS.items():
        h = O["AXE_" + g]
        if an == "R":
            W = range(0, 361, 15); P, Q = suite([locale(g, KT.etat(1.0, 0.0, 0.0, w)) for w in W]); X, e, n = list(W), "a", ["ROTATION_ROUE"]
        elif an == "D": P, Q = suite([locale(g, E) for E in ED]); X, e, n = D, "a if b > 99.9 else 0", ["BRAQUAGE", "TRAIN"]
        else: P, Q = suite([locale(g, E) for E in EG]); X, e, n = G, "2 * a + (%g * b if a > 99.9 else 0)" % ((MV.IMAGES - MV.SORTI) / 100), ["TRAIN", "AMORTISSEUR"]
        mene(h, "location", X, P, e, n); mene(h, "rotation_quaternion", X, Q, e, n)
    print("ASSEMBLAGE train :", len(O), "objets")

if os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend")):
    ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.append(next(d for d in (os.path.join(ICI, "fuselage"), ICI) if os.path.exists(os.path.join(d, "articulation_fus.py"))))
    import articulation_fus as AF, mouvement_train as MVT
    from exportation import vers_blender, IN, A_
    for n in ("VIROLE_AR", "VIROLE_AR_INT", "VIS_VIROLE_AR") + MVT.REMPLACEES:      # remplacees par la vraie peau
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    O = charge("TBM960_FUSELAGE.blend", "FUSELAGE"); X4 = np.eye(4); X4[:3, :3] = np.array(A_)[:3, :3] / IN; X4 = Matrix(X4.tolist())
    TITRE = dict(cabine=("PORTE_CABINE", "Porte de cabine, escalier et main courante"), pilote=("PORTE_PILOTE", "Porte pilote et marchepied"), soute=("COFFRE_AVANT", "Porte du coffre avant"), gpu=("PRISE_DE_PARC", "Trappe de la prise de parc"), issue=("ISSUE_SECOURS", "Issue de secours"), oxygene=("PORTE_OXYGENE", "Porte à oxygène"),
                 direction=("DIRECTION", "Gouverne de direction, en degrés : positif à droite"), profondeur=("PROFONDEUR", "Gouvernes de profondeur, en degrés : positif à cabrer"), tab_dir=("COMPENSATEUR_DIRECTION", "Compensateur de direction, en degrés"), tab_prof=("COMPENSATEUR_PROFONDEUR", "Compensateurs de profondeur, en degrés"))
    vus = {d["cle"] for d in [*AF.NOEUDS.values(), *AF.ETIRES.values()]}
    for c, (n, x) in TITRE.items():
        if c in vus: commande(n, 0, *((0, 100) if c not in AF.GOUV else (AF.valeur(c, 0), AF.valeur(c, AF.ANIMS[c][1]))), x)

    def table(c):
        """abscisses de la commande et valeurs cinematiques des cles."""
        I = list(range(0, AF.ANIMS[c][1] + 1, 2 if c not in AF.GOUV else 5)); return ([100 * i / AF.ANIMS[c][1] for i in I] if c not in AF.GOUV else [AF.valeur(c, i) for i in I]), [AF.valeur(c, i) for i in I]
    for n, d in AF.NOEUDS.items():
        h = O.get("AXE_" + n)
        if h is None: continue
        X, V = table(d["cle"]); L = []
        for v in V: A = AF.local(n, v); M = Matrix(A.tolist()); M.translation = Vector(A[:3, 3]) * IN; L.append(X4 @ M if d["parent"] is None else M)
        P, Q = suite(L); mene(h, "location", X, P, "a", [TITRE[d["cle"]][0]]); mene(h, "rotation_quaternion", X, Q, "a", [TITRE[d["cle"]][0]])
    for g, d in AF.ETIRES.items():
        rig = O.get("CABLE_" + g)
        if rig is None: continue
        os_ = {k: rig.pose.bones["%s_%s" % (g, k)] for k in "AB"}; H = lambda b: np.array([b.bone.matrix_local.translation[i] for i in (0, 2, 1)]) * (1, 1, -1) / IN; pA, pB = H(os_["A"]), H(os_["B"]); X, V = table(d["cle"]); T = {k: [] for k in "AB"}
        for v in V:
            for k, B in zip("AB", AF.bouts(g, v, pA, pB)): r_ = os_[k].bone.matrix_local; T[k].append(r_.inverted() @ vers_blender(B) @ r_)
        for k in "AB": P, Q = suite(T[k]); os_[k].rotation_mode = "QUATERNION"; ch = 'pose.bones["%s_%s"].' % (g, k); mene(rig, ch + "location", X, P, "a", [TITRE[d["cle"]][0]]); mene(rig, ch + "rotation_quaternion", X, Q, "a", [TITRE[d["cle"]][0]])
    for o in [x for n, x in O.items() if n.startswith("GPU_CABLE") and x.type == "MESH"]:      # cable du groupe de parc : visible seulement trappe ouverte a 70 % au moins
        for ch in ("hide_viewport", "hide_render"):
            d = o.driver_add(ch).driver; d.type = "SCRIPTED"; v = d.variables.new(); v.name = "a"; v.targets[0].id = cmd; v.targets[0].data_path = '["PRISE_DE_PARC"]'; d.expression = "a < 70"
    print("ASSEMBLAGE fuselage :", len(O), "objets")
for a in list(bpy.data.actions):                                                           # animations des fichiers d'origine, remplacees par les commandes
    if a.name not in ACTIONS and not a.users: bpy.data.actions.remove(a)
def images(m):
    return sorted({n.image.name.split(".")[0] for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}) if m.node_tree else []


for m in list(bpy.data.materials):                                                         # materiaux communs a deux fichiers ; de meme nom mais d'images differentes (LIGHTS du phare, LIGHTS des lampes du fuselage) : deux materiaux, sans toucher aux modeles exportes
    if m.name[-4:-3] == "." and m.name[:-4] in bpy.data.materials:
        g = bpy.data.materials[m.name[:-4]]
        if images(m) == images(g): m.user_remap(g); bpy.data.materials.remove(m)
        else: m.name = m.name[:-4] + "_FUSELAGE"
for g in list(bpy.data.node_groups):
    if g.name[-4:-3] == "." and g.name[:-4] in bpy.data.node_groups: g.user_remap(bpy.data.node_groups[g.name[:-4]]); bpy.data.node_groups.remove(g)
SC.frame_start, SC.frame_end = 0, 360; SC.frame_set(int(round(90 - C.BETA_PETIT_PAS))); cmd.update_tag(); bpy.context.view_layer.update()
pires = sorted(((max(abs(x) for r in (o.matrix_world - Matrix()) for x in r), o.name) for o in bpy.data.objects if o.type == "MESH" and o.name not in DEJA and not o.vertex_groups), reverse=True)
faux = [(o.name, c.data_path) for o in bpy.data.objects if o.animation_data for c in o.animation_data.drivers if not c.driver.is_valid]; assert not faux, faux[:6]
if pires: print("ASSEMBLAGE ecart de repos, train pose et tout ferme : %.1e m (%s)" % pires[0]); assert pires[0][0] < 1e-3, pires[:6]
PR.camera(SC.camera, (3.05, -3.45, .95), (0, .47, -.02), 42); SC.camera.data.clip_end = 200
n = {c.name: sum(len(p.vertices) - 2 for o in c.all_objects if o.type == "MESH" for p in o.data.polygons) for c in SC.collection.children}
print("ASSEMBLAGE triangles :", n, " total", sum(n.values()), " objets", len(bpy.data.objects))
PR.enregistre(os.path.join(PROJET, "TBM960_ENSEMBLE.blend"))
print("ASSEMBLAGE groupes de noeuds", len(bpy.data.node_groups), " materiaux", [m.name for m in bpy.data.materials])
