# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du moteur et du capot pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter_moteur.py -- <dossier du projet> [dossier de cache]

Deux modeles, a la meme origine que l'helice (centre du plan de calage) :
  TBM960_MOTEUR : COMPARTIMENT_MOTEUR (moteur et entourage, masquable portes fermees), MOTEUR_OUVERTURES (ce qui se voit par la prise d'air et les
                  echappements), MOTEUR_PUITS (ce qui se voit du compartiment par le puits de train), ARBRE_HELICE (tourne avec l'helice), BOUCHON_HUILE
                  (anime, avec point d'attache de la jauge)
  TBM960_CAPOT  : CAPOT_FIXE, AMORCE_FUSELAGE, PORTE_G et PORTE_D animees, chacune avec son tirant
Un maillage ne depasse jamais 65 000 sommets exportes : au-dela, les pieces suivantes vont dans un second maillage, CAPOT_FIXE_2 par exemple."""
import sys, os, math, json, time, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix
import msfs, articulations as AR, atlas as AT, pieces_capot as PC, coque_lointaine as CL
from niveaux import *

ARGS = sys.argv[sys.argv.index("--") + 1:]; PROJET = ARGS[0]; CACHE = ARGS[1] if len(ARGS) > 1 else None; T0 = time.time()
msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend"))
SC = bpy.context.scene; SC.render.fps, SC.render.fps_base = 30, 1.0; SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH"}; ART = AR.liste(SC["portes"]); PPI_PEAU = SC["peau_ppi"]
TAILLE = dict(M=4096, N=4096, K=4096, I=2048, G=512); PPI = dict(M=32, N=29, K=45, I=14, G=145)

# ------------------------------------------------------------------ repartition des pieces par noeud
OUVERTURES = "CONDUIT_ECHAPPEMENT TURBINE_PUISSANCE TUYERE_ADMISSION EQUIPEMENTS_PRISE CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR".split()
NOEUDS = dict(
    MOTEUR_AVANT="NEZ_REDUCTEUR CARTER_REDUCTEUR BOULONS_BRIDE_A COUVERCLES_LATERAUX BRIDES_REDUCTEUR BRIDE_ARRIERE CAPTEURS_BETA REGULATEUR_HELICE CAPTEUR_COUPLE BALAIS_DEGIVRAGE DETECTEUR_LIMAILLE FERRURES_CONDUIT BRIDE_C".split(),
    MOTEUR_GENERATEUR="CARTER_GAZ INJECTEURS RAMPES_CARBURANT ALLUMEURS CLOISON_MOTEUR_1 CLOISON_MOTEUR_2 CLOISON_MOTEUR_3 ANNEAU_FIXATION VIS_ANNEAU".split(),
    MOTEUR_ARRIERE="CARTER_COMPRESSEUR PRISE_P3 VANNE_DECHARGE JOINT_ENTREE_AV JOINT_ENTREE_AR ENTREE_AIR RESERVOIR_HUILE VOYANT_HUILE PLATINES_DROITES GOULOTTE_HUILE BOITIER_ACCESSOIRES REGULATEUR_CARBURANT ECHANGEUR_HUILE POMPE_RECUPERATION RACCORDS_SUPERIEURS CALCULATEUR_EEC BOITIER_ALLUMAGE".split(),
    MOTEUR_FAISCEAUX="TUBES_HUILE TUBES_DROITE FAISCEAUX COLLIERS CONNECTEURS".split(),
    ENTOURAGE_STRUCTURE="BATI_MOTEUR SILENTBLOCS RUBANS_BATI PLENUM PLENUM_RACCORD CLOISON_PAREFEU POUTRE_CENTRALE FERRURES_VERTES CAISSON_ISOLE CAISSON_FERRURES".split(),
    ENTOURAGE_EQUIPEMENTS="TUBES_PRELEVEMENT COLLIERS_PRELEVEMENT VANNES_PRELEVEMENT ALTERNATEUR_SECOURS COMPRESSEUR_CLIM BRAS_TENDEUR DEMARREUR_GENERATEUR COURROIES BOITIERS_DIVERS VANNE_CLOISON RADIATEUR_HUILE CONDENSEUR_CLIM VERIN_SEPARATEUR".split(),
    ENTOURAGE_GAINES="GAINES_ANTIFEU GAINES_ANNELEES TRESSES COLLIERS_DURITES FAISCEAUX_CLOISON DEGIVRAGE_LEVRE".split(), TAMIS_ENTREE=["GRILLE_ENTREE"])
CAPOT = [n for n, o in SRC.items() if o["groupe"] == "CAPOT"]; AMORCE = [n for n in CAPOT if "VIROLE_AR" in n]; FIXE = [n for n in CAPOT if SRC[n]["os"] == "FIXE" and n not in AMORCE]
tous = sum(NOEUDS.values(), []) + OUVERTURES + CAPOT + ["ARBRE_HELICE", "BOUCHON_HUILE"]; assert sorted(tous) == sorted(SRC), (set(SRC) ^ set(tous))

# seuils : hauteur a l'ecran en % ; morceaux et aretes en pouces, d'apres la taille d'un pixel a ce seuil
NIV_M = dict(seuils=(70, 36, 13, 3.5, 0), petit=(0, .62, 1.6, 6.5), surface=(0, .5, 5, 45), arete=(0, .95, 1.9, 5.0), mini=(1, .13, .06, .03), ecart=(0, .14, .6))
NIV_P = dict(NIV_M, ecart=(0, .4, 1.3))                     # vu seulement par le puits de train et les ecopes
NIV_K = dict(seuils=(45, 18, 7, 2, 0), petit=(0, .55, 2.6), surface=(0, .1, 1), arete=(0, 1.0, 2.6), mini=(1, .22, .07), ecart=(0, .05))
# ecart : distance toleree, en pouces, entre la piece allegee et l'originale (0 ou absent : part de triangles tiree de la longueur d'arete)
LISSE = 75                                                  # degres : au loin, un tube a cinq ou six pans reste rond, une arete de boite reste vive
MAXI = 65000                                                # sommets exportes par maillage : au-dela de 65 535, l'exporteur passe aux indices sur 32 bits
SANS = {1: (), 2: ("CROCHET", "DRAINS", "VIS_", "JONC", "EQUIPEMENTS_PRISE", "FERRURES_CONDUIT"), 3: ("EQUIPEMENTS_PRISE", "FERRURES", "COLLIERS", "CONNECTEURS", "FAISCEAUX", "INJECTEURS", "RAMPES", "TRESSES", "RUBANS", "BOULONS", "VIS_")}


# ------------------------------------------------------------------ faces jamais visibles : ce que les pieces voisines cachent toujours
def ouverte(nom, k=1.0):
    """Matrice d'une piece mobile, portes ouvertes."""
    o = SRC[nom]; n = o.get("os"); M = Matrix()
    while n in ART:
        d = ART[n]; R = d["repos"]; M = R @ Matrix.Rotation(math.radians(d["angle"]) * k, 4, "Z") @ Matrix.Translation((0, 0, d.get("course", 0) * .0254 * k)) @ R.inverted() @ M; n = d["parent"]
    return M


def calcule_visibles():
    I = Matrix(); mot = [n for n in SRC if SRC[n]["groupe"] != "CAPOT"]; pl = [n for n in mot if n != "GRILLE_ENTREE"]
    v = visibles([(SRC[n], I) for n in pl], [(SRC[n], I) for n in pl], 48)                                  # moteur seul, sans capot : reste complet s'il est montre sans lui
    a = visibles([(SRC[n], ouverte(n)) for n in CAPOT], [(SRC[n], ouverte(n)) for n in pl + CAPOT], 40)       # capot : portes ouvertes, puis fermees avec le compartiment masque
    vu = OUVERTURES + ["ARBRE_HELICE"]; f = visibles([(SRC[n], I) for n in CAPOT + vu], [(SRC[n], I) for n in vu + CAPOT], 32); v.update({n: a[n] | f[n] for n in CAPOT}); v.update({n: v[n] | f[n] for n in vu}); pu = [n for n in pl if n not in OUVERTURES]; u = visibles([(SRC[n], I) for n in pu], [(SRC[n], I) for n in pl + CAPOT], 64); v.update({"puits:" + n: u[n] for n in pu}); v["GRILLE_ENTREE"] = np.ones(len(SRC["GRILLE_ENTREE"].data.polygons), bool); return v


sign = "v4_%d_%.4f" % (sum(len(o.data.polygons) for o in SRC.values()), sum(float(lis(o.data.vertices, "co", 3).astype(float).sum()) for o in SRC.values())); fc = os.path.join(CACHE, "visibles_moteur.npz") if CACHE else None; VIS = None
if fc and os.path.exists(fc):
    z = np.load(fc); VIS = {n: z[n] for n in z.files if n != "signature"} if str(z["signature"]) == sign else None
if VIS is None:
    VIS = calcule_visibles()
    if PART:
        np.savez_compressed(fc[:-4] + "_%d.npz" % PART[0], signature=sign, **VIS); print("PART", PART, flush=True); os._exit(0)
    if fc:
        np.savez_compressed(fc, signature=sign, **VIS)
for g in ("MOTEUR", "ENTOURAGE", "CAPOT"):
    q = [VIS[n] for n, o in SRC.items() if o["groupe"] == g]; print("faces cachees retirees, %-10s : %d sur %d" % (g, sum((~x).sum() for x in q), sum(len(x) for x in q)))
print("visibilite : %.0f s" % (time.time() - T0), flush=True)
MASQUE = {l: Masque([o for o in SRC.values() if o["atlas"] == l], TAILLE[l]) for l in "MNKI"}; print("masques d'ilots : %.0f s" % (time.time() - T0), flush=True)
PEAU = AT.Peau(PC); TMP = bpy.data.collections.new("TMP"); SC.collection.children.link(TMP)


def reprojette(me):
    """Peau simplifiee : UV et normales relues sur la surface de reference, la livree reste nette."""
    co = lis(me.vertices, "co", 3).astype(float)[:, [0, 2, 1]] * [1, 1, -1] / IN; U = uvs(me); norm = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", norm); norm = norm.reshape(-1, 3); n_ = 0
    for p in me.polygons:
        L = list(p.loop_indices)
        if U[L, 1].max() < .5:
            continue
        P = co[list(p.vertices)]; c = P.mean(0); n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); lu = [PEAU.lit(q, PEAU.vers(q, c)) for q in P]
        if max(x[3] for x in lu) > 3.3 or min(abs(float(n @ x[5])) for x in lu) < .6 or (min(x[1] for x in lu) > 12 and len({x[2] for x in lu}) > 1):
            continue
        n_ += 1
        for li, (s, l, sg, d, nl, nm) in zip(L, lu):
            U[li] = (.5 - sg * l * PPI_PEAU / 4096, 1 - (10 + s * PPI_PEAU) / 4096)
            if d < .10:
                norm[li] = (nl[0], -nl[2], nl[1])
    ecrit_uv(me, U); me.normals_split_custom_set(norm.tolist()); me.update(); return n_


def sorte(me):
    a = np.zeros(len(me.polygons), np.int32); me.attributes["sorte"].data.foreach_get("value", a); return a


def partie(nom, garde):
    """Copie d'une piece limitee aux faces choisies."""
    me = SRC[nom].data.copy(); n = bpy.data.objects.new("t_" + nom, me); TMP.objects.link(n); garde_faces(me, garde); return n


def ecarte(me, d, bord=False):
    """Deplace les sommets de d pouces suivant leur normale ; bord=True laisse le contour ouvert en place."""
    c, n = lis(me.vertices, "co", 3), lis(me.vertices, "normal", 3); f = np.ones(len(c), bool)
    if bord:
        e = np.sort(np.array([k for p in me.polygons for k in p.edge_keys]), axis=1); u, nb = np.unique(e, axis=0, return_counts=True); f[u[nb == 1].ravel()] = False
    c[f] += n[f] * d * IN; me.vertices.foreach_set("co", c.ravel()); me.update()


def arbre(me): return BVHTree.FromPolygons(lis(me.vertices, "co", 3).astype(float).tolist(), lis(me.loops, "vertex_index", 1, np.int32)[tris(me)].tolist())


def points(me, k):
    """k points tires au hasard sur la surface, et au plus autant de sommets."""
    h = np.random.default_rng(7); co = lis(me.vertices, "co", 3).astype(float); P = co[lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]]; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    return np.vstack([np.einsum("kb,kbd->kd", h.dirichlet((1, 1, 1), k), P[h.choice(len(a), k, p=a / a.sum())]), co[h.choice(len(co), min(len(co), k), replace=False)]])


