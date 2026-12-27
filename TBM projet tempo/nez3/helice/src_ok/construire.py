# -*- coding: utf-8 -*-
"""Construit le fichier maitre de l'helice du TBM 960.
blender --background --python construire.py -- <dossier de sortie>"""
import sys, os, math, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import cotes as C
from geo import *
import geo
import pieces_pale as PP, pieces_moyeu as PM, pieces_cone as PC
import squelette as SQ

SORTIE = sys.argv[-1]
T0 = time.time()
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
SC = bpy.context.scene
S_IN = np.diag([IN, IN, IN, 1.0])
B0 = C.BETA_MILIEU                       # pose de repos : fourche au milieu, calage 38,4 deg
PIECES = []                              # (objet, infos)


def collection(nom, parent=None):
    c = bpy.data.collections.get(nom)
    if c is None:
        c = bpy.data.collections.new(nom); (parent or SC.collection).children.link(c)
    return c


def enregistre(o, nom, groupe, os_, libelle, ref="", eclate=0.0, atlas="A", densite=1.0, coupe=False, repere="helice"):
    o.name = nom
    if o.data.users == 1:
        o.data.name = nom
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection(groupe).objects.link(o)
    o["groupe"] = groupe; o["os"] = os_; o["libelle"] = libelle; o["ref"] = str(ref); o["repere"] = repere
    o["eclate"] = [float(x) for x in (eclate if hasattr(eclate, "__len__") else (0, 0, eclate))]
    o["atlas"] = atlas; o["densite"] = densite; o["coupe"] = int(coupe)
    PIECES.append(o)
    return o


def pose(p, nom, groupe, os_, libelle, ref="", eclate=0.0, **k):
    return enregistre(p if hasattr(p, "data") else objet(p, nom, angle=getattr(p, "angle", 35.0)), nom, groupe, os_, libelle, ref, eclate, **k)


def normales_ponderees(o):
    m = o.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 60; m.mode = "FACE_AREA_WITH_ANGLE"
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); v = o.data; o.data = me
    if v.users == 0:
        bpy.data.meshes.remove(v)


# ================================================================== 1. pieces fixes
E = "MECANISME"; I = "INTERNE"
av, ar = PM.moyeu()
pose(av, "MOYEU_AV_295", E, "FIXE", "Demi-moyeu avant, aluminium usiné", 295, 7.0, coupe=True)
pose(ar, "MOYEU_AR_295", E, "FIXE", "Demi-moyeu arrière, bride moteur", 295, -4.0, coupe=True)
v, g = PM.visserie_moyeu()
pose(v, "BOULONS_430", E, "FIXE", "Dix boulons de serrage du moyeu, 3/8 in", "430-460", 12.5)
pose(g, "GRAISSEURS_470", E, "FIXE", "Graisseurs et bouchons des paliers de pale", "470-480", -4.0)
pose(PM.boulons_flasque(), "BOULONS_412", E, "FIXE", "Huit boulons de fixation sur l'arbre du PT6", "412", -8.0)
cy = PM.cylindre()
pose(cy, "CYLINDRE_40", E, "FIXE", "Cylindre hydraulique du changement de pas", 40, 19.0, coupe=True)
vis, bague, butee, p50, v50 = PM.accessoires_cylindre()
pose(vis, "VIS_90", E, "FIXE", "Vis de fixation du cylindre", "90-95", 21.5)
pose(bague, "BAGUE_43", I, "FIXE", "Bague de guidage de la tige et circlip", "41-43", 16.0, atlas="B", densite=.7)
pose(butee, "BUTEE_60", E, "FIXE", "Plaque de butée de pas", 60, 28.5, coupe=True)
pose(p50, "PLAQUE_50", E, "FIXE", "Plaque anti-rotation, verrouillée dans l'encoche", 50, 30.5)
pose(v50, "VIS_70", E, "FIXE", "Vis de la plaque anti-rotation", "70-80", 32.0)
res, siege = PM.ressort_drapeau()
pose(lisse(res, 62), "RESSORT_110", I, "RESSORT", "Ressort de mise en drapeau", 110, 11.0, atlas="B", densite=.7)
pose(siege, "SIEGE_100", I, "FIXE", "Siège du ressort", 100, 12.8, atlas="B", densite=.7)
pose(PM.tiges_guides(), "GUIDES_250", I, "FIXE", "Tiges anti-rotation de la fourche", 250, 0.0, atlas="B", densite=.7)
cl, ent, bc = PM.cloison_arriere()
pose(cl, "CLOISON_AR", E, "FIXE", "Cloison arrière du cône", "", -12.0, atlas="B", coupe=True)
pose(ent, "ENTRETOISES", E, "FIXE", "Entretoises de la cloison", "", -9.0)
pose(bc, "BAGUE_DEGIVRAGE", E, "FIXE", "Bague collectrice du dégivrage électrique", "", -14.5, atlas="B", densite=.8)
pose(lisse(PM.faisceaux_degivrage(), 50), "FAISCEAUX_DEGIVRAGE", E, "FIXE", "Faisceaux du dégivrage des pales et barrettes à bornes", "", -12.0, atlas="B", densite=.5)

