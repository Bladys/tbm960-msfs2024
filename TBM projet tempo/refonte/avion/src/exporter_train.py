# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du train avant pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter_train.py -- <dossier du projet> [dossier de cache]

Modele TBM960_TRAIN, meme origine que l'helice. Animations : TRAIN_AVANT (sortie puis compression), TRAIN_AVANT_DIRECTION (un tour), TRAIN_AVANT_ROUE (un tour).
VENTRE_ARRIERE_MESH, le morceau de ventre qui porte l'arriere du puits, est un noeud a part : il n'est exporte que si le projet n'a pas de fuselage.
PHARE_TRAIN_LUMIERE : vide place devant le phare, axe Z du noeud (glTF) dans le sens du faisceau ; la lumiere du simulateur s'y accroche.

Niveaux de detail (constat 23 du cahier des trains : a 13 m le jeu montrait un pneu troue, un ecrou en etoile, un bras et un compas brises). Chaque piece est allegee autant que possible tant que
son ecart avec la piece entiere, mesure dans les deux sens, reste sous ECART[niveau] ; ses normales sont celles de la piece entiere, prises au point le plus proche, donc la meme lumiere et le meme
relief a tous les niveaux. Un morceau ne disparait que si le morceau ENTIER (attribut "taille", ecrit par construire_train.py avant le retrait des faces cachees) est plus petit que PETIT[niveau].
Seuils : 60 % de la hauteur d'ecran (4,5 m) pour le niveau 0, 15,5 % (17 m) pour le niveau 1, puis 8, 2,5 et 0."""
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
ECART = (0, .066, .16, .45, 1.6)                              # pouces : 1,6, 4, 11 et 40 mm, un demi-pixel a la distance ou chaque niveau apparait
PETIT = (0, .30, .75, 2.4, 7.0)                               # pouces : 8, 19, 61 et 178 mm
PLI = (0, 48, 52, 58, 65)                                     # degres : au-dela, deux faces voisines gardent chacune leur normale


def pyr(me):
    """Sommets (pouces), triangles, normales des coins des triangles d'un maillage."""
    co = lis(me.vertices, "co", 3).astype(float) / IN; t = tris(me); vi = lis(me.loops, "vertex_index", 1, np.int32); return co, vi[t], t


def arbre(co, F): return BVHTree.FromPolygons(co.tolist(), F.tolist())