def proche(P, t, tol):
    """Vrai si 99 points sur 100 sont a moins de tol pouces de l'arbre t, et aucun a plus de quatre fois tol."""
    d = np.array([t.find_nearest(Vector(p))[3] for p in P.tolist()]) / IN; return np.percentile(d, 99) <= tol and d.max() <= 4 * tol


def allege(x, tol):
    """Garde la plus petite part de triangles qui laisse la piece a moins de tol pouces de l'originale, dans les deux sens : une grande tole plane perd presque tout, une petite piece ronde presque rien."""
    me = x.data; n = len(tris(me))
    if n < 8:
        return
    A0, P0 = arbre(me), points(me, 900); a, b, bon = 0, int(math.log(n / 4) / math.log(1.25)) + 1, None
    while b - a > 1:                                         # parts essayees : .8, .64, .512...
        m = (a + b) // 2; y = bpy.data.objects.new("t_essai", me.copy()); TMP.objects.link(y); d = y.modifiers.new("d", "DECIMATE"); d.ratio = .8 ** m; d.use_collapse_triangulate = True; applique(y)
        if len(y.data.polygons) > 1 and proche(P0, arbre(y.data), tol) and proche(points(y.data, 450), A0, tol):
            a, bon, y = m, y, bon
        else:
            b = m
        if y:
            z = y.data; bpy.data.objects.remove(y); bpy.data.meshes.remove(z)
    if bon:
        x.data = bon.data; bpy.data.objects.remove(bon); adoucit(x.data, LISSE); w = x.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; applique(x)