# ================================================================== 2. ensemble mobile
pose(PM.piston(), "PISTON_210", I, "FOURCHE", "Piston : l'huile le pousse vers le petit pas", "210-240", 25.0, atlas="B", coupe=True)
pose(PM.tige_270(), "TIGE_270", E, "FOURCHE", "Tige de changement de pas", 270, 0.0, atlas="B")
pose(PM.ecrous_avant(), "ECROUS_10_20", E, "FOURCHE", "Écrous avant : butée drapeau", "10-20", 33.0)
pose(PM.ecrou_piston(), "ECROU_200", I, "FOURCHE", "Écrou de piston : butée inversion", 200, 27.5, atlas="B", densite=.7)
pose(PM.coupelle(), "COUPELLE_120", I, "FOURCHE", "Coupelle du ressort et demi-clavettes", "120-275", 9.5, atlas="B", densite=.7, coupe=True)
f = PM.fourche()
pose(f, "FOURCHE_500", I, "FOURCHE", "Fourche : entraîne les cinq galets de pale", 500, 0.0, atlas="B")
p510, v520 = PM.plaque_510()
pose(p510, "PLAQUE_510", I, "FOURCHE", "Plaque en étoile : pousse les manchons bêta", 510, 2.2, atlas="B")
pose(v520, "VIS_520", I, "FOURCHE", "Vis de la plaque en étoile", 520, 3.6, atlas="B", densite=.7)

t550, m540, e530 = PM.beta_mobile()
pose(t550, "TIGES_550", E, "BETA", "Tiges bêta", 550, 0.0)
pose(m540, "MANCHONS_540", E, "BETA", "Manchons poussés par la plaque en étoile", 540, 9.5)
pose(e530, "ECROUS_530", E, "BETA", "Écrous et guides des tiges bêta", "530-610", 0.0)
pose(PM.anneau_630(), "ANNEAU_630", E, "BETA", "Anneau de liaison des tiges bêta", 630, 12.0, atlas="B")
pose(PM.anneau_620(), "ANNEAU_BETA_620", E, "BETA", "Anneau bêta denté lu par les capteurs", 620, -18.0, atlas="B")
pose(lisse(PM.ressorts_beta(), 65), "RESSORTS_590", E, "RESSORT_BETA", "Ressorts de rappel bêta", 590, -10.0, densite=.6)


# plaque signaletique du cylindre
def etiquette():
    p = Piece(); R = 3.060; z0, z1 = 8.75, 10.35; a0, a1 = 100.0, 149.0; n = 10; V, F, U = [], [], []
    x0, y0, w, h = C.ETIQUETTE_PX
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        V += [(*polaire(R, t), z0), (*polaire(R, t), z1)]
    for i in range(n):
        F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        u = lambda k, s: ((x0 + w * k / n) / 4096, (y0 + h * s) / 4096)
        U.append([u(i, 0), u(i + 1, 0), u(i + 1, 1), u(i, 1)])
    return p.ajoute(V, F, U, "etiquette")