def soude_coins(o, angle=1.5):
    """Prepare un maillage pour l'exporteur, qui compte un point par (sommet, normale au dix millieme, place sur l'image) different. Blender range les normales sur 16 bits, dans un repere propre a chaque eventail de faces :
    deux coins de meme normale en sortent differents au dix millieme et le point est double une fois sur deux. Ici les sommets confondus n'en font plus qu'un, les normales a moins de angle degres deviennent exactement egales
    (moyenne ponderee par l'aire) et sont gardees en vecteurs libres, sans codage. Ni la forme ni la lumiere ne changent."""
    me = o.data; co = lis(me.vertices, "co", 3); _, pre, w = np.unique(np.round(co / 2e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True); w = w.ravel(); vi = w[lis(me.loops, "vertex_index", 1, np.int32)]; lt = lis(me.polygons, "loop_total", 1, np.int32); st = lis(me.polygons, "loop_start", 1, np.int32)
    N = lis(me.corner_normals, "vector", 3).astype(float); uv = np.round(lis(me.uv_layers["UVMap"].data, "uv", 2).astype(float) * 32768) / 32768; aire = np.repeat(lis(me.polygons, "area", 1), lt).astype(float) + 1e-14; mi = lis(me.polygons, "material_index", 1, np.int32)
    M = N.copy(); actif = np.ones(len(vi), bool); z = math.cos(math.radians(angle)); nv = len(pre)
    while actif.any():
        i = np.nonzero(actif)[0]; i = i[np.lexsort((-aire[i], vi[i]))]; p = np.r_[True, vi[i][1:] != vi[i][:-1]]; rep = np.zeros(nv, int); rep[vi[i][p]] = i[p]; k = i[(N[i] * N[rep[vi[i]]]).sum(1) >= z]; R = np.stack([np.bincount(vi[k], N[k, a] * aire[k], nv) for a in range(3)], 1); M[k] = R[vi[k]]; actif[k] = False
    M /= np.maximum(np.linalg.norm(M, axis=1), 1e-12)[:, None]; F, L = [], []
    for s, n in zip(st.tolist(), lt.tolist()):
        f = vi[s:s + n].tolist()
        if len(set(f)) == n: F.append(f); L.append(np.arange(s, s + n))
    garde = np.array([len(set(vi[s:s + n].tolist())) == n for s, n in zip(st.tolist(), lt.tolist())]); L = np.concatenate(L); n = bpy.data.meshes.new(me.name + "_n"); n.from_pydata(co[pre].tolist(), [], F); n.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[L].astype(np.float32).ravel())
    for m in me.materials: n.materials.append(m)
    n.polygons.foreach_set("material_index", mi[garde]); n.polygons.foreach_set("use_smooth", [True] * len(F)); n.update(); assert len(n.loops) == len(L), "coins perdus"; V = M[L].astype(np.float32); libre = True
    try:
        n.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", V.ravel()); n.update(); libre = np.abs(lis(n.corner_normals, "vector", 3) - V).max() < 2e-5
    except Exception as e: print("   normales libres impossibles :", e); libre = False
    if not libre:
        if "custom_normal" in n.attributes: n.attributes.remove(n.attributes["custom_normal"])
        n.normals_split_custom_set(V.tolist()); n.update()
    msfs.couleur_blanche(n); nom = me.name; o.data = n; bpy.data.meshes.remove(me); n.name = nom; return libre


