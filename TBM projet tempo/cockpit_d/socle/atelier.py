# -*- coding: utf-8 -*-
"""atelier.py : passage des pieces (geo.Piece) vers Blender, collections HAUT et BAS, biseaux, depliage, normales, rangement des textures, enregistrement.

Une piece se donne soit dans H, en pouces (M absent), soit dans son repere local en mm avec la matrice de pose M (repere.Plan.M).
HAUT : formes hautes, nommees <noeud bas>__<ce qu'on veut>. BAS : formes basses, nommees comme les noeuds du jeu.
Tant que la zone n'est pas finie, les faces portent des FINITIONS (matieres.F) ; finalise() les remplace par la matiere unique de la zone."""
import json, math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI)
if ICI not in sys.path: sys.path.insert(0, ICI)
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import geo, repere as R, memoire
from geo import Piece, somme, RAD
memoire.limite(5.0)                                       # filet : jamais un Blender de 16 Go

ZONES = dict(coque="CKP_COQUE", planche_centre="CKP_PLANCHE_A", planche_cotes="CKP_PLANCHE_B", console="CKP_CONSOLE", volants="CKP_VOLANTS", plafond="CKP_PLAFOND", sieges="CKP_SIEGES")
ECRANS = ("TBM960_ECRAN_G", "TBM960_ECRAN_C", "TBM960_ECRAN_D", "TBM960_ECRAN_TAC_G", "TBM960_ECRAN_TAC_D", "TBM960_ECRAN_SEC", "TBM960_ECRAN_HOR"); PLAQUE = "TBM960_IMMAT_POSTE"; ECRANS += (PLAQUE,); COMMUNES = ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE") + ECRANS; BUDGET = dict(coque=40000, planche_centre=45000, planche_cotes=45000, console=30000, volants=35000, plafond=40000, sieges=45000)


def dossier(zone, *sous):
    p = os.path.join(D, "zones", zone, *sous) if zone in ZONES else os.path.join(D, zone, *sous); os.makedirs(p, exist_ok=True); return p


def vide():
    """Fichier neuf : retire tout ce que contient le fichier ouvert (sans jamais relire les reglages de la personne)."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for b in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves):
        for x in list(b): b.remove(x)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)


def coll(nom):
    c = bpy.data.collections.get(nom)
    if c is None: c = bpy.data.collections.new(nom); bpy.context.scene.collection.children.link(c)
    return c


# ------------------------------------------------------------------ pieces -> objets
def maille(piece, nom, local, angle=35.0, recalcul=False):
    """Maille Blender en metres. local : piece en mm dans son repere ; sinon piece en pouces dans H."""
    q = piece.T(np.diag([.001, .001, .001, 1.0]) if local else R.B4); g = Piece(); g.v, g.f, g.uv, g.m = q.v, q.f, q.uv, q.m; g.sens = getattr(piece, "sens", False)
    return geo.en_maillage(g, nom, vers_blender=False, recalcul=recalcul, angle=angle, souder=2e-6)


def objet(piece, nom, M=None, ou="BAS", angle=None, recalcul=False, pivot=None):
    """Pose une piece. angle : arete vive au-dela de cet angle (defaut 35 en HAUT, 180 en BAS : tout lisse, les normales ponderees font le reste).
    pivot : (x, y, a) en pouces H, seulement quand M est absent : l'origine du noeud y est mise."""
    angle = angle if angle is not None else (35.0 if ou == "HAUT" else 180.0); me = maille(piece, nom, M is not None, angle, recalcul); o = bpy.data.objects.new(nom, me); coll(ou).objects.link(o)
    if M is not None: o.matrix_world = Matrix(R.matrice_blender(M).tolist())
    elif pivot is not None:
        p = Vector(R.h_vers_blender(pivot).tolist()); me.transform(Matrix.Translation(-p)); o.matrix_world = Matrix.Translation(p)
    return o


def ecran(nom, matiere, M, largeur, hauteur):
    """Surface d'affichage d'un ecran : un rectangle plat (mm), face vers +Z du repere M, coordonnees de texture 0 a 1 (haut a gauche = origine de la page). matiere : une des ECRANS, une par ecran."""
    if matiere not in ECRANS: raise SystemExit("ecran : matiere %s inconnue, choisir dans %s" % (matiere, ECRANS))
    a, b = largeur / 2000, hauteur / 2000; me = bpy.data.meshes.new(nom); me.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(bpy.data.materials.get(matiere) or bpy.data.materials.new(matiere)); o = bpy.data.objects.new(nom, me); coll("BAS").objects.link(o); o.matrix_world = Matrix(R.matrice_blender(M).tolist()); return o