et = objet(etiquette(), "ETIQUETTE", recalcul=False)
enregistre(et, "ETIQUETTE", E, "FIXE", "Plaque d'identification du cylindre", "", 19.0, atlas="FIXE")

# ================================================================== 3. pales
DATAS = {}
ch_p, ch_m, bil, jnt = PP.roulement()
PAR_PALE = [("PALE_86DB01B", PP.pale(), "PALES", "Pale composite 86DB01B, bouclier métallique", "86DB01B", (0, 0, 14), "PALE", 1.0),
            ("PIED", PP.pied(), "PALES", "Pied métallique de la pale", "", (0, 0, 14), "B", 1.0),
            ("CONTREPOIDS", PP.contrepoids(), "PALES", "Contrepoids en acier : rappelle la pale vers le drapeau", "", (0, 5, 14), "A", 1.0),
            ("EQUERRE_950", PP.equerre(), I, "Équerre du tourillon de pale", "920-960", (0, 0, 9.0), "B", 1.0),
            ("GALET_970", lisse(PP.galet(), 40), I, "Galet : glisse dans la gorge de la fourche", "970-1000", (0, 0, 7.2), "B", 1.0),
            ("CHEMIN_PALE_1070", ch_p, I, "Chemin de roulement côté pale", 1070, (0, 0, 15.2), "B", .6),
            ("BILLES_1080", lisse(bil, 90), I, "33 billes de 3/8 in", 1080, (0, 0, 16.2), "B", .6),
            ("CHEMIN_MOYEU_1090", ch_m, I, "Chemin de roulement côté moyeu", 1090, (0, 0, 17.2), "B", .6),
            ("JOINT_1050", lisse(jnt, 70), I, "Joint du pied de pale", "1030-1050", (0, 0, 17.6), "B", .5)]
for nom, p, gr, lib, ref, ec, at, de in PAR_PALE:
    me = en_maillage(p.T(S_IN), nom, vers_blender=False, souder=2e-7, angle=getattr(p, "angle", 35.0)); DATAS[nom] = me
    for k in range(5):
        o = bpy.data.objects.new("%s_%d" % (nom, k + 1), me); SC.collection.objects.link(o)
        M = VERS_BLENDER @ PP.mat_pale(k, B0); o.matrix_world = Matrix(M.tolist())
        fixe = nom in ("CHEMIN_MOYEU_1090", "JOINT_1050")
        enregistre(o, "%s_%d" % (nom, k + 1), gr, "FIXE" if fixe else "PALE_%d" % (k + 1), lib, ref, ec, atlas=at, densite=de, repere="pale")

# ================================================================== 4. cone separe
cone = PC.coque(0, **PC.UV_CONE)
enregistre(cone, "CONE_HELICE", "CONE", "CONE", "Cône d'hélice en aluminium, séparé", "", 62.0, atlas="CONE", coupe=True)
pose(PC.vis_cone(), "VIS_CONE", "CONE", "CONE", "Vingt vis du cône, empreinte cruciforme", "", 57.0, atlas="C")
pose(PC.cloison_avant(), "CLOISON_AV", "CONE", "CONE", "Cloison avant : centre le cône sur le cylindre", "", 44.0, atlas="C", densite=.55, coupe=True)
print("geometrie : %.1f s, %d objets" % (time.time() - T0, len(PIECES)))