class Niveaux(Export):
    """Export dont les niveaux 1 a 4 sont allegees piece par piece, a ecart controle."""
    LIBRES = [0, 0]; BILAN = {q: {} for q in range(1, 5)}

    def groupe(self, noms, nom, coll, parent, q, niv, prets=()):
        o = super().groupe(noms, nom, coll, parent, q, niv, prets)
        if o and nom != "ROUE_COLLISION": self.LIBRES[not soude_coins(o)] += 1
        return o

    TOL = {}                                                 # debut du nom d'une piece -> facteur de son ecart

    def allege(self, o, tol):
        """Le maillage le plus leger de la piece qui reste a moins de tol pouces de l'original, dans les deux sens (0,3 % de points toleres jusqu'a deux fois tol)."""
        me = o.data; co, F, _ = pyr(me); n0 = len(F)
        if n0 < 13: return
        A = arbre(co, F); u = np.unique(F); alea = np.random.default_rng(7); pts = co[u if len(u) < 5000 else alea.choice(u, 5000, replace=False)]; dg = bpy.context.evaluated_depsgraph_get(); m = o.modifiers.new("d", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.use_collapse_triangulate = True; lo, hi = max(4.0 / n0, .004), 1.0; bon = None

        def loin(t, P, d):
            q = [i for i, p in enumerate(P) if t.find_nearest(p, d)[0] is None]; return len(q) > .003 * len(P) or any(t.find_nearest(P[i], 2 * d)[0] is None for i in q)
        pts = [Vector(p) for p in pts]
        for _ in range(8):
            r = math.sqrt(lo * hi); m.ratio = r; dg.update(); e = o.evaluated_get(dg); x = e.to_mesh(preserve_all_data_layers=True, depsgraph=dg); c, f, _t = pyr(x); e.to_mesh_clear(); ok = len(f) > 0
            if ok:
                g = np.linalg.norm(np.cross(c[f[:, 1]] - c[f[:, 0]], c[f[:, 2]] - c[f[:, 0]]), axis=1) > 1e-7; f = f[g]; ok = len(f) > 0 and not loin(arbre(c, f), pts, tol)
                if ok: a = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); a = np.unique(a, axis=0); q = np.concatenate([c[f].mean(1), c[a].mean(1)]); q = q if len(q) < 6000 else q[alea.choice(len(q), 6000, replace=False)]; ok = not loin(A, [Vector(p) for p in q], tol)
            if ok: bon = r; hi = r
            else: lo = r
            if hi / lo < 1.06: break
        if bon is None: o.modifiers.remove(m); return
        m.ratio = bon; applique(o)

    def normales(self, me, s, angle):
        """Normales de l'original s au plus pres de chaque coin ; a un sommet, les coins qui se suivent a moins de angle degres partagent la leur."""
        co, F, _ = pyr(s); A = arbre(co, F); S = np.empty(len(s.loops) * 3, np.float32); s.corner_normals.foreach_get("vector", S); S = S.reshape(-1, 3)[tris(s)]; c, f, t = pyr(me); nl = len(me.loops); N = np.zeros((nl, 3)); P = c[f]; G = P.mean(1); w = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(w, axis=1); w /= np.maximum(l, 1e-12)[:, None]
        for i in range(len(f)):
            for k in range(3):
                n = w[i]; h = A.find_nearest(Vector(P[i, k] + .15 * (G[i] - P[i, k]) + n * .004))
                if h[0] is not None and h[1].dot(Vector(n)) > .35:
                    a, b, d = co[F[h[2]]]; u, v, z = b - a, d - a, np.array(h[0]) - a; d00, d01, d11, d20, d21 = u @ u, u @ v, v @ v, z @ u, z @ v; j = max(d00 * d11 - d01 * d01, 1e-18); y, x = (d11 * d20 - d01 * d21) / j, (d00 * d21 - d01 * d20) / j; q = S[h[2]][0] * (1 - y - x) + S[h[2]][1] * y + S[h[2]][2] * x; q = q / max(np.linalg.norm(q), 1e-9); n = q if q @ n > .3 else n
                N[t[i, k]] = n
        vi = lis(me.loops, "vertex_index", 1, np.int32); nb = np.bincount(vi); o = np.argsort(vi, kind="stable"); d = np.cumsum(np.r_[0, nb])[:-1]; k = nb[vi[o]]; i = np.repeat(np.arange(nl), k); j = np.repeat(d[vi[o]], k) + np.arange(len(i)) - np.repeat(np.cumsum(np.r_[0, k])[:-1], k); i, j = o[i], o[j]; aire = np.zeros(nl); aire[t.ravel()] = np.repeat(np.sqrt(l), 3); M = N.copy(); z = math.cos(math.radians(angle))
        for _ in range(3): g = (M[i] * M[j]).sum(1) > z; R = np.stack([np.bincount(i[g], M[j[g], a] * aire[j[g]], nl) for a in range(3)], 1) + 1e-9 * M; M = R / np.maximum(np.linalg.norm(R, axis=1), 1e-12)[:, None]
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(np.round(M, 3).tolist()); me.update()

    def morceau(self, nom, q, niv):
        """Une piece au niveau q. Les plaques gardent leurs faces, un peu decollees au loin."""
        o = self.SRC[nom]; n = self.partie(nom, self.VIS[nom]); me = n.data; dernier = int(o.get("niv", 0))
        if not q: return [n]
        if dernier and q >= dernier and dernier < 5: return []
        if dernier < 5 and "taille" in me.attributes:
            a = np.zeros(len(me.polygons), np.float32); me.attributes["taille"].data.foreach_get("value", a); garde_faces(me, a >= PETIT[q])
        elif dernier < 5: sans_petits(me, PETIT[q])
        so = self.sorte(me); out = []
        for k in np.unique(so):
            x = bpy.data.objects.new("t_" + nom, me.copy()); self.TMP.objects.link(x); garde_faces(x.data, so == k); out.append(x)
            if k == 1:
                if q > 1: c, nn = lis(x.data.vertices, "co", 3), lis(x.data.vertices, "normal", 3); c += nn * .10 * IN; x.data.vertices.foreach_set("co", c.ravel()); x.data.update()
                continue
            s = x.data.copy(); self.allege(x, ECART[q] * next((v for p, v in self.TOL.items() if nom.startswith(p)), 1.0)); l = self.SRC[nom]["atlas"]
            if len(x.data.polygons) < len(s.polygons):
                if l in self.MASQUE: self.abimes += self.MASQUE[l].repare(x.data, self.PPI[l])
                self.normales(x.data, s, PLI[q])
            bpy.data.meshes.remove(s)
        self.BILAN[q][nom] = sum(len(tris(x.data)) for x in out); return out


