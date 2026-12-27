# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du train avant pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter_train.py -- <dossier du projet> [dossier de cache]

Modele TBM960_TRAIN, meme origine que l'helice. Animations : TRAIN_AVANT (sortie puis compression), TRAIN_AVANT_DIRECTION (un tour), TRAIN_AVANT_ROUE (un tour).
VENTRE_ARRIERE_MESH, le morceau de ventre qui porte l'arriere du puits, est un noeud a part : il n'est exporte que si le projet n'a pas de fuselage.
PHARE_TRAIN_LUMIERE : vide place devant le phare, axe Z du noeud (glTF) dans le sens du faisceau ; la lumiere du simulateur s'y accroche."""
import sys, os, re, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix
import msfs, cotes_train as K, mouvement_train as MV, pieces_train_phare as PH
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
NIV = dict(seuils=(93, 28, 8, 2.5, 0), petit=(0, .45, 1.3, 3.2, 8), surface=(0, .25, 2.2, 14, 60), arete=(0, .55, 1.35, 3.2, 7.0), mini=(1, .16, .035, .010, .003))
NIV_JANTE = dict(NIV, petit=(0, .45, .8, 3.2, 6), surface=(0, .25, .9, 3, 12), arete=(0, .55, .80, 3.2, 4.0), mini=(1, .16, .035, .05, .02))      # une jante a six pans se voyait au troisieme niveau, un pneu bancal au dernier
FUSION = {3: {"COMPAS_HAUT": "JAMBE", "COMPAS_BAS": "JAMBE", "AMORT_CORPS": None, "AMORT_TIGE": None, "LEVIER_GALET_G": None, "LEVIER_GALET_D": None, "BIELLE_LIAISON": None, "BIELLE_DIRECTION": None, "LEVIER_RELAIS": None, "BIELLE_RESSORT": None, "ARBRE_PORTES": None, "BIELLE_PORTE_G": None, "BIELLE_PORTE_D": None},
          2: {"AMORT_CORPS": None, "AMORT_TIGE": None, "LEVIER_RELAIS": None, "BIELLE_RESSORT": None, "BIELLE_DIRECTION": None}}
FUSION[4] = dict(FUSION[3], VERIN_CORPS=None, VERIN_TIGE=None)
if os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend")): G["FIXE"] = [n for n in G["FIXE"] if n not in MV.REMPLACEES]      # avion complet : la peau du fuselage, son panneau de filtre et ses vis prennent la place
VENTRE = [n for n in G["FIXE"] if n.startswith("VENTRE_ARRIERE")]; PUITS = [n for n in G["FIXE"] if E.SRC[n]["atlas"] == "S" and n not in VENTRE]; DIVERS = [n for n in G["FIXE"] if n not in PUITS and n not in VENTRE]
MR = next((o.data.materials[0] for o in E.SRC.values() if o["atlas"] == "R"), None); FLOU = roue_floue([E.SRC[n] for n in G["ROUE"]], (A_ @ np.r_[K.t(*K.AXE), 1])[:3], os.path.join(PROJET, "texture"), coll=E.TMP, mat=MR) if G["ROUE"] else None
FLOU_ME = FLOU.data.copy() if FLOU else None


def roue_simple(c, r, demi, n=16):
    """Cylindre ferme d'axe X, en repere du nez (pouces) puis en metres."""
    V_ = [(c[0] + s * demi, c[1] + r * math.cos(2 * math.pi * k / n), c[2] + r * math.sin(2 * math.pi * k / n)) for s in (-1, 1) for k in range(n)]; F_ = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    me = bpy.data.meshes.new("t_simple"); me.from_pydata([tuple((A_ @ np.r_[np.array(v), 1])[:3]) for v in V_], [], F_); me.uv_layers.new(name="UVMap"); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); msfs.couleur_blanche(me); return me


PHARE_CD = 136000.0                                          # intensite du phare en candelas [Daher] : valeur d'emission du materiau LIGHTS


