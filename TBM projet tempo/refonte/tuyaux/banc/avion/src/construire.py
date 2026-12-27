# -*- coding: utf-8 -*-
"""Construit le fichier maitre de l'helice du TBM 960.
blender --background --python construire.py -- <dossier de sortie>"""
import sys, os, math, json, time, subprocess, hashlib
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
E = "MECANISME"
av, ar = PM.moyeu()
pose(av, "MOYEU_AV_295", E, "FIXE", "Demi-moyeu avant, aluminium usiné", 295, 7.0, coupe=True)
pose(ar, "MOYEU_AR_295", E, "FIXE", "Demi-moyeu arrière, bride moteur", 295, -4.0, coupe=True)
v, g = PM.visserie_moyeu()
pose(v, "BOULONS_430", E, "FIXE", "Dix boulons de serrage du moyeu, 3/8 in", "430-460", 12.5)
pose(g, "GRAISSEURS_470", E, "FIXE", "Graisseurs et bouchons des paliers de pale", "470-480", -4.0)
pose(PM.boulons_flasque(), "BOULONS_412", E, "FIXE", "Huit boulons de fixation sur l'arbre du PT6", "412", -8.0)
cy = PM.cylindre()
pose(cy, "CYLINDRE_40", E, "FIXE", "Cylindre hydraulique du changement de pas", 40, 19.0, coupe=True)
vis, butee, p50, v50 = PM.accessoires_cylindre()
pose(vis, "VIS_90", E, "FIXE", "Vis de fixation du cylindre", "90-95", 21.5)
pose(butee, "BUTEE_60", E, "FIXE", "Plaque de butée de pas", 60, 28.5, coupe=True)
pose(p50, "PLAQUE_50", E, "FIXE", "Plaque anti-rotation, verrouillée dans l'encoche", 50, 30.5)
pose(v50, "VIS_70", E, "FIXE", "Vis de la plaque anti-rotation", "70-80", 32.0)
cl, ent, bc = PM.cloison_arriere()
pose(cl, "CLOISON_AR", E, "FIXE", "Cloison arrière du cône", "", -12.0, atlas="B", coupe=True)
pose(ent, "ENTRETOISES", E, "FIXE", "Entretoises de la cloison", "", -9.0)
pose(bc, "BAGUE_DEGIVRAGE", E, "FIXE", "Bague collectrice du dégivrage électrique", "", -14.5, atlas="B", densite=.8)
pose(lisse(PM.faisceaux_degivrage(), 50), "FAISCEAUX_DEGIVRAGE", E, "FIXE", "Faisceaux du dégivrage des pales, colliers et barrettes à bornes", "", -12.0, atlas="B", densite=.8)
pose(PM.masses_equilibrage(), "MASSES_EQUILIBRAGE", E, "FIXE", "Masses d'équilibrage sur la cloison", "", -11.0, atlas="B", densite=.8)

# ================================================================== 2. ensemble mobile
pose(PM.tige_270(), "TIGE_270", E, "FOURCHE", "Tige de changement de pas", 270, 0.0, atlas="B")
pose(PM.ecrous_avant(), "ECROUS_10_20", E, "FOURCHE", "Écrous avant : butée drapeau", "10-20", 33.0)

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
PAR_PALE = [("PALE_86DB01B", PP.pale(), "PALES", "Pale composite 86DB01B, bouclier métallique", "86DB01B", (0, 0, 14), "PALE", 1.0),
            ("PIED", PP.pied(), "PALES", "Pied métallique de la pale", "", (0, 0, 14), "B", 1.0),
            ("CONTREPOIDS", PP.contrepoids(), "PALES", "Contrepoids en acier : rappelle la pale vers le drapeau", "", (0, 5, 14), "A", 1.0)]
for nom, p, gr, lib, ref, ec, at, de in PAR_PALE:
    me = en_maillage(p.T(S_IN), nom, vers_blender=False, souder=2e-7, angle=getattr(p, "angle", 35.0)); DATAS[nom] = me
    for k in range(5):
        o = bpy.data.objects.new("%s_%d" % (nom, k + 1), me); SC.collection.objects.link(o)
        M = VERS_BLENDER @ PP.mat_pale(k, B0); o.matrix_world = Matrix(M.tolist())
        enregistre(o, "%s_%d" % (nom, k + 1), gr, "PALE_%d" % (k + 1), lib, ref, ec, atlas=at, densite=de, repere="pale")

# ================================================================== 4. cone separe
cone = PC.coque(0)
enregistre(cone, "CONE_HELICE", "CONE", "CONE", "Cône d'hélice en aluminium, séparé", "", 62.0, atlas="C", coupe=True)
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