# ================================================================== 5. depliage et rangement des UV
def ilots(me):
    """Ilots UV d'un maillage : liste de tableaux d'indices de coins."""
    nl = len(me.loops); vi = np.zeros(nl, np.int64); me.loops.foreach_get("vertex_index", vi)
    uv = np.zeros(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    cle = {}; par = list(range(nl))

    def rac(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    q = np.round(uv * 2e4).astype(np.int64)
    st = np.zeros(len(me.polygons), np.int64); tt = st.copy(); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt)
    for s, t in zip(st, tt):
        for i in range(s + 1, s + t):
            a, b = rac(i), rac(s)
            if a != b:
                par[a] = b
    for i in range(nl):
        k = (int(vi[i]), int(q[i, 0]), int(q[i, 1])); j = cle.setdefault(k, i)
        if j != i:
            a, b = rac(i), rac(j)
            if a != b:
                par[a] = b
    d = {}
    for i in range(nl):
        d.setdefault(rac(i), []).append(i)
    return [np.array(x) for x in d.values()], uv


def aires(me, uv):
    """Aire 3D et UV par face, et face de chaque coin."""
    n = len(me.polygons); a3 = np.zeros(n); me.polygons.foreach_get("area", a3)
    au_ = np.zeros(n); fl = np.zeros(len(me.loops), np.int64)
    for p in me.polygons:
        i = np.arange(p.loop_start, p.loop_start + p.loop_total); fl[i] = p.index
        x, y = uv[i, 0], uv[i, 1]; au_[p.index] = abs(0.5 * np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))
    return a3 / IN**2, au_, fl


def aires_uv(me, uv, L, fl):
    return 1.0