def instance(o, nom, M, ou=None):
    """Meme maille, autre place : les pieces en serie partagent leurs pixels."""
    n = bpy.data.objects.new(nom, o.data); (coll(ou) if ou else o.users_collection[0]).objects.link(n); n.matrix_world = Matrix(R.matrice_blender(M).tolist())
    for k in o.keys():
        if not k.startswith("_"): n[k] = o[k]
    return n


def pivote(o, pivot, x=None, z=None):
    """Met l'origine de l'objet au point pivot (pouces H) et, si demande, ses axes X et Z suivant deux directions de H. La forme ne bouge pas."""
    W = np.eye(4); W[:3, 3] = R.h_vers_blender(pivot)
    if z is not None:
        z = R.dir_blender(np.asarray(z, float)); z = z / np.linalg.norm(z); x = R.dir_blender(np.asarray(x if x is not None else (1, 0, 0), float)); x = x - (x @ z) * z
        if np.linalg.norm(x) < 1e-6: x = np.cross((0, 1, 0), z)
        x = x / np.linalg.norm(x); W[:3, 0], W[:3, 1], W[:3, 2] = x, np.cross(z, x), z
    N = Matrix(W.tolist()); T = N.inverted() @ o.matrix_world
    if o.data.users > 1: o.data = o.data.copy()
    o.data.transform(T); o.matrix_world = N; return o


def applique(o):
    """Applique les modificateurs."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); v = o.data; n = v.name; o.data = me
    if v.users == 0: bpy.data.meshes.remove(v)
    me.name = n; return o


def biseaute(o, largeur, segments=1, angle=30.0, profil=.5):
    """Chanfreine (segments=1) ou arrondit toutes les aretes plus vives que angle. largeur en mm."""
    m = o.modifiers.new("b", "BEVEL"); m.width = largeur * .001; m.segments = segments; m.limit_method = "ANGLE"; m.angle_limit = angle * RAD; m.profile = profil; m.miter_outer = "MITER_ARC" if segments > 1 else "MITER_SHARP"; m.use_clamp_overlap = True; return applique(o)


def ponderees(o, garde_vives=True):
    """Normales ponderees par l'aire des faces : les plans restent plans, le chanfrein prend le degrade."""
    m = o.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = garde_vives; m.weight = 60; m.mode = "FACE_AREA_WITH_ANGLE"; applique(o); redresse(o); return o


def ecarts_normales(me):
    """Cosinus entre la normale de chaque coin et celle de sa face."""
    n = len(me.loops); c = np.zeros(n * 3, np.float32); me.corner_normals.foreach_get("vector", c); f = np.zeros(len(me.polygons) * 3, np.float32); me.polygon_normals.foreach_get("vector", f); t = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", t); f = np.repeat(f.reshape(-1, 3), t, 0); c = c.reshape(-1, 3); return (c * f).sum(1), c, f


def redresse(o, seuil=.2):
    """Tole mince lissee sur ses deux faces : un coin dont la normale s'ecarte de plus de 78 degres de sa face reprend celle de la face (sinon la face sort noire dans le jeu)."""
    me = o.data
    if not len(me.polygons): return 0
    d, c, f = ecarts_normales(me); k = d < seuil
    if k.any(): c[k] = f[k]; me.normals_split_custom_set(c.tolist()); me.update()
    return int(k.sum())


def soude(o, dist=.004):
    """Soude les sommets a moins de dist mm et retire les faces nulles."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist * .001); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def quadrangles(o, angle=1.0):
    """Regroupe les triangles coplanaires en quadrangles."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.join_triangles(bm, faces=[f for f in bm.faces if len(f.verts) == 3], cmp_seam=False, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=True, angle_face_threshold=angle * RAD, angle_shape_threshold=40 * RAD); bm.to_mesh(o.data); bm.free(); o.data.update(); return o