def sans_nuls(me):
    """Retire les triangles de surface nulle ; une face a plusieurs cotes qui en contient un est d'abord recoupee."""
    T = tris(me); P = lis(me.vertices, "co", 3).astype(float)[lis(me.loops, "vertex_index", 1, np.int32)[T]]; nul = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) < 1e-12
    if nul.any():
        f = np.unique(lis(me.loop_triangles, "polygon_index", 1, np.int32)[nul]); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.triangulate(bm, faces=[bm.faces[i] for i in f], ngon_method="BEAUTY")
        bmesh.ops.delete(bm, geom=[x for x in bm.faces if x.calc_area() < 5e-13], context="FACES"); bm.to_mesh(me); bm.free(); me.update()


def morceau(nom, q, niv):
    """Une piece au niveau q : liste d'objets. Les decors gardent leurs faces ; les deux parois d'un tube se simplifient separement, sans melanger leurs couleurs."""
    vis = VIS[nom]; nom = nom.split(":")[-1]; o = SRC[nom]; l = o["atlas"]; n = partie(nom, vis); me = n.data
    if l in "GW":                                          # motif repete : UV centrees sur zero, le format 16 bits y est le plus precis
        U = uvs(me); ecrit_uv(me, U - (U.min(0) + U.max(0)) / 2)
    if not q:
        sans_nuls(me); return [n]
    sans_petits(me, niv["petit"][q] * (.6 if l == "I" else 1), niv["surface"][q]); so = sorte(me); out = []
    for k in np.unique(so):
        x = bpy.data.objects.new("t_" + nom, me.copy()); TMP.objects.link(x); garde_faces(x.data, so == k); out.append(x)
        if k == 1:
            if q > 1:
                ecarte(x.data, .12)                          # plaque decollee : la peau simplifiee ne la traverse pas
            continue
        if k == 2 and q > 1:
            ecarte(x.data, .45, True)                        # paroi interieure du tube, tenue a distance de la paroi polie
        tol = niv["ecart"][q] if q < len(niv["ecart"]) and l != "K" else 0                # la peau garde sa part de triangles : la livree y est relue sommet par sommet
        if tol:
            allege(x, tol)
        part = 1.0 if tol else min(1.0, max(niv["mini"][q], (arete_moyenne(x.data) / niv["arete"][q]) ** 2)); simplifie(x, (1.0 if "PORTE" in nom else .22) if nom.startswith("VIS_") and not tol else part)          # loquets gardes tels quels, vis allegees
        if l == "K" and not nom.startswith(("VIS_", "ECHAPP", "LEVRE", "COL_PRISE", "BRIDE", "JONC", "DRAINS", "OUIES_VENTRE", "GOULOTTE_VENTRE")):
            reprojette(x.data)
        if l not in "GW" and len(x.data.polygons):
            ABIMES[0] += MASQUE[l].repare(x.data, PPI[l])
        if q == 3 and o["groupe"] != "CAPOT" and nom not in OUVERTURES:                 # au loin, l'interieur se resserre un peu : rien ne perce la coque simplifiee
            c = lis(x.data.vertices, "co", 3); c[:, 0] *= .95; c[:, 2] = (c[:, 2] / IN + 3.0) * .95 * IN - 3.0 * IN; x.data.vertices.foreach_set("co", c.ravel()); x.data.update()
        sans_nuls(x.data)
    return out


