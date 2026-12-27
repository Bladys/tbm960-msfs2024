# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du train avant pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter_train.py -- <dossier du projet> [dossier de cache]

Modele TBM960_TRAIN, meme origine que l'helice. Animations : TRAIN_AVANT (sortie puis compression), TRAIN_AVANT_DIRECTION (un tour), TRAIN_AVANT_ROUE (un tour).
VENTRE_ARRIERE_MESH, le morceau de ventre qui porte l'arriere du puits, est un noeud a part : le fuselage le remplace.
PHARE_TRAIN_LUMIERE : vide place devant le phare, axe Z du noeud (glTF) dans le sens du faisceau ; la lumiere du simulateur s'y accroche."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix
import msfs, cotes_train as K, mouvement_train as MV
from exportation import *
from roue_floue import roue_floue

ARGS = sys.argv[sys.argv.index("--") + 1:]; PROJET = ARGS[0]; CACHE = ARGS[1] if len(ARGS) > 1 else None
E = Export(PROJET, "TBM960_TRAIN.blend", dict(T=4096, S=4096, R=2048), CACHE, sans={2: ("ETIQUETTE",), 3: ("PHARE_FIL", "BAS_TRESSE")}); E.SC.frame_set(410)
for o in E.SRC.values():                                     # les pieces redeviennent libres, dans l'etat de repos
    o.parent = None; o.matrix_basis = Matrix()
for o in [x for x in bpy.data.objects if x.name.startswith("AXE_")]:
    bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
G = {g: [n for n, o in E.SRC.items() if o["os"] == g] for g in K.GROUPES}
# une face n'est retiree que si les pieces de son propre groupe, qui la suivent partout, la cachent toujours ; la jambe garde aussi ce que cache la partie tournante
E.visibilite([([(n, None) for n in L if not E.SRC[n]["atlas"] in "VL"], [(n, None) for n in L if E.SRC[n]["atlas"] != "V"]) for L in G.values() if L], 48)
NIV = dict(seuils=(38, 15, 5, 1.6, 0), petit=(0, .45, 1.3, 3.2, 8), surface=(0, .25, 2.2, 14, 60), arete=(0, .55, 1.35, 3.2, 7.0), mini=(1, .16, .035, .010, .003))
FUSION = {3: {"COMPAS_HAUT": "JAMBE", "COMPAS_BAS": "JAMBE", "AMORT_CORPS": None, "AMORT_TIGE": None, "LEVIER_GALET_G": None, "LEVIER_GALET_D": None, "BIELLE_LIAISON": None, "BIELLE_DIRECTION": None, "LEVIER_RELAIS": None, "BIELLE_RESSORT": None, "ARBRE_PORTES": None, "BIELLE_PORTE_G": None, "BIELLE_PORTE_D": None},
          2: {"AMORT_CORPS": None, "AMORT_TIGE": None, "LEVIER_RELAIS": None, "BIELLE_RESSORT": None, "BIELLE_DIRECTION": None}}
FUSION[4] = dict(FUSION[3], VERIN_CORPS=None, VERIN_TIGE=None)
VENTRE = [n for n in G["FIXE"] if n.startswith("VENTRE_ARRIERE")]; PUITS = [n for n in G["FIXE"] if E.SRC[n]["atlas"] == "S" and n not in VENTRE]; DIVERS = [n for n in G["FIXE"] if n not in PUITS and n not in VENTRE]
MR = next((o.data.materials[0] for o in E.SRC.values() if o["atlas"] == "R"), None); FLOU = roue_floue([E.SRC[n] for n in G["ROUE"]], (A_ @ np.r_[K.t(*K.AXE), 1])[:3], os.path.join(PROJET, "texture"), coll=E.TMP, mat=MR) if G["ROUE"] else None
FLOU_ME = FLOU.data.copy() if FLOU else None