def decoupe(base, outils, op="DIFFERENCE"):
    """Booleen (solides fermes). outils : objets, supprimes ensuite."""
    geo.booleen(base, outils, op); geo.jette(*outils); return base


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ------------------------------------------------------------------ toles percees : quadrangles et triangles reguliers, bords chanfreines
def tole(contour, trous=(), e=1.6, ch=.4, pas=22.0, fin="planche", fin_cote=None, z=0.0, dos=False, haut=False):
    """Tole plane en mm, face avant en z, epaisseur e vers -z. contour et trous : listes de points (x, y) en mm. Bords chanfreines de ch.
    pas : maille interieure (evite les faces longues et fines). haut=True : bord arrondi pour la forme haute. Rend une geo.Piece."""
    from mathutils.geometry import delaunay_2d_cdt
    from formes import rentre
    C = [np.array(contour if geo.aire(contour) > 0 else contour[::-1], float)] + [np.array(t if geo.aire(t) < 0 else t[::-1], float) for t in trous]; fc = fin_cote or fin; p = Piece()

    def decale(c, d):                                    # vers l'interieur de la matiere
        q = c if geo.aire(c) > 0 else c[::-1]; r = np.array(rentre(q, d if geo.aire(c) > 0 else -d)); return r if geo.aire(c) > 0 else r[::-1]
    prof = [(0, -e), (0, -ch), (ch, 0)] if not haut else [(0, -e)] + [(ch * (1 - math.cos(t)), -ch * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, 6)]; bords = []; du = 0.0
    for c in C:
        n = len(c); A = [np.c_[decale(c, d) if d else c, np.full(n, z + h)] for d, h in prof]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]; H = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])]; F, U = [], []; lot, deb = 0, 0.0
        for i in range(n):
            j = (i + 1) % n
            if L[i + 1] - deb > 160 and i: lot += 1; deb = L[i]      # rubans de 160 mm au plus
            for k in range(len(prof) - 1): F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); x0, x1 = 5000 + du + L[i] - deb, 5000 + du + L[i + 1] - deb; y = 40 * lot; U.append([(x0, y + H[k]), (x1, y + H[k]), (x1, y + H[k + 1]), (x0, y + H[k + 1])])
        p.ajoute(np.vstack(A), F, U, fc); bords.append(A[-1][:, :2]); du += 400.0
    P = [tuple(q) for b in bords for q in b]; E, o = [], 0
    for b in bords: E += [(o + i, o + (i + 1) % len(b)) for i in range(len(b))]; o += len(b)
    lo, hi = bords[0].min(0), bords[0].max(0)
    if pas:                                              # points interieurs, a l'ecart des bords
        S0 = np.vstack([b for b in bords]); S1 = np.vstack([np.roll(b, -1, 0) for b in bords]); nx, ny = max(1, round((hi[0] - lo[0]) / pas)), max(1, round((hi[1] - lo[1]) / pas)); G = np.stack(np.meshgrid(np.linspace(lo[0], hi[0], nx + 1)[1:-1], np.linspace(lo[1], hi[1], ny + 1)[1:-1]), -1).reshape(-1, 2)
        if len(G):
            d = S1 - S0; t = np.clip(((G[:, None] - S0[None]) * d[None]).sum(2) / np.maximum((d ** 2).sum(1), 1e-9)[None], 0, 1); q = np.linalg.norm(G[:, None] - (S0[None] + t[..., None] * d[None]), axis=2).min(1); G = G[q > .42 * pas]
            x, y = G[:, 0:1], G[:, 1:2]; dd = ((S0[None, :, 1] > y) != (S1[None, :, 1] > y)) & (x < (S1 - S0)[None, :, 0] * (y - S0[None, :, 1]) / np.where(np.abs((S1 - S0)[None, :, 1]) < 1e-12, 1e-12, (S1 - S0)[None, :, 1]) + S0[None, :, 0]); P += [tuple(g) for g in G[dd.sum(1) % 2 == 1]]
    V, _, T, *_ = delaunay_2d_cdt([Vector(q) for q in P], E, [], 0, 1e-6); V = np.array([v[:] for v in V]); T = [t for t in T]; S0 = np.vstack([b for b in bords]); S1 = np.vstack([np.roll(b, -1, 0) for b in bords]); K = []
    c = np.array([V[list(t)].mean(0) for t in T]); x, y = c[:, 0:1], c[:, 1:2]; g = ((S0[None, :, 1] > y) != (S1[None, :, 1] > y)) & (x < (S1 - S0)[None, :, 0] * (y - S0[None, :, 1]) / np.where(np.abs((S1 - S0)[None, :, 1]) < 1e-12, 1e-12, (S1 - S0)[None, :, 1]) + S0[None, :, 0]); K = [t if geo.aire(V[list(t)]) > 0 else tuple(reversed(t)) for t, k in zip(T, g.sum(1) % 2 == 1) if k]
    f = Piece(); f.ajoute(np.c_[V, np.full(len(V), z)], K, [[tuple(V[i]) for i in t] for t in K], fin); p = p + f
    if dos: h = Piece(); h.ajoute(np.c_[V, np.full(len(V), z - e)], [tuple(reversed(t)) for t in K], [[(-V[i][0] - 3000, V[i][1]) for i in reversed(t)] for t in K], fc); p = p + h
    return p