E = Niveaux(PROJET, "TBM960_TRAIN.blend", dict(T=4096, S=4096, R=4096), CACHE, sans={2: ("ETIQUETTE",), 3: ("PHARE_FIL", "BAS_TRESSE")}); E.SC.frame_set(410)
for o in E.SRC.values():                                     # les pieces redeviennent libres, dans l'etat de repos
    o.parent = None; o.matrix_basis = Matrix()
for o in [x for x in bpy.data.objects if x.name.startswith("AXE_")]:
    bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
G = {g: [n for n, o in E.SRC.items() if o["os"] == g] for g in K.GROUPES}
# une face n'est retiree que si les pieces de son propre groupe, qui la suivent partout, la cachent toujours ; la jambe garde aussi ce que cache la partie tournante
if E.SC.get("cachees"): E.VIS = {n: np.ones(len(o.data.polygons), bool) for n, o in E.SRC.items()}; print("faces cachees deja retirees par construire_train.py")
else: E.visibilite([([(n, None) for n in L if not E.SRC[n]["atlas"] in "VL"], [(n, None) for n in L if E.SRC[n]["atlas"] != "V"]) for L in G.values() if L], 48)
NIV = dict(seuils=(60, 15.5, 8, 2.5, 0)); Niveaux.TOL = {"PHARE_OPTIQUES": .40, "ROUE_": .75, "PUITS_": 1.8, "VERIN_FLEXIBLES": 1.6, "TRAPPE_POUTRE": 1.6}      # le fond du puits ne se voit pas a moins de deux fois la distance de la jambe ; facettes du phare ; une jante a pans se voyait au troisieme niveau
FUSION = {3: {"COMPAS_HAUT": "JAMBE", "COMPAS_BAS": "JAMBE", "AMORT_CORPS": None, "AMORT_TIGE": None, "LEVIER_GALET_G": None, "LEVIER_GALET_D": None, "BIELLE_LIAISON": None, "BIELLE_DIRECTION": None, "LEVIER_RELAIS": None, "BIELLE_RESSORT": None, "ARBRE_PORTES": None, "BIELLE_PORTE_G": None, "BIELLE_PORTE_D": None},
          2: {"AMORT_CORPS": None, "AMORT_TIGE": None, "LEVIER_RELAIS": None, "BIELLE_RESSORT": None, "BIELLE_DIRECTION": None}}
FUSION[4] = dict(FUSION[3], VERIN_CORPS=None, VERIN_TIGE=None)
if os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend")): G["FIXE"] = [n for n in G["FIXE"] if n not in MV.REMPLACEES]      # avion complet : la peau du fuselage, son panneau de filtre et ses vis prennent la place
VENTRE = [n for n in G["FIXE"] if n.startswith("VENTRE_ARRIERE")]; PUITS = [n for n in G["FIXE"] if E.SRC[n]["atlas"] == "S" and n not in VENTRE]; DIVERS = [n for n in G["FIXE"] if n not in PUITS and n not in VENTRE]