SMART = {"MOYEU_AV_295", "MOYEU_AR_295", "CYLINDRE_40", "BUTEE_60"}
for nom in sorted(SMART):
    o = bpy.data.objects[nom]; print("  depliage", nom, "ilots, tubes fendus :", deplie(o)); normales_ponderees(o)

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
    if o["os"] == "RESSORT_BETA":
        a = -co[:, 1] / IN; w = np.clip((-2.08 - a) / (-2.08 - (C.ANNEAU_620["avant"] + .54)), 0, 1); paires = (("BETA", w), ("FIXE", 1 - w))
    elif o.name == "FAISCEAUX_DEGIVRAGE":                     # collier et depart de gaine avec la pale, barrette avec la cloison
        w = np.clip((-co[:, 1] / IN + 2.42) / (2.42 - 1.76), 0, 1); w = w * w * (3 - 2 * w); th = np.degrees(np.arctan2(co[:, 2], co[:, 0]))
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

# ================================================================== 6 bis. triangles que personne ne voit : retires a la source, avant le rangement des planches
VUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "outils", "vus.exe")
CALAGES = (C.BETA_DRAPEAU, 62.0, B0, C.BETA_PETIT_PAS, 5.0, C.BETA_REVERSE)      # drapeau, a mi-course, petit pas, inversion
PIXELS_VUS = 200                                               # un triangle qui couvre moins de 200 pixels sur 240 millions disparait : au fond d'une fente, devant le noir du cone
assez = lambda v, aire: v >= np.maximum(3, PIXELS_VUS * np.minimum(1, aire / 10.0))      # aire en mm2 : sous 10 mm2, le seuil baisse avec la taille, sinon une surface en petits triangles serait percee


def en_triangles(o):
    """Coupe les faces en triangles sans changer les normales : une grande face percee de trous se voit rarement en entier, et chaque triangle est juge pour lui-meme."""
    me = o.data; N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); me.attributes.new("n0", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", N)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY"); bm.to_mesh(me); bm.free()
    N = np.zeros(len(me.loops) * 3, np.float32); me.attributes["n0"].data.foreach_get("vector", N); me.attributes.remove(me.attributes["n0"]); me.normals_split_custom_set(N.reshape(-1, 3).tolist()); me.update()


def aires_mm2(o):
    """aire de chaque face, en mm2, piece posee"""
    a = np.zeros(len(o.data.polygons), np.float32); o.data.polygons.foreach_get("area", a); return a * 1e6


def nez_fixe():
    """Triangles fixes du nez (levre du capot, avant du moteur, arbre) dans le repere de l'helice, en metres : ils cachent l'arriere du cone, capot ouvert ou ferme. Lus dans le modele de reference, qui ne change plus."""
    from gltf_np import Modele, trs
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference_model"); inv = np.linalg.inv(trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))); L = []      # noeud TBM960_AXE_HELICE
    for nom in ("TBM960_CAPOT", "TBM960_MOTEUR"):
        m = Modele(os.path.join(R, nom + "_LOD0.gltf")); an = {m.N[c["target"]["node"]]["name"] for a in m.j.get("animations", []) for c in a["channels"]}
        for n, (i, k), mat, X, I in m.morceaux(None):
            if set(m.ancetres(i)) & an or "invisible" in str(mat.get("extensions", {})) or any(w in mat.get("name", "") for w in ("CLIC", "COLLISION")): continue
            T = ((np.c_[X, np.ones(len(X))] @ inv.T)[:, :3] @ VERS_BLENDER[:3, :3].T)[I]; c = T.mean(1); L.append(T[(np.hypot(c[:, 0], c[:, 2]) < 16 * IN) & (c[:, 1] < 14 * IN)])
    return np.concatenate(L)


NEZ = nez_fixe()


def triangle_scene(b, tour=0.0):
    """Toutes les pieces au calage b, cone pose, helice tournee de <tour> degres devant le nez fixe : triangles en metres, et pour chacun la piece (-1 : le nez) et la face. Une face vue de dos est transparente, comme dans le jeu."""
    SC.frame_set(int(90 - b), subframe=(90 - b) % 1); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); T, P, Q = [], [], []
    for k, o in enumerate(PIECES):
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); M = np.array(e.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        v, f = np.zeros(len(me.loop_triangles) * 3, np.int32), np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", v); me.loop_triangles.foreach_get("polygon_index", f)
        T.append(co[v.reshape(-1, 3)]); P.append(np.full(len(f), k)); Q.append(f); e.to_mesh_clear()
    a = math.radians(-tour); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); T.append(NEZ @ R.T); P.append(np.full(len(NEZ), -1)); Q.append(np.zeros(len(NEZ), np.int32))
    return np.concatenate(T).astype(np.float32), np.concatenate(P), np.concatenate(Q)