def col_lointain(q):
    """Tole de col entre le cone et la levre, reduite a quelques triangles."""
    x = partie("COL_PRISE", VIS["COL_PRISE"] & (sorte(SRC["COL_PRISE"].data) == 4)); simplifie(x, (90 if q == 3 else 34) / max(1, len(tris(x.data)))); MASQUE["K"].repare(x.data, PPI["K"]); return x


def poids(me):
    """Sommets que l'exporteur ecrira : un par triplet different (sommet, normale du coin a quatre decimales, UV)."""
    T = tris(me).ravel(); n = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n); n = np.round(n.reshape(-1, 3), 4) + 0.0
    return len(np.unique(np.concatenate([lis(me.loops, "vertex_index", 1, np.int32)[T, None].view(np.uint32), np.ascontiguousarray(n[T]).view(np.uint32), np.ascontiguousarray(uvs(me)[T]).view(np.uint32)], 1), axis=0))


def maillages(L):
    """Range les morceaux entiers dans des maillages d'au plus MAXI sommets exportes, materiau par materiau, les plus gros d'abord."""
    L = [(x.data.materials[0].name if len(x.data.materials) else "", -poids(x.data), i, x) for i, x in enumerate(L) if len(x.data.polygons)]; out = []
    for _, p, _, x in sorted(L, key=lambda u: u[:3]) if -sum(u[1] for u in L) > MAXI else L:
        l = next((l for l in out if l[0] - p <= MAXI), None)
        if l is None:
            l = [0]; out.append(l)
        l[0] -= p; l.append(x)
    return [l[1:] for l in out]