def comp_roue(moitie):
    """La roue floue s'ecrit dans la couleur et la COMP a la meme taille ; la COMP est rendue a la moitie ensuite. Relancer l'export ne change rien de plus."""
    t = lambda s: os.path.join(PROJET, "texture", "TBM960_ROUE_%s.png" % s)
    if not os.path.exists(t("COMP")): return
    a, b = (bpy.data.images.load(t(s), check_existing=False) for s in ("ALBD", "COMP")); b.colorspace_settings.name = "Non-Color"; n, m = a.size[0], b.size[0]; v = n // 2 if moitie else n; bpy.data.images.remove(a)
    if m != v:
        p = np.zeros(m * m * b.channels, np.float32); b.pixels.foreach_get(p); p = p.reshape(m, m, -1); p = p.reshape(v, m // v, v, m // v, -1).mean((1, 3)) if m > v else p.repeat(v // m, 0).repeat(v // m, 1)
        b.scale(v, v); b.pixels.foreach_set(p.astype(np.float32).ravel()); b.filepath_raw = t("COMP"); b.file_format = "PNG"; b.save(); print("COMP de la roue : %d -> %d" % (m, v))
    bpy.data.images.remove(b)


if G["ROUE"]: comp_roue(False)
MR = next((o.data.materials[0] for o in E.SRC.values() if o["atlas"] == "R"), None); FLOU = roue_floue([E.SRC[n] for n in G["ROUE"]], (A_ @ np.r_[K.t(*K.AXE), 1])[:3], os.path.join(PROJET, "texture"), segments=28, coll=E.TMP, mat=MR) if G["ROUE"] else None
FLOU_ME = FLOU.data.copy() if FLOU else None
if G["ROUE"]: comp_roue(True)


def roue_simple(c, r, demi, n=16):
    """Cylindre ferme d'axe X, en repere du nez (pouces) puis en metres."""
    V_ = [(c[0] + s * demi, c[1] + r * math.cos(2 * math.pi * k / n), c[2] + r * math.sin(2 * math.pi * k / n)) for s in (-1, 1) for k in range(n)]; F_ = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    me = bpy.data.meshes.new("t_simple"); me.from_pydata([tuple((A_ @ np.r_[np.array(v), 1])[:3]) for v in V_], [], F_); me.uv_layers.new(name="UVMap"); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); msfs.couleur_blanche(me); return me


PHARE_CD = 136000.0                                          # intensite du phare en candelas [Daher] : valeur d'emission du materiau LIGHTS


def optiques_simples(o):
    """Phare vu de loin : les huit optiques en hexagones plats, places et plaques comme les vraies (meme ilot de texture, retrouve sur le maillage detaille)."""
    B = [K.T2H @ PH.ML @ PH.tra(*PH.vise(x, y, PH.Z_DIODE), 0) for x, y in PH.OPTIQUES]; I = [np.linalg.inv(A_ @ m) for m in B]; me = o.data; n = len(me.loops); vi = np.zeros(n, int); me.loops.foreach_get("vertex_index", vi); v = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(me.vertices))][vi]
    uv = np.zeros(2 * n); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); q = np.stack([v @ m.T for m in I]); k = np.argmin(np.hypot(q[..., 0], q[..., 1]), 0); q = q[k, np.arange(n)]; plat = (q[:, 2] > PH.Z_OPT - PH.BOMBE - .022) & (q[:, 2] < PH.Z_OPT + .001); X = np.c_[q[plat, :2], np.ones(plat.sum())]; U = uv[plat]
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
    if q: simplifie(x, (1, .60, .35, .20, .10)[q])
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
import fiches_textures
with fiches_textures.garde(PROJET): E.termine({"TBM960_TRAIN": NIV["seuils"]}, "TBM960_TRAIN_EXPORT.blend", MV.IMAGES)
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
for q in (1, 2): print("niveau %d, pieces les plus lourdes :" % q, ", ".join("%s %d" % (n, k) for n, k in sorted(E.BILAN[q].items(), key=lambda x: -x[1])[:45]))