def rayons(mode, T, drap, *reste):
    f = os.path.join(SORTIE, "rayons_tmp"); open(f + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.tobytes()); np.asarray(drap, np.uint8).tofile(f + ".drap")
    r = subprocess.run([VUS, mode, f + ".tri", f + ".drap", f + ".oct"] + [str(x) for x in reste], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
    return np.fromfile(f + ".oct", np.uint16 if mode == "fuite" else np.int32), r.stdout.strip().splitlines()[-1]


def cameras():
    """Un oeil a 25, 45 et 90 cm de chaque decoupe et de l'arriere de la cloison, dans toutes les directions."""
    K = []; n = 46; i = np.arange(n) + .5; ph = math.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / n; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1)
    buts = [np.array([*polaire(8.4, t), -.8]) for t in C.THETA_PALES] + [np.array([*polaire(6.0, t), -4.2]) for t in (90, 210, 330)] + [np.array([0, 0, -4.0])]
    for but in buts:
        for d in D:
            for r in (10.0, 18.0, 36.0):
                o = but + d * r
                if np.hypot(o[0], o[1]) < float(C.rayon_cone(o[2])) + .5 and C.A_CONE_AR < o[2] < C.A_CONE_AV:
                    continue                                       # dans le cone
                x = np.cross(d, (0, 1, 0)); x /= np.linalg.norm(x) + 1e-9; B = VERS_BLENDER[:3, :3]; K.append(np.r_[B @ o * IN, B @ -d, B @ x, .30 if r < 40 else .2])
    return np.array(K, np.float32)