def roue_simple(c, r, demi, n=16):
    """Cylindre ferme d'axe X, en repere du nez (pouces) puis en metres."""
    V_ = [(c[0] + s * demi, c[1] + r * math.cos(2 * math.pi * k / n), c[2] + r * math.sin(2 * math.pi * k / n)) for s in (-1, 1) for k in range(n)]; F_ = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    me = bpy.data.meshes.new("t_simple"); me.from_pydata([tuple((A_ @ np.r_[np.array(v), 1])[:3]) for v in V_], [], F_); me.uv_layers.new(name="UVMap"); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); msfs.couleur_blanche(me); return me


def flou(q):
    x = bpy.data.objects.new("t_flou", FLOU_ME.copy()); E.TMP.objects.link(x)
    if q > 1:
        simplifie(x, (1, 1, .55, .30, .14)[q])
    return x


for q in range(5):
    coll, R = E.modele("TBM960_TRAIN", q); fu = FUSION.get(q, {}); V = {"FIXE": R}
    MECA = E.vide("TRAIN_MECANISME", coll, R)                        # tout sauf les trappes et le ventre : cache en vol, trappes fermees
    for g, (parent, anim, p, z, x) in MV.NOEUDS.items():
        if g in fu:
            continue
        pa = parent
        while pa in fu:
            pa = fu[pa] or "FIXE"
        V[g] = E.vide("TRAIN_" + g, coll, V[pa] if pa != "FIXE" else R if g.startswith("PORTE_") or g == "BIELLE_RESSORT" else MECA, repos(p, x, z), .05)
    E.groupe(PUITS, "TRAIN_PUITS_MESH", coll, R, q, NIV); E.groupe(DIVERS, "TRAIN_FIXE_MESH", coll, MECA, q, NIV); E.groupe(VENTRE, "VENTRE_ARRIERE_MESH", coll, R, q, NIV)
    for g in V:
        if g in ("FIXE", "ROUE"):
            continue
        L = [n for h in [g] + [k for k, v in fu.items() if v == g] for n in G[h]]; diodes = [n for n in L if E.SRC[n]["atlas"] == "L"]; glace = [n for n in L if E.SRC[n]["atlas"] == "V"]
        E.groupe([n for n in L if n not in diodes + glace], "TRAIN_%s_MESH" % g, coll, V[g], q, NIV)
        if diodes: E.groupe(diodes, "PHARE_TRAIN_DIODES", coll, V[g], q, NIV)
        if glace and q < 3: E.groupe(glace, "PHARE_TRAIN_GLACE", coll, V[g], q, NIV)
    if q < 3:                                                      # lumiere du phare : axe Z du noeud (glTF) dans le sens du faisceau, Y vers le haut
        d, u = K.dt(0, -.218, .976), K.dt(0, .976, .218); E.vide("PHARE_TRAIN_LUMIERE", coll, V["JAMBE"], repos(np.array(K.t(*K.PHARE_T)) + .4 * np.array(d), (1, 0, 0), u), .08)
    if q == 0:                                                     # volume invisible autour de la roue, pour les cales et la visite avant vol
        me = roue_simple(K.t(*K.AXE), 8.9, 2.9); x = bpy.data.objects.new("t_collision", me); E.TMP.objects.link(x); me.materials.append(msfs.invisible("TBM960_COLLISION")); E.groupe([], "ROUE_COLLISION", coll, V["COULISSANT"], q, NIV, [x])
    if FLOU_ME:
        E.groupe(G["ROUE"], "ROUE_DETAIL", coll, V["ROUE"], q, NIV); E.groupe([], "ROUE_FLOUE", coll, V["ROUE"], q, NIV, [flou(q)])

    def monde(g, S):
        return vers_blender(S[g]) @ repos(*(MV.NOEUDS[g][i] for i in (2, 4, 3))) if g != "FIXE" else Matrix()
    for g in V:
        if g == "FIXE":
            continue
        pa = V[g].parent; pa = next((k for k, v in V.items() if v == pa), "FIXE"); an = MV.NOEUDS[g][1]; cles = []
        for i in MV.images(an):
            S = MV.etat_image(an, i); cles.append((i, monde(pa, S).inverted() @ monde(g, S)))
        E.anime(V[g], MV.ANIMATIONS[an], cles)
    E.total()
E.termine({"TBM960_TRAIN": NIV["seuils"]}, "TBM960_TRAIN_EXPORT.blend", MV.IMAGES)