def optiques_simples(o):
    """Phare vu de loin : les huit optiques en hexagones plats, places et plaques comme les vraies (meme ilot de texture, retrouve sur le maillage detaille)."""
    B = [K.T2H @ PH.ML @ PH.tra(*PH.vise(x, y, PH.Z_DIODE), 0) for x, y in PH.OPTIQUES]; I = [np.linalg.inv(A_ @ m) for m in B]; me = o.data; n = len(me.loops); vi = np.zeros(n, int); me.loops.foreach_get("vertex_index", vi); v = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(me.vertices))][vi]
    uv = np.zeros(2 * n); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); q = np.stack([v @ m.T for m in I]); k = np.argmin(np.hypot(q[..., 0], q[..., 1]), 0); q = q[k, np.arange(n)]; plat = np.abs(q[:, 2] - PH.Z_OPT) < .004; X = np.c_[q[plat, :2], np.ones(plat.sum())]; U = uv[plat]
    for _ in range(6):                                       # les flancs ont leur propre plan : moindres carres repris sans eux
        C, *_r = np.linalg.lstsq(X, U, rcond=None); e = np.linalg.norm(X @ C - U, axis=1); g = e <= max(3 * np.median(e), 1e-6); X, U = X[g], U[g]
    assert len(X) > 200 and e[g].max() < 2e-4, ("plan des optiques introuvable", len(X), float(e[g].max()))
    r = (PH.PAS_X / 2 - .0012) * 2 / math.sqrt(3) * .985; H = [(r * math.sin(math.radians(60 * j)), r * math.cos(math.radians(60 * j))) for j in range(6)][::-1]; V_, F_, T_ = [], [], []
    for m in B:
        F_.append(tuple(range(len(V_), len(V_) + 6))); V_ += [tuple((A_ @ m @ np.array([x, y, PH.Z_OPT, 1.0]))[:3]) for x, y in H]; T_ += [np.array([x, y, 1.0]) @ C for x, y in H]
    me = bpy.data.meshes.new("t_optiques"); me.from_pydata(V_, [], F_); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array(T_).ravel()); me.materials.append(o.data.materials[0]); msfs.couleur_blanche(me); me.update()
    a = (A_ @ K.T2H @ PH.ML)[:3, 2]; assert all(np.dot(p.normal, a) > 0 for p in me.polygons), "optiques retournees"; return me


def flou(q):
    x = bpy.data.objects.new("t_flou", FLOU_ME.copy()); E.TMP.objects.link(x)
    if q > 1:
        simplifie(x, (1, 1, .55, .30, .14)[q])
    return x


DIODES = next(o for o in E.SRC.values() if o["atlas"] == "L"); m_ = DIODES.data.materials[0]; assert m_.name == "LIGHTS"; m_.msfs_emissive_factor = (.96, .98, 1.0); m_.msfs_emissive_scale = PHARE_CD; OPT_ME = optiques_simples(DIODES); DIODES["niv"] = 5; DIODES["garde"] = 10.0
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
        if diodes and q < 2: E.groupe(diodes, "PHARE_TRAIN_DIODES", coll, V[g], q, NIV)
        elif diodes: x = bpy.data.objects.new("t_optiques", OPT_ME.copy()); E.TMP.objects.link(x); E.groupe([], "PHARE_TRAIN_DIODES", coll, V[g], q, NIV, [x])      # presentes a tous les niveaux : une lampe qui manque a un niveau s'eteint d'un coup
        if glace and q < 3: E.groupe(glace, "PHARE_TRAIN_GLACE", coll, V[g], q, NIV)
    d, u = K.dt(0, -.218, .976), K.dt(0, .976, .218); E.vide("PHARE_TRAIN_LUMIERE", coll, V["JAMBE"], repos(np.array(K.t(*K.PHARE_T)) + .4 * np.array(d), (1, 0, 0), u), .08)      # lumiere du phare, a tous les niveaux : axe Z du noeud (glTF) dans le sens du faisceau, Y vers le haut
    if q == 0:                                                     # volume invisible autour de la roue, pour les cales et la visite avant vol
        me = roue_simple(K.t(*K.AXE), 8.9, 2.9); x = bpy.data.objects.new("t_collision", me); E.TMP.objects.link(x); me.materials.append(msfs.invisible("TBM960_COLLISION")); E.groupe([], "ROUE_COLLISION", coll, V["COULISSANT"], q, NIV, [x])
    if FLOU_ME:
        E.groupe(G["ROUE"], "ROUE_DETAIL", coll, V["ROUE"], q, NIV_JANTE); E.groupe([], "ROUE_FLOUE", coll, V["ROUE"], q, NIV, [flou(q)])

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
# seuils : jamais sous le plancher que le simulateur tire du nombre de sommets (page LOD Selection System) ; il changerait de niveau plus tot que prevu
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float)


def releve_seuils(xml):
    """Reecrit les minSize du fichier xml : le plus grand du seuil voulu et du plancher de ses sommets, avec 2 % de marge ; le dernier niveau reste a 0."""
    tx = open(xml, encoding="utf-8").read(); L = re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', tx)
    for i, (a, b) in enumerate(L):
        g = json.load(open(os.path.join(os.path.dirname(xml), b), encoding="utf-8")); n = sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g["meshes"] for p in m["primitives"]); w = float(np.interp(n, COURBE[:, 0], COURBE[:, 1])); v = float(a) if i == len(L) - 1 else max(float(a), float(np.ceil(w * 10.2) / 10))
        tx = re.sub(r'minSize="[\d.]+" ModelFile="%s"' % re.escape(b), 'minSize="%g" ModelFile="%s"' % (v, b), tx); print("seuil %-26s %7d sommets, plancher %.1f %%, demande %s, ecrit %g" % (b, n, w, a, v))
    open(xml, "w", encoding="utf-8").write(tx)


releve_seuils(os.path.join(PROJET, "model", "TBM960_TRAIN.xml"))