# ------------------------------------------------------------------ allegement : debut
def allege(X, T, A, M, tol, bord=1.6, ang=24.0, tuv=2.0, P=None, tp=.03):
    """Fusion d'aretes qui ne cree aucun sommet : chaque sommet garde place, UV et normale d'origine. Millimetres.
    X sommets, T triangles, A (n, 3, 5) UV et normale de chaque coin, M matiere, tol ecart permis de chaque triangle, bord ecart permis le long d'un bord ouvert (limite des faces cachees), P poids d'un os par sommet (piece souple).
    Un sommet ne quitte jamais une couture, une arete vive ou une limite de matiere. Chaque point retire reste a moins de tol de la nouvelle surface, avec moins de tuv mm de glissement de la planche et moins de ang degres d'ecart de normale. Rend (sommets gardes, triangles, coins, matieres)."""
    import heapq
    ca, X = math.cos(math.radians(ang)), [tuple(map(float, p)) for p in X]; T = [list(map(int, t)) for t in T]; A = [[tuple(map(float, c)) for c in t] for t in A]; tol = [float(x) for x in tol]; M = list(M); P = [0.0] * len(X) if P is None else [float(x) for x in P]
    inc = [set() for _ in X]
    for i, t in enumerate(T):
        for v in t: inc[v].add(i)
    # echelle de la planche, par triangle (unite d'UV par mm) ; numero de coin : meme sommet, meme matiere, meme UV, meme normale
    x, a = np.array(X)[np.array(T)], np.array(A); s3 = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1); d1, d2 = a[:, 1, :2] - a[:, 0, :2], a[:, 2, :2] - a[:, 0, :2]; s2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); ok = (s3 > 1e-6) & (s2 > 0); ech = float(np.sqrt(np.median(s2[ok] / s3[ok]))) if ok.any() else 1.0; W = [[0, 0, 0] for _ in T]; nw = 0
    for v, L in enumerate(inc):
        G = []
        for i in L:
            k = T[i].index(v); c = A[i][k]
            for g, d, m in G:
                if m == M[i] and abs(c[0] - d[0]) + abs(c[1] - d[1]) < .02 * ech and c[2] * d[2] + c[3] * d[3] + c[4] * d[4] > .9976: W[i][k] = g; break
            else: nw += 1; G.append((nw, c, M[i])); W[i][k] = nw
    pts = [[] for _ in T]; ligne = {}; ver = [0] * len(X); tas = []

    def seg(p, a, b):
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; l = dx * dx + dy * dy + dz * dz; t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy + (p[2] - a[2]) * dz) / l if l > 0 else 0; t = 0 if t < 0 else 1 if t > 1 else t; return math.sqrt((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2 + (p[2] - a[2] - t * dz) ** 2)

    def proche(p, a, b, c):
        """point le plus proche sur un triangle : distance carree, coordonnees barycentriques (Ericson)"""
        ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2]); ap = (p[0] - a[0], p[1] - a[1], p[2] - a[2]); d1 = ab[0] * ap[0] + ab[1] * ap[1] + ab[2] * ap[2]; d2 = ac[0] * ap[0] + ac[1] * ap[1] + ac[2] * ap[2]
        if d1 <= 0 and d2 <= 0: r = (1., 0., 0.)
        else:
            bp = (p[0] - b[0], p[1] - b[1], p[2] - b[2]); d3 = ab[0] * bp[0] + ab[1] * bp[1] + ab[2] * bp[2]; d4 = ac[0] * bp[0] + ac[1] * bp[1] + ac[2] * bp[2]
            if d3 >= 0 and d4 <= d3: r = (0., 1., 0.)
            else:
                vc = d1 * d4 - d3 * d2
                if vc <= 0 and d1 >= 0 and d3 <= 0: v = d1 / (d1 - d3) if d1 != d3 else 0.; r = (1 - v, v, 0.)
                else:
                    cp = (p[0] - c[0], p[1] - c[1], p[2] - c[2]); d5 = ab[0] * cp[0] + ab[1] * cp[1] + ab[2] * cp[2]; d6 = ac[0] * cp[0] + ac[1] * cp[1] + ac[2] * cp[2]
                    if d6 >= 0 and d5 <= d6: r = (0., 0., 1.)
                    else:
                        vb = d5 * d2 - d1 * d6
                        if vb <= 0 and d2 >= 0 and d6 <= 0: w = d2 / (d2 - d6) if d2 != d6 else 0.; r = (1 - w, 0., w)
                        else:
                            va = d3 * d6 - d5 * d4
                            if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0: w = (d4 - d3) / ((d4 - d3) + (d5 - d6)) if (d4 - d3) + (d5 - d6) else 0.; r = (0., 1 - w, w)
                            else: s = va + vb + vc; r = (va / s, vb / s, vc / s) if s else (1., 0., 0.)
        q = [r[0] * a[k] + r[1] * b[k] + r[2] * c[k] - p[k] for k in (0, 1, 2)]; return q[0] * q[0] + q[1] * q[1] + q[2] * q[2], r

    def voisins(v):
        d = {}
        for i in inc[v]:
            for w in T[i]:
                if w != v: d.setdefault(w, []).append(i)
        return d

    def lisse_(v, w, L):
        i, j = L; a, b, c, d = T[i].index(v), T[i].index(w), T[j].index(v), T[j].index(w); return W[i][a] == W[j][c] and W[i][b] == W[j][d]

    def essai(v, u, nv, feats, lots, fait=False):
        """cout de la fusion v -> u (1 : a la limite permise), ou None ; fait : liste de ce qui change"""
        com = {w for i in inc[u] for w in T[i]} & set(nv) - {u}
        if len(com) != len(nv[u]): return None
        pire = 0.0; ch = []; pv = X[v]
        if feats:
            w2 = feats[0] if feats[1] == u else feats[1]; k1, k2 = (min(v, u), max(v, u)), (min(v, w2), max(v, w2)); lim = bord if len(nv[u]) == 1 else min(tol[i] for i in nv[u]); L = ligne.get(k1, []) + ligne.get(k2, []) + [pv]; e = max(seg(p, X[u], X[w2]) for p in L) / lim
            if e > 1 or w2 in com and len(nv[u]) == 1 and len(inc[v]) == 1: return None
            pire = e
        else: w2, L = None, None
        for lot in lots:
            pa = [i for i in lot if u in T[i]]
            if not pa: return None
            k = T[pa[0]].index(u); au, wu = A[pa[0]][k], W[pa[0]][k]; neufs = []
            for i in lot:
                if u in T[i]: continue
                t = T[i]; k = t.index(v); n = [u if w == v else w for w in t]; c = [au if q == k else A[i][q] for q in (0, 1, 2)]; p0, p1, p2 = X[n[0]], X[n[1]], X[n[2]]; e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]); e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]); nx, ny, nz = e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]; l = math.sqrt(nx * nx + ny * ny + nz * nz)
                m2 = max(e1[0] ** 2 + e1[1] ** 2 + e1[2] ** 2, e2[0] ** 2 + e2[1] ** 2 + e2[2] ** 2, (e2[0] - e1[0]) ** 2 + (e2[1] - e1[1]) ** 2 + (e2[2] - e1[2]) ** 2)
                if l < 1e-7 or l < .012 * m2: return None                       # triangle ecrase
                for q in c:
                    if nx * q[2] + ny * q[3] + nz * q[4] < .5 * l: return None        # retourne, ou trop loin de ses normales
                g = c[1], c[2], c[0]; du1, dv1, du2, dv2 = c[1][0] - c[0][0], c[1][1] - c[0][1], c[2][0] - c[0][0], c[2][1] - c[0][1]; o = [A[i][q] for q in (0, 1, 2)]
                if (du1 * dv2 - dv1 * du2) * ((o[1][0] - o[0][0]) * (o[2][1] - o[0][1]) - (o[1][1] - o[0][1]) * (o[2][0] - o[0][0])) < 0: return None      # planche retournee
                neufs.append((i, n, c, [wu if q == k else W[i][q] for q in (0, 1, 2)], []))
            if not neufs: return None
            j = lot[0]; k = T[j].index(v); L_ = [(pv, A[j][k], P[v])] + [q for i in lot for q in pts[i]]
            for q in L_:
                b = None
                for nf in neufs:
                    d, r = proche(q[0], X[nf[1][0]], X[nf[1][1]], X[nf[1][2]])
                    if b is None or d < b[0]: b = (d, r, nf)
                d, r, nf = b; e = math.sqrt(d) / tol[nf[0]]; c = nf[2]
                if feats and len(nv[u]) == 1: e *= tol[nf[0]] / bord if e > 1 else 1.0                     # le bord des faces cachees peut reculer
                if e > 1: return None
                if e > pire: pire = e
                f = [r[0] * c[0][k_] + r[1] * c[1][k_] + r[2] * c[2][k_] for k_ in range(5)]; g = q[1]; lib = d > .04 and feats and len(nv[u]) == 1
                if not lib:
                    if math.hypot(f[0] - g[0], f[1] - g[1]) > tuv * ech: return None
                    l = math.sqrt(f[2] ** 2 + f[3] ** 2 + f[4] ** 2) or 1.0; co = (f[2] * g[2] + f[3] * g[3] + f[4] * g[4]) / l
                    if co < ca: return None
                    pire = max(pire, .6 * (1 - co) / (1 - ca))
                if abs(r[0] * P[nf[1][0]] + r[1] * P[nf[1][1]] + r[2] * P[nf[1][2]] - q[2]) > tp: return None
                if fait: nf[4].append(q)
            ch.append((lot, neufs))
        pu = X[u]; pire += .0006 * math.sqrt((pu[0] - pv[0]) ** 2 + (pu[1] - pv[1]) ** 2 + (pu[2] - pv[2]) ** 2); return (pire, ch, w2, L) if fait else pire

    def etat(v):
        """voisins, aretes a garder autour de v, secteurs"""
        nv = voisins(v)
        if not nv or any(len(L) > 2 for L in nv.values()): return None
        feats = [w for w, L in nv.items() if len(L) == 1 or not lisse_(v, w, L)]
        if len(feats) not in (0, 2): return None
        reste, lots = set(inc[v]), []
        while reste:
            q = [reste.pop()]; lot = []
            while q:
                i = q.pop(); lot.append(i)
                for w in T[i]:
                    if w != v and w not in feats:
                        for j in nv[w]:
                            if j in reste: reste.discard(j); q.append(j)
            lots.append(lot)
        if len(lots) != (1 if not feats or len(nv[feats[0]]) == 1 else 2): return None
        return nv, feats, lots

    def pousse(v):
        e = etat(v)
        if e is None: return
        nv, feats, lots = e; b = None
        for u in (feats or nv):
            c = essai(v, u, nv, feats, lots)
            if c is not None and (b is None or c < b[0]): b = (c, u)
        if b: heapq.heappush(tas, (b[0], v, b[1], ver[v]))

    for v in range(len(X)): pousse(v)
    while tas:
        c, v, u, n = heapq.heappop(tas)
        if ver[v] != n or not inc[v]: continue
        e = etat(v)
        if e is None or u not in e[0]: continue
        r = essai(v, u, *e, fait=True)
        if r is None: continue
        _, ch, w2, L = r
        if w2 is not None:
            for w in (u, w2): ligne.pop((min(v, w), max(v, w)), None)
            ligne[(min(u, w2), max(u, w2))] = L
        autour = set()
        for lot, neufs in ch:
            for i in lot:
                if u in T[i]:
                    for w in T[i]: inc[w].discard(i); autour.add(w)
                    T[i] = None; pts[i] = []
            for i, n_, c_, w_, p_ in neufs:
                T[i], A[i], W[i], pts[i] = n_, c_, w_, p_; inc[u].add(i); autour.update(n_)
        inc[v] = set(); autour.discard(v)
        for w in autour: ver[w] += 1
        for w in autour: pousse(w)
    I = [i for i, t in enumerate(T) if t is not None]; g = sorted({v for i in I for v in T[i]}); r = {v: k for k, v in enumerate(g)}
    return np.array(g, np.int64), np.array([[r[v] for v in T[i]] for i in I], np.int64), np.array([A[i] for i in I]), [M[i] for i in I]