def groupe(noms, nom, coll, parent, inverse, q, niv, vide_tmp=True, numero=False):
    """Un noeud, ou plusieurs s'il depasse MAXI sommets : nom, nom_2, nom_3... numero=True : nom_1, nom_2... quand nom est deja celui d'un noeud vide."""
    noms = [n for n in noms if not (q and type(n) is str and any(n.split(":")[-1].startswith(x) for x in SANS.get(min(q, 3), ())))]; o, T = None, 0
    for k, l in enumerate(maillages([x for n in noms for x in (morceau(n, q, niv) if type(n) is str else [n])]), 1):
        nk = nom + ("_%d" % k if numero or k > 1 else ""); o, t = assemble(l, nk + SUF, coll, parent, inverse); IDS[o.name] = nk; T += t
        if q == 0:
            print("   %-24s %6d triangles, %6d sommets" % (nk, t, poids(o.data)), flush=True)
    for x in list(TMP.objects) if vide_tmp else ():
        bpy.data.objects.remove(x)
    if o:
        bilan[-1][nom] = T
    return o


IDS = {}; bilan = []; ABIMES = [0]; ACT = {}


def vide(nom, coll, parent=None, repos=None, taille=.15):
    e = bpy.data.objects.new(nom + SUF, None); e.empty_display_size = taille; e.empty_display_type = "ARROWS"; coll.objects.link(e); IDS[e.name] = nom; e.rotation_mode = "QUATERNION"
    if parent:
        e.parent = parent; e.matrix_parent_inverse = Matrix()
    L = Matrix() if repos is None else (REPOS[parent.name].inverted() @ repos if parent and parent.name in REPOS else repos); e.location, e.rotation_quaternion = L.translation, L.to_quaternion(); REPOS[e.name] = Matrix() if repos is None else repos; return e