# ------------------------------------------------------------------ depliage automatique des formes libres
def deplie(o, angle=50.0):
    """Coutures aux aretes plus vives que angle (tubes fendus), puis depliage. Pour les formes qui n'ont pas de coordonnees de texture."""
    if o.data.users > 1: o.data = o.data.copy()
    act = bpy.context.view_layer.objects.active; r = geo.deplie(o, angle); echelle_vraie(o); return r


def _coins(me):
    nl, nf = len(me.loops), len(me.polygons); vi = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", vi); uv = np.zeros(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(float); st, tt = np.zeros(nf, np.int32), np.zeros(nf, np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); a3 = np.zeros(nf); me.polygons.foreach_get("area", a3)
    fl = np.repeat(np.arange(nf), tt); suiv = np.arange(nl) + 1; suiv[st + tt - 1] = st; u = uv - uv[st][fl]; au = np.bincount(fl, u[:, 0] * u[suiv, 1] - u[suiv, 0] * u[:, 1], nf) / 2; return dict(vi=vi, uv=uv, st=st, tt=tt, a3=a3 * 1e6, au=au, fl=fl, nl=nl, nf=nf)      # aires en mm2


def ilots(C, grain=None):
    """Numero d'ilot de texture de chaque face."""
    g = grain or 4000 / max(1e-6, float(np.ptp(C["uv"], axis=0).max()) if C["nl"] else 1); g = max(g, 50); q = np.round((C["uv"] - C["uv"].min(0)) * g).astype(np.int64); K = np.c_[C["vi"], q]; _, node = np.unique(K, axis=0, return_inverse=True); node = node.ravel(); lab = np.arange(node.max() + 1)
    while True:
        m = np.minimum.reduceat(lab[node], C["st"]); n = lab.copy(); np.minimum.at(n, node, m[C["fl"]]); n = n[n]
        if (n == lab).all(): break
        lab = n
    return np.unique(lab[node[C["st"]]], return_inverse=True)[1].ravel()


def _ecrit(me, uv):
    me.uv_layers[0].data.foreach_set("uv", np.asarray(uv, np.float32).ravel()); me.update()


def echelle_vraie(o):
    """Met chaque ilot a l'echelle : 1 unite de texture = 1 mm de surface."""
    C = _coins(o.data); I = ilots(C); n = I.max() + 1; A, U = np.bincount(I, C["a3"], n), np.bincount(I, np.abs(C["au"]), n); s = np.sqrt(np.maximum(A, 1e-9) / np.maximum(U, 1e-12)); _ecrit(o.data, C["uv"] * s[I][C["fl"]][:, None]); return o