# ------------------------------------------------------------------ allegement : fin

# ecart permis a l'allegement, en mm ; (piece, matiere) l'emporte sur (piece). Ce qui se voit a 30 cm dans une decoupe est tenu a moins de 0,2 mm, le fond a 0,4
TOLERANCE = {"PIED": .20, "CONTREPOIDS": .28, "FAISCEAUX_DEGIVRAGE": .25, "MOYEU_AV_295": .50, "MOYEU_AR_295": .65, "BOULONS_430": .45, "GRAISSEURS_470": .40, "ENTRETOISES": .50, "BOULONS_412": .60, "CLOISON_AR": .70, ("CLOISON_AR", "alu_poli"): .12,
             "BAGUE_DEGIVRAGE": .75, "ANNEAU_BETA_620": .55, "ECROUS_530": .50, "RESSORTS_590": .50, "MASSES_EQUILIBRAGE": .35, "TIGE_270": .60, "ANNEAU_630": .70, "TIGES_550": .60, "MANCHONS_540": .70, "CYLINDRE_40": .70, "VIS_CONE": .015, "CLOISON_AV": .70}
ANGLE = {"CLOISON_AR": 6.0, "PIED": 9.0, "VIS_CONE": 6.0, "BAGUE_DEGIVRAGE": 14.0}
BORD = {"CLOISON_AR": .15, "PIED": .35, "VIS_CONE": .10}      # ecart permis le long de la limite des faces cachees, en mm (1,6 ailleurs)
#      ANGLE : ecart de normale permis, en degres (24 ailleurs) : sur un bord poli, un coin couche vers le chanfrein casse le reflet en bandes