def selection(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


SMART = {"MOYEU_AV_295", "MOYEU_AR_295", "CYLINDRE_40", "BUTEE_60", "FOURCHE_500"}
for nom in sorted(SMART):
    o = bpy.data.objects[nom]; print("  depliage", nom, "ilots, tubes fendus :", deplie(o)); normales_ponderees(o)

BILAN = {}


def range_atlas(lettre, x0, y0, cote, taille, marge_px=5):
    objs, vus = [], set()
    for o in PIECES:
        if o["atlas"] == lettre and o.data.name not in vus:
            vus.add(o.data.name); objs.append(o)
    k = 0; total = 0.0; largeur = 40; plus = []; part = {}
    for o in objs:
        me = o.data; isl, uv = ilots(me); a3, au_, fl = aires(me, uv); groupes = {}
        for L in isl:
            f = np.unique(fl[L]); s = math.sqrt(max(a3[f].sum(), 1e-9) / max(au_[f].sum(), 1e-12)) if o.name in SMART else 1.0
            mn, mx = uv[L].min(0), uv[L].max(0)
            if o.data.materials[me.polygons[int(f[0])].material_index].name == "alu_interne":
                s *= .42                                       # interieur du moyeu : cache une fois monte
            groupes.setdefault((round(float(mn[0]), 2), round(float(mn[1]), 2), round(float(mx[0]), 2), round(float(mx[1]), 2), len(L)) + ((k, len(groupes)) if o.name in SMART else ()), []).append((L, s, mn, a3[f].sum()))
        for g in groupes.values():
            for L, s, mn, a in g:
                uv[L] = (uv[L] - mn) * s * o["densite"] / 40.0 + np.array([k % largeur, k // largeur], np.float32)
            t = (np.ptp(uv[g[0][0]], axis=0) * 40).round(1).tolist(); plus.append((max(t), t, o.name))
            k += 1; total += (g[0][1] * o["densite"] * np.sqrt(aires_uv(me, uv, g[0][0], fl))) ** 2 * 0 + float(np.prod(t)); part[o.name] = part.get(o.name, 0) + float(np.prod(t))
        me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel()); me.update()
    selection(objs); SC.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=marge_px / cote, shape_method="CONCAVE", rotate_method="CARDINAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    dens = []
    for o in objs:
        me = o.data; uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
        assert uv.min() > -0.001 and uv.max() < 1.001, (o.name, uv.min(), uv.max())
        uv = (np.array([x0, y0]) + uv * cote) / taille
        me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel()); me.update()
        a3, au_, fl = aires(me, uv.astype(np.float64)); dens.append(math.sqrt(au_.sum() / a3.sum()) * taille / o["densite"])
    BILAN[lettre] = dict(ilots=k, aire_in2=round(total), px_par_pouce=round(float(np.median(dens)), 1))
    print("atlas", lettre, BILAN[lettre], "%.1f s" % (time.time() - T0), "plus grands ilots (in) :", [(n, t) for _, t, n in sorted(plus, reverse=True)[:4]])
    print("     encombrement (in2) :", {n: round(a) for n, a in sorted(part.items(), key=lambda x: -x[1])[:16]})


range_atlas("A", 2150, 2150, 1942, 4096)
range_atlas("B", 2150, 198, 1942, 4096)
range_atlas("C", 1330, 700, 712, 2048, 4)

# ================================================================== 6. squelette et animation du pas
rig = SQ.cree("SQUELETTE_HELICE", collection("SQUELETTE")); arm = rig.data
SC.frame_start, SC.frame_end = 0, 360; SC.render.fps = 30
SQ.anime(rig, bpy.data.actions.new("PROPELLER_PITCH"))

# groupes de sommets : chaque piece suit son os ; les ressorts sont partages entre deux os
for o in PIECES:
    if o["groupe"] == "CONE":
        continue
    n = len(o.data.vertices)
    co = np.zeros(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    if o["os"] == "RESSORT":
        a = -co[:, 1] / IN; w = np.clip((C.RESSORT["avant"] - a) / (C.RESSORT["avant"] - C.A_COUPELLE), 0, 1); paires = (("FOURCHE", w), ("FIXE", 1 - w))
    elif o["os"] == "RESSORT_BETA":
        a = -co[:, 1] / IN; w = np.clip((-2.08 - a) / (-2.08 - (C.ANNEAU_620["avant"] + .54)), 0, 1); paires = (("BETA", w), ("FIXE", 1 - w))
    elif o.name == "FAISCEAUX_DEGIVRAGE":                     # collier et depart de gaine avec la pale, barrette avec la cloison
        w = np.clip((-co[:, 1] / IN + 2.60) / (2.60 - 1.76), 0, 1); w = w * w * (3 - 2 * w); th = np.degrees(np.arctan2(co[:, 2], co[:, 0]))
        paires = [("PALE_%d" % (k + 1), w * (np.abs((th - t + 180) % 360 - 180) < 36)) for k, t in enumerate(C.THETA_PALES)] + [("FIXE", 1 - w)]
    else:
        paires = ((o["os"], None),)
    for nom, w in paires:
        g = o.vertex_groups.get(nom) or o.vertex_groups.new(name=nom)
        if w is None:
            if not (o.data.users > 1 and o.get("_poids")):
                g.add(range(n), 1.0, "REPLACE")
        else:
            for i in range(n):
                if w[i] > 1e-4:
                    g.add([i], float(w[i]), "REPLACE")
    if o.data.users > 1:                                      # maillage partage entre cinq pales : lien direct a l'os
        o.vertex_groups.clear(); M = o.matrix_world.copy()
        o.parent = rig; o.parent_type = "BONE"; o.parent_bone = o["os"]
        b = arm.bones[o["os"]]; o.matrix_parent_inverse = (rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); o.matrix_basis = M
    else:
        o.parent = rig; m = o.modifiers.new("Squelette", "ARMATURE"); m.object = rig
SC.frame_set(int(round(90 - C.BETA_PETIT_PAS)))

# ================================================================== 7. bilan et sauvegarde
bilan = {}
for o in PIECES:
    o.data.calc_loop_triangles(); bilan[o.name] = len(o.data.loop_triangles)
gr = {}
for o in PIECES:
    gr[o["groupe"]] = gr.get(o["groupe"], 0) + bilan[o.name]
print("triangles par groupe", gr, "total", sum(gr.values()))
SC.unit_settings.system = "METRIC"; SC.unit_settings.length_unit = "MILLIMETERS"
SC["source"] = "Helice Hartzell 5D31-NK366B1 / 86DB01B du TBM 960"
os.makedirs(SORTIE, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SORTIE, "etape1.blend"), compress=True)
print("fini en %.1f s" % (time.time() - T0))