def range_textures(objs=None, marge=8, taille=4096, plafond=None, bavard=True, forme="CONCAVE"):
    """Range les ilots de toutes les formes basses de la zone dans le carre 0..1. Une maille partagee n'est rangee qu'une fois.
    Poids par objet : o["densite"] (1 par defaut, .5 = moitie moins de pixels par mm). Les faces CKP_GRAVURES, CKP_VOYANTS et CKP_VERRE gardent leurs coordonnees. Rend la densite obtenue (px/mm) ; elle est aussi ecrite dans chaque objet (o["px_mm"])."""
    objs = objs or [o for o in coll("BAS").objects if o.type == "MESH"]; vus = {}; larg = 40; k = 0; CELL = 2000.0
    for o in objs: vus.setdefault(o.data.name, o)
    L = list(vus.values()); garde = {}
    for o in L:
        me = o.data
        if not me.uv_layers: raise SystemExit("pas de coordonnees de texture : " + o.name)
        mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); com = np.array([bool(m) and m.name in COMMUNES for m in me.materials] or [False]); g = ~com[np.minimum(mi, len(com) - 1)]; garde[o.name] = g
        if not g.any(): continue
        C = _coins(me); I = ilots(C); n = I.max() + 1; lc = I[C["fl"]]; A, U = np.bincount(I, C["a3"], n), np.bincount(I, np.abs(C["au"]), n); mn, mx = np.full((n, 2), 1e18), np.full((n, 2), -1e18); uv = C["uv"]
        for i in (0, 1): np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
        s = np.sqrt(np.maximum(A, 1e-9) / np.maximum(U, 1e-12)); s = np.where((s > .9) & (s < 1.1), 1.0, s); d = float(o.get("densite", 1.0)); e = (mx - mn) * s[:, None] * d; ok = np.bincount(I, g, n) > 0
        if e[ok].max() > CELL * .98: raise SystemExit("ilot de %.0f mm dans %s : a couper" % (e[ok].max() / d, o.name))
        num = np.cumsum(ok) - 1 + k; k += int(ok.sum()); q = (uv - mn[lc]) * s[lc][:, None] * d / CELL + np.stack([num[lc] % larg, num[lc] // larg], 1); lg = g[C["fl"]]; uv = uv.copy(); uv[lg] = q[lg]; _ecrit(me, uv)
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects: o.hide_set(False) if o.name in bpy.context.view_layer.objects else None
    for o in L:
        o.select_set(True); o.data.polygons.foreach_set("select", garde[o.name]); o.data.update()
    bpy.context.view_layer.objects.active = L[0]; ts = bpy.context.scene.tool_settings; ts.use_uv_select_sync = True; ts.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=marge / 2 / taille, shape_method=forme, rotate_method="CARDINAL"); bpy.ops.object.mode_set(mode="OBJECT"); dens = []
    for o in L:
        g = garde[o.name]; C = _coins(o.data); f = g & (C["a3"] > 1e-4)
        if f.any(): x = math.sqrt(np.abs(C["au"][f]).sum() / C["a3"][f].sum()) * taille; o.data["px_mm"] = x; dens.append((x, C["a3"][f].sum()))
    dens = np.array(dens); m = float(np.sqrt((dens[:, 0] ** 2 * dens[:, 1]).sum() / dens[:, 1].sum()))
    if bavard: print("textures rangees : %d mailles, %d ilots, densite moyenne %.2f px/mm (de %.2f a %.2f), surface %.0f cm2, remplissage %.0f %%" % (len(dens), k, m, dens[:, 0].min(), dens[:, 0].max(), dens[:, 1].sum() / 100, 100 * (dens[:, 0] ** 2 * dens[:, 1]).sum() / taille ** 2), flush=True)
    return m


# ------------------------------------------------------------------ fin de zone
def finalise(zone, objs=None):
    """Remplace les finitions des formes basses par la matiere unique de la zone (les matieres communes restent)."""
    nom = ZONES[zone]; m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom); vu = set()
    for o in objs or [o for o in coll("BAS").objects if o.type == "MESH"]:
        me = o.data
        if me.name in vu: continue
        vu.add(me.name); vieux = [x.name if x else "" for x in me.materials]; neuf = [nom] + [c for c in COMMUNES if c in vieux]; t = np.array([neuf.index(v) if v in COMMUNES else 0 for v in vieux] or [0]); mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); brut = mi.copy(); mi = t[np.minimum(mi, len(t) - 1)]; ut = sorted(set(mi.tolist())); me.materials.clear()
        if any(v and not v.startswith(("CKP_", "TBM960_")) for v in vieux):                                    # les finitions restent notees dans la maille : l'assemblage s'en sert tant que les cartes 4K manquent
            import matieres as MA
            q = np.zeros(len(me.polygons), np.int32); me["finitions"] = json.dumps([[v, MA.F.get(v)] for v in vieux]); me.attributes.remove(me.attributes["fin"]) if "fin" in me.attributes else None; q[:] = np.minimum(brut, len(vieux) - 1); me.attributes.new("fin", "INT", "FACE").data.foreach_set("value", q)
        for i in ut: me.materials.append(m if i == 0 else bpy.data.materials.get(neuf[i]) or bpy.data.materials.new(neuf[i]))
        me.polygons.foreach_set("material_index", np.array([ut.index(i) for i in mi.tolist()], np.int32)); me.update()
    return m


def sauve(chemin, compresse=True):
    """Enregistre le fichier .blend d'un coup (jamais a moitie ecrit)."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True); t = chemin + ".neuf"; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=t, compress=compresse, copy=True); os.replace(t, chemin); print("enregistre", chemin, os.path.getsize(chemin) // 1024, "Ko", flush=True)


def ecrit_json(chemin, x):
    os.makedirs(os.path.dirname(chemin), exist_ok=True); t = chemin + ".neuf"; open(t, "w", encoding="utf-8", newline="\n").write(json.dumps(x, ensure_ascii=False, indent=1)); os.replace(t, chemin)