def maille(o):
    """Sommets (mm), triangles, coins (UV, normale), matiere, face d'origine, et poids de l'os fixe si la piece est souple."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); X = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", X); v, l, f = np.zeros(n * 3, np.int32), np.zeros(n * 3, np.int32), np.zeros(n, np.int32); me.loop_triangles.foreach_get("vertices", v); me.loop_triangles.foreach_get("loops", l); me.loop_triangles.foreach_get("polygon_index", f)
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); m = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", m); A = np.c_[uv.reshape(-1, 2), N.reshape(-1, 3)].astype(np.float64)[l].reshape(-1, 3, 5); P = None
    if len(o.vertex_groups) > 1:
        i = o.vertex_groups["FIXE"].index; P = np.array([next((g.weight for g in s.groups if g.group == i), 0.0) for s in me.vertices])
    return X.reshape(-1, 3) * 1000, v.reshape(-1, 3), A, m[f], f, P


def allege_piece(o):
    """Remplace le maillage d'une piece par sa version allegee ; le resultat est garde dans <travail>/allege et relu tant que la piece et la tolerance ne changent pas."""
    nom = o.data.name.split(".")[0]; X, T, A, m, _, P = maille(o); me = o.data; mats = [x.name for x in me.materials]; tol = np.array([TOLERANCE.get((nom, mats[k]), TOLERANCE.get(nom, .3)) for k in range(len(mats))])[m]; poids = {g.name: np.zeros(len(X)) for g in o.vertex_groups}
    for s in me.vertices:
        for g in s.groups: poids[o.vertex_groups[g.group].name][s.index] = g.weight
    h = hashlib.md5(repr((nom, len(X), len(T))).encode()); [h.update(np.round(x, 4).astype(np.float32).tobytes()) for x in (X, A, T, m, tol, np.array([ANGLE.get(nom, 24.0), BORD.get(nom, 1.6)]), np.zeros(1) if P is None else P)]; f = os.path.join(SORTIE, "allege", "%s_%s.npz" % (nom, h.hexdigest()[:12])); os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.environ.get("VUES") == "pieces":
        np.savez_compressed(f[:-4] + ".a_faire.npz", X=X, T=T, A=A, m=m, tol=tol, P=np.zeros(0) if P is None else P); return len(T), len(T)
    if os.path.exists(f): Z = np.load(f); g, t, a, m2 = Z["g"], Z["t"], Z["a"], Z["m"]
    else: g, t, a, m2 = allege(X, T, A, m, tol, ang=ANGLE.get(nom, 24.0), bord=BORD.get(nom, 1.6), P=P); m2 = np.array(m2); np.savez_compressed(f, g=g, t=t, a=a, m=m2)
    me.clear_geometry(); me.from_pydata((X[g] / 1000).tolist(), [], t.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(t)); me.polygons.foreach_set("material_index", m2.astype(np.int32)); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", a[..., :2].astype(np.float32).ravel()); me.update(); assert len(me.polygons) == len(t); me.normals_split_custom_set(a[..., 2:].reshape(-1, 3).tolist()); me.update()
    if poids: o.vertex_groups.clear(); [o.vertex_groups.new(name=n) for n in poids]      # vider un maillage efface aussi les noms de ses groupes
    for n, w in poids.items():
        for i, x in enumerate(w[g]):
            if x > 1e-4: o.vertex_groups[n].add([i], float(x), "REPLACE")
    return len(T), len(t)


