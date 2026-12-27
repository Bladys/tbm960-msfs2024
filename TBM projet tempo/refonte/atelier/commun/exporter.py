# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF d'une famille pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter.py -- <dossier du projet> [dossier de cache] [tout] [modele=NOM[,NOM]]

Lu dans famille.py :
  MODELES = {nom du modele: dict(cote="" | "g" | "d", pieces=fonction(nom de piece sans cote, objet) -> bool, seuils=(...), origine=(x, y, a), tour=degres autour de la verticale : facultatifs)}
  LOINTAINS = {piece: fonction(niveau) -> None (allegement habituel) ou [(contour H, point H dont on reprend l'image)]} : forme simple qui remplace la piece de loin
  CLICS = {nom du modele: {nom de noeud: [((x0, x1), (y0, y1), (a0, a1)), ...]}} : boites invisibles que la souris peut toucher, niveaux 0 a 2
  REGLAGES = ((debuts de nom, dict(part2=.1, petit3=..., niv=...)), ...)   NIV, NIV_VITRES, NIV_FEUX : budgets par niveau   FONDU = {niveau: pouces} : noeud mobile plus petit : fondu dans son pere
  NOEUDS_GARDES = noeuds presents a tous les niveaux (une piece rattachee s'y accroche)   TOUJOURS = commandes dont les noeuds restent mobiles a tous les niveaux   SEPARES = {nom de noeud: debuts de nom} : pieces gardees dans un maillage a elles (zone de clic)
  CACHES : groupes montres ou caches selon l'etat : toujours un noeud a part   POINTS_DE_VUE() -> [(etat, points H)] pour retirer les faces jamais vues   ENTIER : le niveau 0 garde tout   BOUCHONS = {piece: triangles gardes aux niveaux 3 et 4}
Une animation par commande : image 0 = repos (ou butee basse), derniere = fin de course (ou butee haute). Sur l'aile droite, la meme image donne le mouvement symetrique."""
import sys, os, json, re
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, file_attente, famille as FA
import bpy, importlib
import numpy as np
from mathutils import Matrix, Vector
import msfs, articulation as AF, mouvement as K, miroir as MI, exportation as X, niveaux as NV
from exportation import *

ARGS = sys.argv[sys.argv.index("--") + 1:]; OPT = dict(a.split("=", 1) for a in ARGS if "=" in a); POS = [a for a in ARGS if "=" not in a]; PROJET = POS[0]; CACHE = next((a for a in POS[1:] if a != "tout"), None)
MODELES = {n: d for n, d in FA.MODELES.items() if "modele" not in OPT or n in OPT["modele"].split(",")}; FAMILLES_COTE = len(tuple(getattr(FA, "COTES", ("",)))) == 2
E = Export(PROJET, getattr(FA, "FICHIER", FA.COLLECTION + ".blend"), {l: t for l, _, t in FA.ATLAS}, CACHE, sans={2: ("ETIQUETTE",)}); E.SC.frame_set(0); SRC = E.SRC
for o in SRC.values():                                                           # tout est au repos : les pieces sont a leur place, libres
    o.modifiers.clear(); o.parent = None; o.matrix_basis = Matrix(); o.vertex_groups.clear()
for o in [x for x in bpy.data.objects if x.name.startswith("AXE_") or x.type == "ARMATURE"]: bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
OB = lambda p: Vector((A_ @ np.r_[np.asarray(p, float), 1])[:3]); TR = lambda p: Matrix.Translation(OB(p)); SENS = {"": np.ones(3), "g": np.ones(3), "d": np.array([-1.0, 1, 1])}; base = lambda n: (lambda m: m[:-2] if FAMILLES_COTE and m[-2:] in ("_G", "_D") else m)(re.sub(r"\.\d{3}$", "", n))      # deux pieces de meme nom : Blender ajoute .001 a la seconde
sens = lambda c, B: MI.matrice(B) if c == "d" else np.asarray(B, float); co = {n: (lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2 for n, o in SRC.items()}      # positions dans H, en pouces
f = os.path.join(PROJET, "feux_%s.json" % FA.NOM); FEUX = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
REGLAGES = tuple(getattr(FA, "REGLAGES", ())); BOUCHONS = dict(getattr(FA, "BOUCHONS", {})); CACHES = set(getattr(FA, "CACHES", {})); GARDES = set(getattr(FA, "NOEUDS_GARDES", ())); SEPARES = dict(getattr(FA, "SEPARES", {})); TOUJOURS = set(getattr(FA, "TOUJOURS", ())); FONDU = dict(getattr(FA, "FONDU", {2: 4.0, 3: 16.0, 4: 1e9})); RECALE = tuple(getattr(FA, "RECALE", ("\0",)))
NIV = dict(seuils=(70, 30, 11, 3.5, 0), petit=(0, .7, 2.6, 9, 26), surface=(0, .35, 5, 60, 500), arete=(0, 3.0, 7.0, 14, 30), mini=(1, .195, .040, .009, .0025)); NIV.update(getattr(FA, "NIV", {}))
NIV_FEU = dict(petit=(0, 0, 0, 0, 0), surface=(0, 0, 0, 0, 0), arete=(0, .3, .6, 1.2, 2.5), mini=(1, .5, .25, .10, .05)); NIV_FEU.update(getattr(FA, "NIV_FEUX", {})); NIV_VIT = dict(NIV, petit=(0, .7, 2.6, 6, 8), surface=(0, .35, 5, 25, 40), mini=(1, .20, .040, .02, .01)); NIV_VIT.update(getattr(FA, "NIV_VITRES", {}))
for n, o in SRC.items():
    for k, v in next((d for debuts, d in REGLAGES if n.startswith(tuple(debuts))), {}).items(): o[k] = v
for n in SRC:
    if base(n) in BOUCHONS:
        for q in (3, 4): SRC[n]["petit%d" % q] = SRC[n]["surface%d" % q] = 0.0


# ------------------------------------------------------------------ faces jamais vues : cherchees sur l'aile gauche (ou sur la famille entiere), reprises telles quelles a droite
FINES = tuple(getattr(FA, "VUES_FINES", ()))                                     # debuts de nom : grands triangles testes tous les 4,5 mm
GARDEES = tuple(getattr(FA, "FACES_GARDEES", ()))                                # debuts de nom : aucune face retiree


def points_fins(T, pas=.18, bord=.97):
    """points d'un grand triangle (pouces), jusqu'a 3 % de ses bords. Quatre points ne suffisent pas quand une autre piece le cache presque en entier : la face etait effacee et laissait un jour sur son bord (porte de jambe, 10 x 12 mm a cote du doubleur)."""
    m = T.mean(0); T = m + bord * (T - m); n = max(2, int(np.ceil(max(np.linalg.norm(T[k] - T[k - 1]) for k in range(3)) / pas))); return tuple(T[0] + (T[1] - T[0]) * i / n + (T[2] - T[0]) * j / n for i in range(n + 1) for j in range(n + 1 - i))


def vues(noms, cote):
    from mathutils.bvhtree import BVHTree
    V = {n: np.zeros(len(SRC[n].data.polygons), bool) for n in noms}; opaques = [n for n in noms if SRC[n]["atlas"] not in "VELHN"]; TT = {}; s_ = SENS[cote]
    for n in noms:
        t = tris(SRC[n].data); T_ = lis(SRC[n].data.loops, "vertex_index", 1, np.int32)[t]; TT[n] = (T_[:, ::-1] if cote == "d" else T_, lis(SRC[n].data.loop_triangles, "polygon_index", 1, np.int32))
    for e, P in FA.POINTS_DE_VUE():
        M = AF.etat(**e); W, abs_ = {}, set()
        for n in noms:
            g = SRC[n]["os"]
            if g in FA.CACHES and FA.CACHES[g]({**K.CLES, **e}) if hasattr(FA, "CACHES") else False: abs_.add(n); continue
            p = co[n] * s_; W[n] = K.deforme(g, e.get(K.CHAINES[g]["cle"], K.CLES[K.CHAINES[g]["cle"]]), p, M) if g in K.CHAINES else p @ M[g][:3, :3].T + M[g][:3, 3]
        A, B, k = [], [], 0
        for n in opaques:
            if n in abs_: continue
            A.append(W[n]); B.append(TT[n][0] + k); k += len(W[n])
        t = BVHTree.FromPolygons(np.vstack(A).tolist(), np.vstack(B).tolist()); P = np.asarray(P, float)
        for n in noms:
            if n in abs_: continue
            T_, pol = TT[n]; Q = W[n][T_]; N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); L = np.linalg.norm(N, axis=1); g = V[n]; c = Q.mean(1); fin_ = bool(FINES) and n.startswith(FINES)
            for i in NV._part(np.argsort(-L), pol):
                if g[pol[i]] or L[i] < 1e-9: continue
                nn = N[i] / L[i]; d = P - c[i]; l = np.linalg.norm(d, axis=1); k_ = (d @ nn) / l; ok = np.nonzero(k_ > .03)[0]; ok = ok[np.argsort(l[ok] * (1.4 - k_[ok]))][:90]
                for z in (c[i], c[i] + .8 * (Q[i, 0] - c[i]), c[i] + .8 * (Q[i, 1] - c[i]), c[i] + .8 * (Q[i, 2] - c[i])) + (points_fins(Q[i]) if fin_ and L[i] > .5 else ()):
                    o_ = Vector(z + nn * .004); vu = False
                    for j in ok:
                        w = Vector(P[j]) - o_
                        if t.ray_cast(o_, w.normalized(), w.length - .01)[0] is None: vu = True; break
                    if vu: g[pol[i]] = True; break
        print("   vues, cote %s, etat %s : %d faces vues sur %d, %.0f s" % (cote or "-", e, sum(int(v.sum()) for v in V.values()), sum(len(v) for v in V.values()), time.time() - T0), flush=True)
    return V


def visibilite():
    sign = "a1_%d_%.3f" % (sum(len(o.data.polygons) for o in SRC.values()), sum(float(c.astype(float).sum()) for c in co.values())) + "".join("_" + f for f in FINES); fc = os.path.join(CACHE, "visibles_%s.npz" % FA.NOM) if CACHE else None
    if fc and os.path.exists(fc):
        z = np.load(fc)
        if str(z["signature"]) == sign: E.VIS = {n: z[n] for n in z.files if n != "signature"}
    if not E.VIS and hasattr(FA, "POINTS_DE_VUE"):
        if FAMILLES_COTE:
            gauche = [n for n in SRC if SRC[n]["cote"] == "g"]; V = vues(gauche, "g"); propres = [n for n in SRC if SRC[n]["cote"] == "d" and n[:-2] + "_G" not in SRC]; Vd = vues([n for n in SRC if SRC[n]["cote"] == "d"], "d") if propres else {}
            for n in SRC:
                if SRC[n]["cote"] == "d": V[n] = Vd[n] | V.get(n[:-2] + "_G", np.zeros(1, bool)) if Vd else V[n[:-2] + "_G"]
            E.VIS = V
        else: E.VIS = vues(list(SRC), "")
        if NV.PART: os.makedirs(CACHE, exist_ok=True); np.savez_compressed(fc[:-4] + "_%d.npz" % NV.PART[0], signature=sign, **E.VIS); print("PART", NV.PART, flush=True); os._exit(0)
        if fc: os.makedirs(CACHE, exist_ok=True); np.savez_compressed(fc, signature=sign, **E.VIS)
    for n, o in SRC.items():
        E.VIS.setdefault(n, np.ones(len(o.data.polygons), bool))
        if o["atlas"] in "VLEHN" or (GARDEES and n.startswith(GARDEES)): E.VIS[n] = np.ones(len(o.data.polygons), bool)
    print("faces jamais vues : %d sur %d, %.0f s" % (sum((~v).sum() for v in E.VIS.values()), sum(len(v) for v in E.VIS.values()), time.time() - T0), flush=True)


E.entier = bool(getattr(FA, "ENTIER", False))
if "tout" not in ARGS: visibilite()                                              # "tout" : essai rapide, aucune face retiree
else: E.VIS = {n: np.ones(len(o.data.polygons), bool) for n, o in SRC.items()}


def lointain(nom, L):
    """remplace une piece, de loin, par une forme simple decrite par la famille : L = [(contour H en pouces, sens direct vu de dehors ; point H dont on reprend l'image)]. L'image est celle du polygone d'origine le plus proche qui regarde du meme cote."""
    s = SRC[nom]; me0 = s.data; uv0 = me0.uv_layers.active; C0 = lis(me0.polygons, "center", 3) @ np.array(A_)[:3, :3] / IN ** 2; N0 = lis(me0.polygons, "normal", 3) @ np.array(A_)[:3, :3]; aire = lis(me0.polygons, "area", 1); bons = np.nonzero(aire >= np.percentile(aire, 40))[0]; from mathutils.kdtree import KDTree; t = KDTree(len(bons)); [t.insert(C0[i], int(i)) for i in bons]; t.balance()
    V, F, Q = {}, [], []; ix = lambda p: V.setdefault(tuple(np.round(p, 4)), len(V))
    for P, cible in L:
        P = np.asarray(P, float); n = sum(np.cross(P[k] - P[0], P[k + 1] - P[0]) for k in range(1, len(P) - 1)); n = n / max(1e-12, np.linalg.norm(n)); C = t.find_n(cible, 80); j = next((c[1] for c in C if N0[c[1]] @ n > .5 * max(1e-9, np.linalg.norm(N0[c[1]]))), C[0][1]); pol = me0.polygons[j]; u = [tuple(uv0.data[k].uv) for k in list(pol.loop_indices)[:3]]
        for k in range(1, len(P) - 1): F.append((ix(P[0]), ix(P[k]), ix(P[k + 1]))); Q.append((u, pol.material_index))
    me = bpy.data.meshes.new("loin_" + nom); me.from_pydata([tuple(OB(p)) for p in V], [], F); w = me.uv_layers.new(name=uv0.name)
    for m in me0.materials: me.materials.append(m)
    for p, (u, m) in zip(me.polygons, Q):
        p.material_index = m; p.use_smooth = True
        for k, l in enumerate(p.loop_indices): w.data[l].uv = u[k]
    me.set_sharp_from_angle(angle=float(np.radians(NV.ANGLE))); o = bpy.data.objects.new("t_" + nom, me); E.TMP.objects.link(o); return [o]


def morceau(nom, q, niv, faire=E.morceau):
    """Une piece au niveau q ; la reparation de l'image connait sa piece d'origine."""
    b = base(nom); loin = getattr(FA, "LOINTAINS", {}).get(b); L = loin(q) if loin and q else None
    if L and SRC[nom].get("cote") == "d": L = [([(-x, y, a) for x, y, a in reversed(list(P))], (-c[0], c[1], c[2])) for P, c in L]      # formes decrites a la place de l'aile gauche
    if L is not None: return lointain(nom, L) if len(L) else []
    for m in E.MASQUE.values(): m.piece, m.recale = SRC[nom], nom.startswith(RECALE) or b in BOUCHONS
    if b in BOUCHONS and q > 2: SRC[nom]["part%d" % q] = min(1.0, BOUCHONS[b] / max(1, int(E.VIS[nom].sum())))
    NV.ANGLE = max([getattr(FA, "ANGLES", (42, 42, 42, 60, 80))[q]] + [v for p, v in getattr(FA, "LISSAGE", {}).items() if b.startswith(p)]); return faire(nom, q, niv)      # LISSAGE = {debut de nom: angle} : tubes a peu de cotes, gardes ronds


E.morceau = morceau
def cles(c): return [(i, AF.valeur(c, i)) for i in AF.images(c)]


def diag(L):
    if not L: return 0.0
    P = np.vstack([co[n] for n in L]); return float(np.linalg.norm(P.max(0) - P.min(0)))


BILAN = {}
for MODELE, dm in MODELES.items():
    c_ = dm.get("cote", ""); suf = "_" + c_.upper() if c_ else ""; s_ = SENS[c_]; garde = dm.get("pieces"); LES = {n for n, o in SRC.items() if o.get("cote", "") == c_ and (garde is None or garde(base(n), o))}; assert LES, MODELE
    ORI = lambda n: AF.NOEUDS[n]["origine"] * s_ if n else np.zeros(3); LOTS = {n: [] for n in [None] + list(AF.NOEUDS)}; A_PART = {}      # noeud porteur -> pieces ; A_PART : (porteur, nom) -> pieces d'un maillage separe
    for n in sorted(LES):
        g = SRC[n]["os"]
        if g in AF.ETIRES or g in K.CHAINES: continue
        p = AF.PORTEUR.get(g); s = next((k for k, d in SEPARES.items() if base(n).startswith(tuple(d))), None)
        if s: A_PART.setdefault((p, s), []).append(n)
        elif g in CACHES and p != g: A_PART.setdefault((p, g), []).append(n)
        else: LOTS[p].append(n)
    UTILES = set()
    for n in [k for k, L in LOTS.items() if L] + [k[0] for k in A_PART] + [AF.ETIRES[g]["parent"] for g in AF.ETIRES if any(SRC[x]["os"] == g for x in LES)] + [AF.PORTEUR.get(h["parent"]) for g, h in K.CHAINES.items() if h.get("parent") and any(SRC[x]["os"] == g for x in LES)]:      # noeuds de ce modele et leurs peres
        while n: UTILES.add(n); n = AF.NOEUDS[n]["parent"]
    NDS = [n for n in AF.NOEUDS if n in UTILES]; feux = [F0 for F0 in FEUX if (not FAMILLES_COTE or F0.get("cote", c_) in ("", c_)) and (garde is None or any(base(x) == F0.get("piece") for x in LES))]; seuils = dm.get("seuils", NIV["seuils"])

    def fusion(q):
        """noeud -> noeud qui porte ses pieces au niveau q ; un groupe que l'on montre ou cache garde toujours le sien."""
        if q < 2: return {n: n for n in NDS}
        F_ = {}; gros = lambda n: diag(LOTS[n] + [x for (p, _), L in A_PART.items() if p == n for x in L]) > FONDU[q]
        for n in NDS:                                                            # l'ordre de NOEUDS met toujours le pere avant le fils
            p = AF.NOEUDS[n]["parent"]; p = F_.get(p, p); F_[n] = n if n in GARDES or AF.NOEUDS[n]["cle"] in TOUJOURS or AF.NOEUDS[n]["groupe"] in CACHES or gros(n) or any(AF.NOEUDS[m]["parent"] == n and (gros(m) or m in GARDES or AF.NOEUDS[m]["cle"] in TOUJOURS) for m in NDS) else p
        return F_
    for q in range(len(seuils)):
        coll, R = E.modele(MODELE, q); FU = fusion(q); V = {None: R}
        if dm.get("origine") is not None or dm.get("tour"):                      # le point H « origine » devient l'origine du modele, tourne de « tour » degres autour de la verticale ; noeud racine sans deplacement
            assert not NDS, (MODELE, "origine : seulement pour un modele sans partie mobile"); E.REPOS[R.name] = TR(np.asarray(dm.get("origine", (0, 0, 0)), float)) @ Matrix.Rotation(np.radians(dm.get("tour", 0)), 4, "Z")
        if dm.get("place") is not None:                                            # famille dessinee dans son propre repere : un noeud fixe la porte a sa place sur l'avion, et le modele s'accroche a la meme origine que les autres
            P_ = E.vide(dm.get("nom_place", MODELE.replace("TBM960_", "") + "_PLACE"), coll, R, vers_blender(dm["place"]), .2); E.REPOS[P_.name] = Matrix(); V[None] = P_
        for n in NDS:
            if FU[n] != n: continue
            d = AF.NOEUDS[n]; p = d["parent"]
            while p is not None and FU[p] != p: p = AF.NOEUDS[p]["parent"]
            V[n] = E.vide(n + suf, coll, V[p], TR(ORI(n)), .06); op = ORI(p)
            E.anime(V[n], AF.ANIMS[d["cle"]][0] + suf, [(i, TR(op).inverted() @ vers_blender(sens(c_, AF.relatif(d["groupe"], **{d["cle"]: v}))) @ TR(ORI(n))) for i, v in cles(d["cle"])])
        porte = {}
        for n, L in LOTS.items():
            if L: porte.setdefault((FU[n] if n else None, None), []).extend(L)
        for (n, s), L in A_PART.items(): porte.setdefault((FU[n] if n else None, s if q < 4 or s in CACHES else None), []).extend(L)
        for (n, s), L in porte.items():
            nom = s or n or FA.COLLECTION; pere = V[n]
            if s in CACHES: pere = E.vide(s + suf, coll, V[n], None, .06)            # noeud que les comportements montrent ou cachent
            vit = [x for x in L if SRC[x]["atlas"] == "V"]; lum = [x for x in L if SRC[x]["atlas"] == "L"]; E.groupe([x for x in L if x not in vit + lum], nom + suf + "_MESH", coll, pere, q, NIV)
            if vit: E.groupe(vit, nom + suf + "_VITRES", coll, pere, q, NIV_VIT)
            for x in lum: E.groupe([x], x if x + "" not in V else x + "_MESH", coll, pere, q, NIV_FEU)

        def armature(nom, pere, bouts_, act, poses, L, poids):
            """peau : bouts_ = [(os, tete, queue)] en H du cote voulu ; poses(v) -> matrices H absolues (rapportees au repos) ; poids(P en H du cote gauche) -> (n, os)"""
            arm = bpy.data.armatures.new(nom + E.SUF); rig = bpy.data.objects.new(nom + E.SUF, arm); coll.objects.link(rig); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
            for k, a, b in bouts_: z = arm.edit_bones.new(k); z.head = OB(a); z.tail = OB(b)
            bpy.ops.object.mode_set(mode="OBJECT"); rig.parent = pere; rig.matrix_parent_inverse = Matrix(); Wm = E.REPOS[pere.name].inverted(); rig.location = Wm.translation; E.IDS[rig.name] = nom; E.REPOS[rig.name] = Matrix(); E.REPOS_LOCAL[E.SUF, nom] = Wm
            if act:
                nom_a, cle = act; a = E.ACT.get(nom_a) or bpy.data.actions.new(nom_a + "_X"); E.ACT[nom_a] = a; rig.animation_data_create(); rig.animation_data.action = a; der = {}
                for i, v in cles(cle):
                    for (k, _, _), B in zip(bouts_, poses(v)):
                        pb = rig.pose.bones[k]; pb.rotation_mode = "QUATERNION"; Rm = pb.bone.matrix_local; M = Rm.inverted() @ vers_blender(B) @ Rm; qn = M.to_quaternion(); qn = -qn if k in der and der[k].dot(qn) < 0 else qn; der[k] = qn; pb.location, pb.rotation_quaternion = M.translation, qn; pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
            o = E.groupe(L, nom + "_MESH", coll, rig, q, NIV)
            if o:
                Wp = poids(lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3] / IN ** 2 * s_)
                for j, (k, _, _) in enumerate(bouts_):
                    G = o.vertex_groups.new(name=k)
                    for i in np.nonzero(Wp[:, j] > 1e-4)[0]: G.add([int(i)], float(Wp[i, j]), "REPLACE")
                m = o.modifiers.new("Squelette", "ARMATURE"); m.object = rig
        for g, d in AF.ETIRES.items():                                            # cables et ressorts : peau a deux os
            L = [n for n in LES if SRC[n]["os"] == g]
            if not L or q > 1: continue
            Pt = np.vstack([co[n] for n in L]) * s_; u = AF.axe_etire(g); c = Pt.mean(0); s = (Pt - c) @ u; pA, pB = c + s.min() * u, c + s.max() * u; long_ = float(s.max() - s.min()); pere = d["parent"]
            while pere is not None and FU[pere] != pere: pere = AF.NOEUDS[pere]["parent"]
            armature("CABLE_" + g + suf, V[pere], [("%s_%s%s" % (g, k, suf), p * s_, (p + u) * s_) for k, p in (("A", pA), ("B", pB))], (AF.ANIMS[d["cle"]][0] + suf, d["cle"]), lambda v: [sens(c_, B) for B in AF.bouts(g, v, pA, pB)], L, lambda Q: np.stack([1 - np.clip((Q - pA) @ u / long_, 0, 1), np.clip((Q - pA) @ u / long_, 0, 1)], 1))
        for g, ch in K.CHAINES.items():                                          # cables souples : peau a plusieurs os
            L = [n for n in LES if SRC[n]["os"] == g]
            if not L or q > int(ch.get("niveaux", 4)) - 1: continue
            R0 = np.asarray(ch["repos"], float); O = R0[:, :3, 3]; bout = np.vstack([O[1:], [2 * O[-1] - O[-2]]]); inv = np.linalg.inv(R0); pn = AF.PORTEUR.get(ch["parent"]) if ch.get("parent") else None
            while pn is not None and FU[pn] != pn: pn = AF.NOEUDS[pn]["parent"]
            pere = E.vide(g + suf, coll, V[pn], None, .1)
            armature("CHAINE_" + g + suf, pere, [("%s_%02d%s" % (g, k, suf), a * s_, (a + .6 * (b - a)) * s_) for k, (a, b) in enumerate(zip(O, bout))], (AF.ANIMS[ch["cle"]][0] + suf, ch["cle"]), lambda v: [sens(c_, B) for B in np.asarray(ch["poses"](v), float) @ inv], L, lambda Q: K.poids(g, Q))
        for F0 in feux:                                                           # reperes des feux, a tous les niveaux [D] : axe Z du noeud (glTF) dans le sens du faisceau
            d = np.array(F0["dir"], float) * s_; d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d) if abs(d[1]) < .95 else np.array([1.0, 0, 0]); x = x / np.linalg.norm(x); pc = next((y for y in LES if base(y) == F0.get("piece")), None); n = AF.PORTEUR.get(SRC[pc]["os"]) if pc else None
            while n is not None and FU[n] != n: n = AF.NOEUDS[n]["parent"]
            E.vide("LUM_" + F0["nom"].upper() + suf, coll, V.get(n, V[None]), repos(np.asarray(F0["p"], float) * s_, x, np.cross(d, x)), .06)
        for nom, B in (getattr(FA, "CLICS", {}).get(MODELE, {}) if q < 3 else {}).items():      # zones de clic : boites invisibles, un noeud chacune
            Pb = np.array([[(x[i], y[j], a[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)] for x, y, a in B], float).reshape(-1, 3); Fb = [tuple(int(v) + 8 * n for v in f_) for n in range(len(B)) for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
            me = bpy.data.meshes.new(nom + E.SUF); me.from_pydata([tuple(E.REPOS[V[None].name].inverted() @ OB(p)) for p in Pb], [], Fb); me.uv_layers.new(name="UVMap"); msfs.couleur_blanche(me); me.materials.append(msfs.zone_de_clic()); o = bpy.data.objects.new(nom + E.SUF, me); coll.objects.link(o); o.parent = V[None]; o.matrix_parent_inverse = Matrix(); E.IDS[o.name] = nom; E.REPOS_LOCAL[E.SUF, nom] = Matrix()
        E.total()
    BILAN[MODELE] = dict(noeuds={n + suf: AF.NOEUDS[n]["cle"] for n in NDS}, feux=[dict(F0, nom=F0["nom"] + suf) for F0 in feux], cote=c_)
from squelette import courbes
for a in E.ACT.values():
    for c in courbes(a):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
import comportements
try: CF = importlib.import_module("comportements_" + FA.NOM)
except ModuleNotFoundError as x:
    if "comportements_" not in str(x): raise
    CF = None; print("pas encore de comportements pour cette famille")
for m in MODELES: comportements.MODELES[m] = CF.texte(m, {v for k, v in E.IDS.items()}, set(E.ACT)) if CF else ""
LUEUR = [n for n in SRC if SRC[n]["atlas"] == "L"]                                # pieces lumineuses : chaque feu nomme celle qui s'allume avec lui
for m, b in BILAN.items():
    for F0 in b["feux"]:
        s_ = SENS[b["cote"]]; L = [n for n in LUEUR if SRC[n].get("cote", "") == b["cote"]]; d = {n: float(np.linalg.norm(co[n] - np.array(F0["p"]) * s_, axis=1).min()) for n in L}; n = min(d, key=d.get) if d else None; F0["maille"] = n if n and d[n] < 6 else None
    b["animations"] = sorted(E.ACT)
json.dump(BILAN, open(os.path.join(PROJET, "%s.json" % FA.NOM), "w"), indent=1)
import fiches_textures
with fiches_textures.garde(PROJET): E.termine({m: d.get("seuils", NIV["seuils"]) for m, d in MODELES.items()}, getattr(FA, "FICHIER", FA.COLLECTION + ".blend").replace(".blend", "_EXPORT.blend"), max((n for _, n in AF.ANIMS.values()), default=1))
# seuils : jamais sous le plancher que le simulateur tire du nombre de sommets (page LOD Selection System) ; il changerait de niveau plus tot que prevu
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float)
for m in MODELES:
    px = os.path.join(PROJET, "model", m + ".xml"); tx = open(px, encoding="utf-8").read(); S_ = []
    for a, b in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', tx):
        g = json.load(open(os.path.join(PROJET, "model", b), encoding="utf-8")); n = sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m_ in g["meshes"] for p in m_["primitives"]); S_.append((b, float(a), float(np.interp(n, COURBE[:, 0], COURBE[:, 1])), n))
    for i, (b, a, w, n) in enumerate(S_):
        v = a if i == len(S_) - 1 else max(a, float(np.ceil(w * 10.2) / 10)); tx = re.sub(r'minSize="[\d.]+" ModelFile="%s"' % re.escape(b), 'minSize="%g" ModelFile="%s"' % (v, b), tx); print("seuil %-32s %7d sommets, plancher %.1f %%, demande %g, ecrit %g" % (b, n, w, a, v))
    open(px, "w", encoding="utf-8").write(tx)