REPOS = {}


def anime(o, nom, f, pas=2):
    """Cles de l'objet dans l'animation nommee : f(image) rend la matrice locale."""
    a = ACT.get(nom) or bpy.data.actions.new(nom + "_X"); ACT[nom] = a; o.animation_data_create(); o.animation_data.action = a; der = None
    for i in sorted(set(list(range(0, AR.IMAGES + 1, pas)) + [AR.IMAGES])):
        M = f(i); o.location = M.translation; qn = M.to_quaternion()
        if der is not None and der.dot(qn) < 0:
            qn.negate()
        o.rotation_quaternion = qn; der = qn; o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_quaternion", frame=i)
    from squelette import courbes
    for c in courbes(a):
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"


MZ = Matrix.Rotation(math.pi / 2, 4, "X")                # noeud tournant : Z local vers le nez, comme l'helice
# ------------------------------------------------------------------ modele du moteur
MM = next(o.data.materials[0] for o in SRC.values() if o.data.materials and o.data.materials[0].name == "TBM960_MOTEUR")
for q in range(5):
    SUF = "" if q == 0 else "_L%d" % q; coll = bpy.data.collections.new("TBM960_MOTEUR_LOD%d" % q); SC.collection.children.link(coll); bilan.append(dict(modele="MOTEUR", niveau=q)); ABIMES[0] = 0
    R = vide("TBM960_MOTEUR", coll, taille=.3); C = vide("COMPARTIMENT_MOTEUR", coll, R); Pu = vide("MOTEUR_PUITS", coll, R)      # MOTEUR_PUITS : noeud vide a tous les niveaux, montre ou cache par VISIBILITE_PUITS
    if q == 4:                                               # tout dernier niveau : un seul maillage, un seul materiau, moins de cent triangles
        x = CL.silhouette([o for n, o in SRC.items() if o["groupe"] != "CAPOT" and n != "GRILLE_ENTREE"], os.path.join(PROJET, "texture"), MM, TMP); groupe([x], "MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NIV_M); vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05); print("MOTEUR LOD4 : %d triangles" % bilan[-1]["MOTEUR_ENSEMBLE"]); continue
    if q < 2:
        for n, l in NOEUDS.items():
            groupe(l, n, coll, C, Matrix(), q, NIV_M)
    else:
        groupe(sum((l for n, l in NOEUDS.items() if n != "TAMIS_ENTREE"), []), "MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NIV_M)
    groupe(OUVERTURES, "MOTEUR_OUVERTURES", coll, R, Matrix(), q, NIV_M)
    if q < 3:                                                # portes fermees, train sorti : seulement ce que l'ouverture du puits et les ecopes laissent voir du compartiment
        groupe([n for n in VIS if n.startswith("puits:") and VIS[n].any() and n[6:] not in ("ARBRE_HELICE", "BOUCHON_HUILE")], "MOTEUR_PUITS", coll, Pu, Matrix(), q, NIV_P, numero=True)
    A = vide("ARBRE_HELICE", coll, R, MZ); groupe(["ARBRE_HELICE"], "ARBRE_HELICE_MESH", coll, A, MZ.inverted(), q, NIV_M)
    if q < 3:
        Bm = AR.bouchon(); B = vide("BOUCHON_HUILE", coll, C, Bm, .05); groupe(["BOUCHON_HUILE"], "BOUCHON_HUILE_MESH", coll, B, Bm.inverted(), q, NIV_M)
        anime(B, "MOTEUR_BOUCHON_HUILE", AR.pose_bouchon)
        if q < 2:
            vide("ATTACH_POINT_Oil_Dipstick", coll, B, Bm, .04)
    else:
        vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05)          # noeud vide : la jauge attachee ne perd pas son repere au loin
    print("MOTEUR LOD%d : %d triangles, %d UV repares, %.0f s" % (q, sum(v for v in bilan[-1].values() if type(v) is int) - q, ABIMES[0], time.time() - T0), flush=True)

# ------------------------------------------------------------------ modele du capot
MK = SRC["CAPOT_AV_SUP"].data.materials[0]; P_ = ("LEVRE_POLIE", "ECHAPPEMENT_G", "ECHAPPEMENT_D"); POLI = CL.Teinte([SRC[n] for n in P_], [VIS[n] & (sorte(SRC[n].data) != 2) for n in P_])      # faces visibles, hors interieur des tubes
im = bpy.data.images.load(os.path.join(PROJET, "texture", "TBM960_CAPOT_ALBD.png")); px = np.zeros(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(im.size[1], im.size[0], 4)[..., :3].sum(2)
e = SRC["ECHAPPEMENT_G"].data; U_ = uvs(e); cand = [U_[list(p.loop_indices)].mean(0) for p, k in zip(e.polygons, sorte(e)) if k == 2]; noir = lambda u: float(px[int(u[1] * im.size[1]), int(u[0] * im.size[0])])
SOMBRE = min(cand, key=noir); print("point le plus sombre du tube d'echappement : %.2f" % (noir(SOMBRE) / 3)); bpy.data.images.remove(im); del px      # teinte des ouvertures dans les coques lointaines
for q in range(5):
    SUF = "" if q == 0 else "_L%d" % q; coll = bpy.data.collections.new("TBM960_CAPOT_LOD%d" % q); SC.collection.children.link(coll); bilan.append(dict(modele="CAPOT", niveau=q)); ABIMES[0] = 0; R = vide("TBM960_CAPOT", coll, taille=.3)
    if q < 3:
        lots = {"CAPOT_FIXE": FIXE, "AMORCE_FUSELAGE": AMORCE, **{"PORTE_" + c: [n for n in CAPOT if SRC[n]["os"] == "PORTE_" + c] for c in "GD"}}
    else:                                                    # derniers niveaux : coque reconstruite, UV exactes ; le tout dernier est sans animation
        lots = {n: [o] for n, o in CL.peau(q, PEAU, PPI_PEAU, TMP, SOMBRE).items()}; lots["CAPOT_FIXE"] += [CL.levre(q, POLI, SOMBRE, TMP)] + [CL.tube(q, c, POLI, SOMBRE, TMP) for c in (1, -1)] + [col_lointain(q)]
        for o in TMP.objects:
            if not len(o.data.materials):
                o.data.materials.append(MK)
    groupe(lots["CAPOT_FIXE"], "CAPOT_FIXE", coll, R, Matrix(), q, NIV_K, False); groupe(lots["AMORCE_FUSELAGE"], "AMORCE_FUSELAGE", coll, R, Matrix(), q, NIV_K, False)
    for c in "GD":
        d, t = ART["PORTE_" + c], ART["TIRANT_" + c]
        if q == 4:
            continue
        H = vide("PORTE_" + c, coll, R, d["repos"], .1); groupe(lots["PORTE_" + c], "PORTE_%s_MESH" % c, coll, H, d["repos"].inverted(), q, NIV_K, False)
        anime(H, "CAPOT_PORTE_" + c, lambda i, d=d: d["repos"] @ Matrix.Rotation(math.radians(d["angle"]) * AR.lisse(*d["plage"], i), 4, "Z"))
        if q < 3:
            L = d["repos"].inverted() @ t["repos"]; H2 = vide("TIRANT_" + c, coll, H, t["repos"], .1); groupe(["TIRANT_" + c], "TIRANT_%s_MESH" % c, coll, H2, t["repos"].inverted(), q, NIV_K)
            anime(H2, "CAPOT_PORTE_" + c, lambda i, L=L, t=t: L @ Matrix.Rotation(math.radians(t["angle"]) * AR.lisse(*t["plage"], i), 4, "Z"))
            g = ART["TIGE_" + c]; L3 = t["repos"].inverted() @ g["repos"]; H3 = vide("TIGE_" + c, coll, H2, g["repos"], .1); groupe(["TIGE_" + c], "TIGE_%s_MESH" % c, coll, H3, g["repos"].inverted(), q, NIV_K)
            anime(H3, "CAPOT_PORTE_" + c, lambda i, L=L3, g=g: L @ Matrix.Translation((0, 0, g["course"] * .0254 * AR.lisse(*g["plage"], i))))
    for x in list(TMP.objects):
        bpy.data.objects.remove(x)
    print("CAPOT LOD%d : %d triangles, %d UV repares, %.0f s" % (q, sum(v for v in bilan[-1].values() if type(v) is int) - q, ABIMES[0], time.time() - T0), flush=True)

# ------------------------------------------------------------------ fichier d'export propre
for o in list(bpy.data.objects):
    if o.name not in IDS:
        bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if not c.name.startswith(("TBM960_MOTEUR_LOD", "TBM960_CAPOT_LOD")):
        bpy.data.collections.remove(c)
for a in list(bpy.data.actions):
    if a not in ACT.values():
        bpy.data.actions.remove(a)
for n, a in ACT.items():
    a.name = n
for o in bpy.data.objects:
    o.msfs_override_unique_id = True; o.msfs_unique_id = IDS[o.name]
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
SC.frame_start, SC.frame_end = 0, AR.IMAGES; SC.frame_set(0); MODEL = os.path.join(PROJET, "model"); os.makedirs(MODEL, exist_ok=True)

from io_scene_gltf2_msfs_2024.io.exp import lod_groups as LG, export_settings as ES, pre_export, multi_export_mode
ES.init_setting_presets(SC); SC.msfs_export_mode = "COLLECTIONS"; LG.reload_lod_groups(SC)
for g in LG.get_scene_lod_groups(SC):
    niv = NIV_M if "MOTEUR" in g.name else NIV_K if "CAPOT" in g.name else None; g.enabled = niv is not None
    if niv:
        g.folder_path = MODEL; g.generate_xml = True
        for i, l in enumerate(g.lods):
            l.enabled = True; l.lod_value = niv["seuils"][i]
    print("groupe", g.name, bool(niv), [l.name for l in g.lods])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR_EXPORT.blend"), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
# l'exporteur du SDK simplifie les materiaux en memoire : le fichier est enregistre avant l'export, jamais apres
try:
    mode = next((m for m in multi_export_mode.ExportMode if "COLLECTION" in str(m).upper()), None); print("controle avant export :", pre_export.pre_export_check(mode, None))
except Exception as e:
    print("controle avant export impossible :", repr(e))
print("export", bpy.ops.msfs2024.multi_export_gltf(export_mode="COLLECTIONS", called_in_subprocess=True))
json.dump(bilan, open(os.path.join(MODEL, "bilan_triangles_moteur.json"), "w"), indent=1)

# memes noms de noeuds dans tous les niveaux de detail
for n in sorted(os.listdir(MODEL)):
    if n.endswith(".gltf") and n.startswith(("TBM960_MOTEUR", "TBM960_CAPOT")):
        p = os.path.join(MODEL, n); g = json.load(open(p, encoding="utf-8"))
        for k in g["nodes"]:
            k["name"] = k.get("extensions", {}).get("ASOBO_unique_id", {}).get("id", k.get("name"))
        json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko", [a["name"] for a in g.get("animations", [])])
import comportements; comportements.inscrit(MODEL, ("TBM960_MOTEUR", "TBM960_CAPOT"))
print("export termine en %.0f s" % (time.time() - T0))