def retire(o, garde):
    """Retire les faces cachees sans changer les normales de celles qui restent."""
    me = o.data; N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); me.attributes.new("n0", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", N)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(~garde)[0]], context="FACES"); bm.to_mesh(me); bm.free()
    N = np.zeros(len(me.loops) * 3, np.float32); me.attributes["n0"].data.foreach_get("vector", N); me.attributes.remove(me.attributes["n0"]); me.normals_split_custom_set(N.reshape(-1, 3).tolist()); me.update()


def retire_caches(n=250, fils=6):
    """Une face est gardee si elle couvre au moins PIXELS_VUS pixels dans la somme des vues de cameras() aux six calages (240 millions de pixels), nez du capot en place ; ensuite les autres sont retirees pour de bon, on regarde de nouveau, et on rend toute face dont le manque se verrait.
    Le resultat est garde dans <travail>/faces_vues.npz : une construction dont la forme n'a pas change le relit au lieu de refaire le calcul (10 a 30 minutes).
    VUES dans l'environnement : ecrit = ecrit la scene (vus_scene.npz) et s'arrete, helice_cales_tablette/outils/voir_faces.py fait alors le calcul sans tenir Blender ouvert ; pieces = ecrit les pieces a alleger et s'arrete, helice_cales_tablette/outils/allege_pieces.py les allege de meme."""
    deja = set()
    for o in PIECES:
        if o.data.name not in deja and not o.name.startswith("PALE_") and o.name != "CONE_HELICE": deja.add(o.data.name); en_triangles(o)
    cles = [o.data.name for o in PIECES]; VU = {}; TN = {}; h = hashlib.md5(repr((CALAGES, len(NEZ), "triangles")).encode()); AIRE = {o.data.name: aires_mm2(o) for o in PIECES}
    for o in PIECES:
        if o.data.name not in VU:
            VU[o.data.name] = np.zeros(len(o.data.polygons), bool); o.data.calc_loop_triangles(); TN[o.data.name] = len(o.data.loop_triangles)
    pales_ = [k for k, o in enumerate(PIECES) if o.name.startswith("PALE_")]; fige = pales_ + [k for k, o in enumerate(PIECES) if o.name == "CONE_HELICE"]      # la pale et la coque ne sont pas entamees ; on releve seulement ou le dedans de la coque est vu
    for o in PIECES:
        co = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); h.update(o.name.encode()); h.update(np.round(co, 6).tobytes()); h.update(np.round(np.array(o.matrix_world), 5).astype(np.float32).tobytes())
    f = os.path.join(SORTIE, "faces_vues.npz"); T0_ = time.time(); connu = os.path.exists(f) and str(np.load(f)["cle"]) == h.hexdigest()
    if connu:
        Z = np.load(f); VU = {n: Z["v_" + n] for n in VU}; print("faces vues : relues dans", f)
    S = [] if connu else [triangle_scene(b, 12.0 * i) for i, b in enumerate(CALAGES)]
    if S and os.environ.get("VUES") == "ecrit":
        np.savez(os.path.join(SORTIE, "vus_scene.npz"), cle=h.hexdigest(), cles=np.array(cles), pales=pales_, fige=fige, faces=[len(o.data.polygons) for o in PIECES], cam=cameras(), calages=CALAGES, **{"%s%d" % (n, i): v for i, s in enumerate(S) for n, v in zip("TPQ", s)}); print("scene ecrite :", len(S[0][0]), "triangles par calage"); sys.stdout.flush(); os._exit(0)
    px = {n: np.zeros(len(v), np.int64) for n, v in VU.items()}; K = cameras(); open(os.path.join(SORTIE, "rayons_tmp.cam"), "wb").write(np.int32(len(K)).tobytes() + K.tobytes())
    for b, (T, P, Q) in zip(CALAGES, S):
        r, txt = rayons("vues", T, np.zeros(len(T), np.uint8), os.path.join(SORTIE, "rayons_tmp.cam"), 190, fils)
        for k in range(len(PIECES)):
            np.add.at(px[cles[k]], Q[P == k], r[P == k])
        print("     calage %5.1f :" % b, txt, flush=True)
    if S:
        VU = {n: assez(v, AIRE[n]) for n, v in px.items()}
    k = next(i for i, o in enumerate(PIECES) if o.name == "CONE_HELICE"); me = PIECES[k].data; mat = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mat); ce = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("center", ce)
    a = -ce.reshape(-1, 3)[:, 1] / IN; print("     dedans du cone : vu jusqu'a a = %.2f po (arc %.1f ; la face interieure commence a l'arc %.1f)" % (a[(mat == 1) & VU["CONE_HELICE"]].max(), PC.arc_de(a[(mat == 1) & VU["CONE_HELICE"]].max()), PC.M_DEDANS))
    for tour in range(0 if connu else 5):                          # verification par l'image : aucun trou visible
        rendu = 0; manque = {n: np.zeros(len(v), np.int64) for n, v in VU.items()}
        for b, (T, P, Q) in zip(CALAGES, S):
            ote = np.concatenate([~VU[cles[k]][Q[P == k]] if k not in fige else np.zeros((P == k).sum(), bool) for k in range(len(PIECES))] + [np.zeros((P < 0).sum(), bool)])
            r, txt = rayons("vues", T, ote * 8, os.path.join(SORTIE, "rayons_tmp.cam"), 190, fils)
            for k in range(len(PIECES)):
                q = (P == k) & ote; np.add.at(manque[cles[k]], Q[q], r[q])
        for n_, v in manque.items():
            rendu += int(assez(v, AIRE[n_]).sum()); VU[n_] |= assez(v, AIRE[n_])
        print("     cameras, tour %d : %d triangles a rendre ; %s" % (tour + 1, rendu, txt), flush=True)
        if not rendu:
            break
    np.savez_compressed(f, cle=h.hexdigest(), **{"v_" + n: v for n, v in VU.items()}); bil = {}
    for o in PIECES:
        n = o.data.name
        if n in bil or PIECES.index(o) in fige:
            continue
        g = VU[n]
        if not g.all():
            retire(o, g)
        o.data.calc_loop_triangles(); reste = len(o.data.loop_triangles); bil[n] = (TN[n], reste, allege_piece(o)[1] if reste else 0)
    for f in ("tri", "drap", "oct", "cam", "oct.cam", "oct.trou"):
        f = os.path.join(SORTIE, "rayons_tmp." + f)
        if os.path.exists(f):
            os.remove(f)
    for o in [o for o in PIECES if not len(o.data.polygons)]:      # piece entierement cachee
        print("     jamais vue, retiree :", o.name); PIECES.remove(o); bpy.data.objects.remove(o)
    if os.environ.get("VUES") == "pieces":
        print("pieces a alleger ecrites"); sys.stdout.flush(); os._exit(0)
    print("faces cachees retirees et pieces allegees en %.0f s :" % (time.time() - T0_), {k: "%d -> %d -> %d" % v for k, v in sorted(bil.items(), key=lambda e: -e[1][0])}); print("     mecanisme et cone : %d triangles, %d vus, %d apres allegement" % tuple(sum(v[i] * (5 if k.split(".")[0] in ("PIED", "CONTREPOIDS") else 1) for k, v in bil.items()) for i in (0, 1, 2))); json.dump(bil, open(os.path.join(SORTIE, "faces_cachees.json"), "w"), indent=1); return bil


os.makedirs(SORTIE, exist_ok=True); retire_caches()

# ================================================================== 7. rangement des planches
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
uv0 = np.zeros(len(cone.data.loops) * 2, np.float32); cone.data.uv_layers[0].data.foreach_get("uv", uv0); uv0 = uv0.reshape(-1, 2).astype(np.float64).copy()
range_atlas("C", 6, 6, 2036, 2048, 6)
uv1 = np.zeros(len(cone.data.loops) * 2, np.float32); cone.data.uv_layers[0].data.foreach_get("uv", uv1); A = PC.releve_uv(uv0, uv1.reshape(-1, 2)); SC["UV_CONE"] = json.dumps(A)      # l'exporteur y place la coque de chaque niveau de detail
print("     cone : px par pouce", {k: round(math.sqrt(abs(v[0] * v[4] - v[1] * v[3])) * 2048, 1) for k, v in A.items()})

SC.frame_set(int(round(90 - C.BETA_PETIT_PAS)))

# ================================================================== 8. bilan et sauvegarde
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
