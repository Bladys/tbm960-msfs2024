# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du fuselage pour MSFS 2024, avec l'exporteur officiel du SDK : quatre modeles en une execution.
blender --background --python exporter_fus.py -- <dossier du projet> [dossier de cache] [tout]

TBM960_FUSELAGE, TBM960_EMPENNAGE, TBM960_PORTES, TBM960_CABINE : meme origine que l'helice ; src/decoupe.py dit qui porte quoi, d'apres la commande de l'ouvrant, le module et le groupe de chaque piece, jamais son nom.
Une animation par ouvrant (articulation_fus.ANIMS) : image 0 = ferme ; gouvernes : 0 = butee basse, 50 = neutre, 100 = butee haute. Un noeud mobile n'existe que dans le modele qui porte ses pieces.
Chaque vitre et chaque feu est un noeud a part. Les cables qui s'allongent sont des peaux a deux os, sans changement d'echelle : le simulateur n'en lit pas.
GPU_CABLE (cable et prise du groupe de parc) est un noeud a part, cache par les comportements tant que le groupe n'est pas la.

Niveau 0 : tout ce qui peut se voir, sans les faces jamais vues (preuve face par face : loin.vus_par_un_oeil). Niveaux 1 a 3 : ce qui se voit d'assez loin (src/loin.py), allege module par module (src/reduction.py). Dernier niveau : silhouette de 500 sommets, portes fermees.
Fichier maitre avec la propriete de scene faces_vues = 1 : ses faces cachees sont deja parties (refonte/outils/faces_vues.py), l'analyse de visibilite n'est pas refaite."""
import sys, os, json, re
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.append(os.path.dirname(ICI))      # src/ en dernier : ses modules de meme nom ne passent pas devant ceux du fuselage
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import msfs, articulation_fus as AF, exportation as X, niveaux as NV, jeux_fus as JF
from exportation import *
import decoupe as DC, loin as LO, reduction as RD, sommets as SO, seuils as SE, fente_tablette as FT

ARGS = sys.argv[sys.argv.index("--") + 1:]; PROJET = ARGS[0]; ESSAI = "tout" in ARGS; CACHE = ARGS[1] if len(ARGS) > 1 and ARGS[1] != "tout" else None
TMP = os.path.join(CACHE or PROJET, "tmp_%d" % os.getpid()); os.makedirs(TMP, exist_ok=True); cache = lambda n: os.path.join(CACHE, n) if CACHE else None
SOL = (("GPU_CABLE",),)                                                          # debuts de nom des pieces du groupe de parc
E = Export(PROJET, "TBM960_FUSELAGE.blend", {}, CACHE); E.SC.frame_set(0); SRC = E.SRC; FACES_VUES = bool(E.SC.get("faces_vues"))
for o in SRC.values():                                                           # tout est ferme : les pieces sont a leur place, libres
    o.modifiers.clear(); o.parent = None; o.matrix_basis = Matrix()
for o in [x for x in bpy.data.objects if x.name.startswith("AXE_") or x.type == "ARMATURE"]: bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
OB = lambda p: Vector((A_ @ np.r_[np.asarray(p, float), 1])[:3]); TR = lambda p: Matrix.Translation(OB(p)); ORI = lambda n: AF.NOEUDS[n]["origine"] if n else np.zeros(3)
GR = {g: [n for n, o in SRC.items() if o["os"] == g] for g in dict.fromkeys(o["os"] for o in SRC.values())}
LOTS = {n: [] for n in [None] + list(AF.NOEUDS)}                                  # noeud porteur -> pieces
for g, L in GR.items():
    if g not in AF.ETIRES: LOTS[AF.PORTEUR.get(g)] += L
CABLE_SOL = [n for n in SRC if n.startswith(SOL[0])]; LOTS = {n: [x for x in L if x not in CABLE_SOL] for n, L in LOTS.items()}
PRISE = [n for n in SRC if n.startswith("GPU_PRISE")]                                     # prise de parc : maillage a part, zone de clic qui appelle le groupe de parc
RETIRE = ("KARMAN_CARENAGE_FERMETURE_",) if os.environ.get("SANS_AILES") == "1" else ("KARMAN_CARENAGE_NERVURE_", "KARMAN_CARENAGE_RAIDISSEURS_")      # sans ailes : grande nervure verte ; avec les ailes : petite paroi peinte derriere le longeron
LOTS = {n: [x for x in L if x not in PRISE and not x.startswith(RETIRE or ("\0",))] for n, L in LOTS.items()}
f = os.path.join(PROJET, "feux.json"); FEUX = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
co = {n: (lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2 for n, o in SRC.items()}      # positions dans H, en pouces


def diag(L):
    if not L: return 0.0
    P = np.vstack([co[n] for n in L]); return float(np.linalg.norm(P.max(0) - P.min(0)))


# ------------------------------------------------------------------ faces cachees : vues depuis l'exterieur, la cabine et les ouvertures, tout ferme puis tout ouvert
def places():
    """places de l'oeil dans la cabine et dans l'embrasure de chaque ouvrant (pouces)."""
    dedans = np.array([(x, y, a) for a in (-118, -135, -160, -185, -205, -220, -240, -262) for x in (-13, 0, 13) for y in (4, 16, 27)], float); porte = np.array([(x, y, a) for x in (15.0, 24.0, 32.0, 44.0) for y in (-12.0, 4.0, 20.0, 30.0) for a in (-201.0, -211.0, -222.0, -234.0)] + [(x, y, a) for x in (17.0, 27.0, 38.0) for y in (-6.0, 6.0, 20.0) for a in (-117.0, -127.0, -138.0)] + [(x, y, a) for x in (6.0, 16.0, 30.0) for y in (-4.0, 4.0) for a in (-79.0, -85.0, -91.0)], float)
    return dedans, porte


def points_de_vue():
    """[(matrices des groupes, points)] : autour de l'avion, dans la cabine, dans l'embrasure de chaque ouvrant."""
    n = 220; i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; c = 1 - 2 * i / n; s = np.sqrt(1 - c * c); Q = np.stack([s * np.cos(ph), c, s * np.sin(ph)], 1); loin = np.array([0, 6.0, -215.0]) + Q * np.array([150.0, 130.0, 260.0]); pres = np.vstack([np.stack([Q[::3, 0] * 62, 4 + Q[::3, 1] * 55, np.full(len(Q[::3]), a) + Q[::3, 2] * 20], 1) for a in (-90, -135, -180, -220, -270, -330, -385)])
    dedans, porte = places()
    P = np.vstack([loin, pres]); ext = P[(np.abs(P[:, 0]) > 30) | (P[:, 1] > 40) | (P[:, 1] < -32) | (P[:, 2] > -60)]
    return [({}, np.vstack([dedans, ext])), (dict(cabine=1.0, pilote=1.0, soute=1.0, gpu=1.0, issue=1.0, oxygene=1.0), np.vstack([porte, dedans, ext])), (dict(cabine=.5, pilote=.5, soute=.5, gpu=.5, issue=.5, direction=20.0, profondeur=-8.0), np.vstack([porte, ext[::2]])), (dict(direction=-20.0, profondeur=20.0, tab_dir=9.0, tab_prof=-12.0), ext[::2])]


def vues(noms):
    """masque des faces vues d'au moins un point ; une vitre ne cache rien."""
    from mathutils.bvhtree import BVHTree
    V = {n: np.zeros(len(SRC[n].data.polygons), bool) for n in noms}; opaques = [n for n in noms if SRC[n]["atlas"] not in JF.PERCE]; TT = {}
    for n in noms: me = SRC[n].data; t = tris(me); TT[n] = (lis(me.loops, "vertex_index", 1, np.int32)[t], lis(me.loop_triangles, "polygon_index", 1, np.int32))
    for e, P in points_de_vue():
        M = AF.etat(**e); W = {n: co[n] @ M[SRC[n]["os"]][:3, :3].T + M[SRC[n]["os"]][:3, 3] for n in noms}; A, B, k = [], [], 0
        for n in opaques: A.append(W[n]); B.append(TT[n][0] + k); k += len(W[n])
        t = BVHTree.FromPolygons(np.vstack(A).tolist(), np.vstack(B).tolist()); P = P.astype(float)
        for n in noms:
            T_, pol = TT[n]; Q = W[n][T_]; N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); L = np.linalg.norm(N, axis=1); g = V[n]; c = Q.mean(1)
            for i in NV._part(np.argsort(-L), pol):
                if g[pol[i]] or L[i] < 1e-9: continue
                nn = N[i] / L[i]; d = P - c[i]; l = np.linalg.norm(d, axis=1); k_ = (d @ nn) / l; ok = np.nonzero(k_ > .03)[0]; ok = ok[np.argsort(l[ok] * (1.4 - k_[ok]))][:90]
                for z in (c[i], c[i] + .8 * (Q[i, 0] - c[i]), c[i] + .8 * (Q[i, 1] - c[i]), c[i] + .8 * (Q[i, 2] - c[i])):
                    o_ = Vector(z + nn * .004); vu = False
                    for j in ok:
                        w = Vector(P[j]) - o_
                        if t.ray_cast(o_, w.normalized(), w.length - .01)[0] is None: vu = True; break
                    if vu: g[pol[i]] = True; break
        print("   vues, etat %s : %d faces vues sur %d, %.0f s" % (e, sum(int(v.sum()) for v in V.values()), sum(len(v) for v in V.values()), time.time() - T0), flush=True)
    return V


def visibilite():
    N_ = [n for n in SRC if not n.startswith("KARMAN_CARENAGE_FERMETURE_")]; sign = "f2_%d_%.3f" % (sum(len(SRC[n].data.polygons) for n in N_), sum(float(co[n].astype(float).sum()) for n in N_)); fc = os.path.join(CACHE, "visibles_fuselage.npz") if CACHE else None
    if fc and os.path.exists(fc):
        z = np.load(fc)
        if str(z["signature"]) == sign: E.VIS = {n: z[n] for n in z.files if n != "signature"}
    if FACES_VUES: E.VIS = {n: np.ones(len(o.data.polygons), bool) for n, o in SRC.items()}; print("fichier maitre deja sans ses faces cachees : aucune analyse"); return
    if not E.VIS:
        E.VIS = vues([n for n in SRC if n not in CABLE_SOL])
        if NV.PART: os.makedirs(CACHE, exist_ok=True); np.savez_compressed(fc[:-4] + "_%d.npz" % NV.PART[0], signature=sign, **E.VIS); print("PART", NV.PART, flush=True); os._exit(0)
        if fc: os.makedirs(CACHE, exist_ok=True); np.savez_compressed(fc, signature=sign, **E.VIS)
    for n, o in SRC.items():
        E.VIS.setdefault(n, np.ones(len(o.data.polygons), bool))
        if o["atlas"] in JF.ENTIERES: E.VIS[n] = np.ones(len(o.data.polygons), bool)
    print("faces jamais vues : %d sur %d, %.0f s" % (sum((~v).sum() for v in E.VIS.values()), sum(len(v) for v in E.VIS.values()), time.time() - T0), flush=True)


if not ESSAI: visibilite()                                                       # "tout" : essai rapide, aucune face retiree
else: E.VIS = {n: np.ones(len(o.data.polygons), bool) for n, o in SRC.items()}

# lampes : une matiere par sorte de feu, avec sa vraie luminance en candelas par metre carre [D] page Exterior Lights ; feu arriere : bloc central = position, les deux rangees = eclats [E]
LAMPES = {"CABINE_PLAFONNIERS": ("TBM960_LAMPE_CABINE", 220.0), "SOUTE_ECLAIRAGE": ("TBM960_LAMPE_COFFRE", 6000.0), "PP_PHARE_DIODES": ("TBM960_FEU_GIVRE", 60000.0), "QUEUE_FEU_DIODES": ("TBM960_FEU_ARRIERE", 20000.0), "QUEUE_FEU_ECLATS": ("TBM960_FEU_ECLATS", 150000.0)}
if "QUEUE_FEU_DIODES" in SRC and "QUEUE_FEU_ECLATS" not in SRC:
    o = SRC["QUEUE_FEU_DIODES"]; x = o.copy(); x.data = o.data.copy(); x.name = "QUEUE_FEU_ECLATS"; bpy.context.scene.collection.objects.link(x); P_ = co["QUEUE_FEU_DIODES"]; vi = lis(o.data.loops, "vertex_index", 1, np.int32); y_ = np.array([P_[vi[p.loop_start:p.loop_start + p.loop_total], 1].mean() for p in o.data.polygons]); mil = np.abs(y_ - 19.999) < .24
    garde_faces(o.data, mil); garde_faces(x.data, ~mil); SRC["QUEUE_FEU_ECLATS"] = x; co["QUEUE_FEU_ECLATS"] = (lis(x.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2; co["QUEUE_FEU_DIODES"] = (lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2
    for n in ("QUEUE_FEU_DIODES", "QUEUE_FEU_ECLATS"): E.VIS[n] = np.ones(len(SRC[n].data.polygons), bool)
    for L in LOTS.values(): L += ["QUEUE_FEU_ECLATS"] if "QUEUE_FEU_DIODES" in L else []
    print("feu arriere : %d faces de position, %d faces d'eclats" % (mil.sum(), (~mil).sum()))
for n, (nom_, cd) in LAMPES.items():
    if n in SRC: m_ = SRC[n].data.materials[0].copy(); m_.name = nom_; m_.msfs_emissive_scale = cd; SRC[n].data.materials[0] = m_
for F0 in FEUX:
    if F0["nom"] == "FEU_ECLATS_QUEUE": F0["piece"] = "QUEUE_FEU_ECLATS"

FOND = {2: 4.0, 3: 16.0}                                                          # noeud mobile plus petit que cela (pouces) : fondu dans son pere a ce niveau
COURSE = {}


def course(n):
    """plus grand deplacement d'un noeud par rapport a son pere, sur toute sa commande (pouces)"""
    if n not in COURSE: d = AF.NOEUDS[n]; P = np.vstack([co[x] for x in LOTS[n]]); b = np.array(np.meshgrid(*zip(P.min(0), P.max(0)))).reshape(3, -1); b = np.vstack([b, np.ones(8)]); M = [AF.relatif(d["groupe"], **{d["cle"]: v}) for _, v in cles(d["cle"])]; COURSE[n] = max(float(np.linalg.norm(((np.asarray(m) - np.asarray(M[0])) @ b)[:3], axis=0).max()) for m in M)
    return COURSE[n]


def garde_noeud(n, q):
    """un noeud reste mobile s'il est grand, ou si, fondu dans son pere, il se verrait loin de sa place porte ouverte (marches du pilote, corps des verins)"""
    t = diag(LOTS[n]) if q < 4 else 0; return q < 4 and (t > FOND[q] or (t > .75 * FOND[q] and course(n) > FOND[q]))


def fusion(q):
    """noeud -> noeud qui porte ses pieces au niveau q."""
    if q < 2: return {n: n for n in AF.NOEUDS}
    F_ = {}
    for n in AF.NOEUDS:                                                          # l'ordre de NOEUDS met toujours le pere avant le fils
        p = AF.NOEUDS[n]["parent"]; p = F_.get(p, p); gouv = AF.NOEUDS[n]["cle"] in ("direction", "profondeur"); F_[n] = n if garde_noeud(n, q) or any(AF.NOEUDS[m]["parent"] == n and garde_noeud(m, q) for m in AF.NOEUDS) else p
    return F_


def cles(c): return [(i, AF.valeur(c, i)) for i in AF.images(c)]


# ------------------------------------------------------------------ toutes les pieces en tableaux : metres, x a gauche, y en haut, z vers le nez
A3 = np.array(A_)[:3, :3] / IN; POSTE = json.load(open(os.path.join(ICI, "..", "poste_simple.json"), encoding="utf-8"))["pieces"]; MATS = []; TRANSPARENTES = JF.ENTIERES; RELIEF = [l for l in JF.FILMS if l not in "EU"]      # traitees a part : vitres, lampes, etiquettes, immatriculation, films ; RELIEF : joints et rivets des toles peintes (H, N)


def porte_par_le_poste(n, P, T):
    """triangles de la piece que le module TBM960_POSTE (poste de pilotage simple) porte deja : exportes ici aussi, ils seraient en double et ne suivraient pas les commandes. P en pouces."""
    d = POSTE.get(n)
    if not d or d.get("entier"): return np.full(len(T), bool(d))
    c = RD.morceaux(T); m = c.max() + 1; lo, hi = np.full((m, 3), 1e9), np.full((m, 3), -1e9); np.minimum.at(lo, np.repeat(c, 3), P[T.ravel()]); np.maximum.at(hi, np.repeat(c, 3), P[T.ravel()]); nb = np.bincount(c); pris = np.zeros(m, bool); manque = 0
    for a, b, k in d["morceaux"]:
        e = np.abs(lo - a).max(1) + np.abs(hi - b).max(1) + np.where(pris | (nb != k), 1e9, 0); j = int(e.argmin())
        if e[j] < .05: pris[j] = True
        else: manque += 1
    if manque: print("ATTENTION, %s : %d morceaux du poste simple introuvables, src/poste_simple.json est a refaire" % (n, manque))
    return pris[c]


def fiche(n):
    o = SRC[n]; g_ = o["os"]; et = g_ in AF.ETIRES; nd = AF.ETIRES[g_]["parent"] if et else AF.PORTEUR.get(g_); cle = AF.ETIRES[g_]["cle"] if et else AF.NOEUDS[nd]["cle"] if nd else None
    return dict(nom=n, atlas=o["atlas"], os=g_, noeud=nd, etire=g_ if et else None, part="PRISE" if n in PRISE else "CABLE_SOL" if n in CABLE_SOL else None, modele=DC.modele_de(n, o.get("module", ""), o["atlas"], cle, o.get("dedans"), JF.MODULES_CABINE))


def tableaux():
    L = [[] for _ in range(8)]; F_ = []; k = npol = pris = 0; champ = []
    for n in sorted(x for x in SRC if not x.startswith(RETIRE)):
        o = SRC[n]; me = o.data; t = tris(me); pol = lis(me.loop_triangles, "polygon_index", 1, np.int32); c = lis(me.loops, "vertex_index", 1, np.int32)[t]; nn = lis(me.corner_normals, "vector", 3) @ A3; w = ~porte_par_le_poste(n, co[n], c); pris += int((~w).sum())
        if not w.any(): continue
        rang = {id(m): i for i, m in enumerate(MATS)}; s = [m.material for m in o.material_slots]; [MATS.append(m) for m in s if not any(m is x for x in MATS)]; im = np.array([next(i for i, x in enumerate(MATS) if x is m) for m in s])[np.minimum(lis(me.polygons, "material_index", 1, np.int32), len(s) - 1)]
        for x, y in zip(L, (co[n].astype(float) * IN, c[w] + k, nn[t[w]].reshape(-1, 9), uvs(me)[t[w]].reshape(-1, 6), pol[w].astype(np.int64) + npol, np.full(int(w.sum()), len(F_)), E.VIS[n][pol[w]], im[pol[w]])): x.append(y)
        F_.append(fiche(n)); champ.append(o.get("normales") == "champ"); k += len(co[n]); npol += len(me.polygons)
    P, C, N, U, F, Q, V, M = [np.concatenate(x) for x in L]; r = FT.perce(P, C, N, U); print("fente du logement de la tablette : %s" % ("%d triangles autour" % r[5].sum() if r else "RIEN A PERCER, planche de bord absente ou deja percee"))
    if r: P, C, N, U, s, neuf = r; F, Q, V, M = F[s], Q[s], V[s] | neuf, M[s]
    ch = np.array(champ)[Q]; at = np.array([f["atlas"] for f in F_])[Q]; N, n = SO.adoucit(P, C, N, F, ~ch & ~np.isin(at, list(TRANSPARENTES)))
    g = LO.Geo(F_, P, C, N, U, Q, V); g.M = M; g.case = RD.ilots(C, U, Q); g.voile = np.array([f["part"] == "CABLE_SOL" for f in F_])[Q]; print("%d pieces, %d triangles, %d laisses au poste simple, %d petites aretes adoucies, %.0f s" % (len(F_), len(C), pris, n, time.time() - T0), flush=True); return g


g = tableaux(); ORD = ~np.isin(g.atlas, list(TRANSPARENTES)); PEINT = "AFBQ" + ("D" if set("PT") & {f["atlas"] for f in g.pieces} else ""); SEUIL_PX = 3      # planches dont les coutures d'image tiennent serre : peintes par les livrees (D ne porte plus que le dehors des portes quand le dedans a ses planches P et T)
if not ESSAI and not FACES_VUES:
    dedans, porte = places(); PR = LO.vus_de_pres(g, AF.etat, JF.PERCE, [dedans, np.vstack([porte, dedans]), porte, []], TMP, cache("pres_fuselage.npz"), dit=print); plus = (PR >= SEUIL_PX) & ~g.vu; g.vu |= plus; print("contre-epreuve de pres : %d faces dites cachees se voient, gardees (%.0f cm2)" % (plus.sum(), g.aire[plus].sum() * 1e4), flush=True)
    plus = LO.vus_par_un_oeil(g, AF.etat, JF.PERCE, os.path.join(PROJET, "model"), TMP, cache("oeil_fuselage.npz"), dit=print) & ~g.vu; g.vu |= plus; print("preuve face par face : %d faces dites cachees qu'un oeil peut voir, gardees (%.0f cm2) ; %d faces laissees, %.0f s" % (plus.sum(), g.aire[plus].sum() * 1e4, (~g.vu).sum(), time.time() - T0), flush=True)
SEMIS = 24 if ESSAI else None; LOIN = lambda q, ote: LO.vus_de_loin(g, AF.etat, JF.PERCE, TMP, q, ote, None if ESSAI else cache("loin_fuselage_%d.npz" % q), SEMIS)


def porteurs(q):
    """numero du porteur de chaque piece au niveau q : deux porteurs differents ne sont jamais soudes"""
    FU = fusion(q); return [(f["part"] if q < 3 and f["part"] else "CABLE_" + f["etire"] if f["etire"] and q < 2 else FU.get(f["noeud"], f["noeud"])) or "" for f in g.pieces]


def numeros(q): L = porteurs(q); s = sorted(set(L)); return np.array([s.index(x) for x in L])[g.Q]


PX, OTE = {}, {}; fini = lambda q: np.array([(f["etire"] is not None and q > 1) or (f["part"] is not None and q > 2) for f in g.pieces])[g.Q]      # cables qui s'allongent, prise de parc : absents de loin
PX[1] = LOIN(1, None); OTE[1] = LO.abandons(g, ORD, PX[1].sum(0), LO.reperes(g, PX[1].sum(0))[1], numeros(1), LO.MONTRE[1], LO.VUE[1])
for q in (2, 3): v = PX[q - 1].sum(0); OTE[q] = OTE[q - 1] | fini(q) | LO.abandons(g, ORD & ~OTE[q - 1], v, LO.reperes(g, v)[1], numeros(q), LO.MONTRE[q], LO.VUE[q]); PX[q] = LOIN(q, OTE[q])
for q in (1, 2, 3): OTE[q] = OTE[q] & ~g.voile
FORCE = g.voile.copy(); n_ = numeros(1); v = np.bincount(n_, ORD & g.vu & ~OTE[1] & (PX[1].sum(0) > 0)) > 0; seuls = ORD & g.vu & ~v[n_]; FORCE |= seuls; OTE[1] = OTE[1] & ~seuls      # un noeud mobile du niveau 0 ne disparait pas au niveau 1, meme si rien n'en depasse
if seuls.any(): print("   gardes au niveau 1 sans etre vus :", sorted({porteurs(1)[k] for k in np.unique(g.Q[seuls])}), int(seuls.sum()), "triangles")
plus = (PX[1].sum(0) >= SEUIL_PX) & ~g.vu; g.vu |= plus; print("passes de loin : %d faces dites cachees se voient, gardees ; vues de loin %s sur %d, %.0f s" % (plus.sum(), [int((PX[q].sum(0) > 0).sum()) for q in (1, 2, 3)], g.vu.sum(), time.time() - T0), flush=True)


# ------------------------------------------------------------------ couches de triangles d'un modele : dict(P, N, U, T, M matiere, Q piece)
def couche(s):
    """triangles du masque s tels quels, un sommet par place, normale et image"""
    if not s.any(): return None
    T, i = SO.unique(g.C[s], g.N[s], g.U[s], g.M[s]); return dict(P=g.P[g.C[s].ravel()[i]].copy(), N=g.N[s].reshape(-1, 3)[i].copy(), U=g.U[s].reshape(-1, 2)[i].copy(), T=T, M=g.M[s], Q=g.Q[s])


def allegee(r): return dict(P=r["P"], N=r["N"], U=r["U"], T=r["T"], M=g.M[r["source"]], Q=g.Q[r["source"]])


def reduite(s, q, cible, **opt):
    """couche allegee a part : vitres, lampes, films"""
    i = np.nonzero(s)[0]
    if not len(i): return None
    X_, T_ = RD.soude(g.P, g.C[i], g.Q[i]); r = RD.allege(X_, T_, g.N[i], g.U[i], g.case[i], dossier=TMP, cible=int(cible), **opt); r["source"] = i[r["source"]]; return allegee(r)


_ARBRES = {}


def arbre(q, L=()):
    """tole de tous les modeles au niveau q, portes fermees : ce sur quoi les etiquettes et les films sont poses"""
    if q not in _ARBRES:
        if q == 0: s = ORD & g.vu; L = [dict(P=g.P, T=g.C[s])]
        k, P_, T_ = 0, [], []
        for c in L: P_.append(c["P"]); T_.append(c["T"] + k); k += len(c["P"])
        _ARBRES[q] = BVHTree.FromPolygons(np.concatenate(P_).tolist(), np.concatenate(T_).tolist())
    return _ARBRES[q]


def dessus(P, W, q, portee=.015):
    """de combien (metres) la tole allegee du niveau q, ou du niveau d'avant, passe au-dessus de chaque point P, le long de W ; -portee : pas de tole en face. Une piece qui couvrait deja le point au niveau 0, ou qui passe plus haut que
    ce que l'allegement peut deplacer (4 mm au niveau 1, 7 mm au niveau 2, 25 mm au niveau 3), est une voisine : elle ne compte pas."""
    h = _dessus(P, W, (q - 1, q), portee); h[(h > (0, .004, .007, .025)[q]) | (_dessus(P, W, (0,), portee) > .0008)] = -portee; return h


def _dessus(P, W, niveaux, portee):
    R = np.full(len(P), -portee)
    for q in niveaux:
        t = arbre(q)
        for i, (p, w) in enumerate(zip(P, W)):
            w = Vector(w); a, n_, _, d = t.ray_cast(Vector(p) + w * portee, -w, 2 * portee)
            if a is not None and n_.dot(w) > .3: R[i] = max(R[i], portee - d)
    return R


_LISIBLES = {}


def lisibles(m, q):
    """etiquettes et bandes fines du modele m qui se lisent encore au niveau q. Par morceau (une plaque, une ligne de lettres) : (triangles, normale moyenne). Rend aussi le masque de leurs triangles."""
    if (m, q) in _LISIBLES: return _LISIBLES[m, q]
    s = np.isin(g.atlas, list("EU")) & (g.modele == m) & g.vu
    masque = np.zeros(len(g.C), bool); R = _LISIBLES[m, q] = ([], masque)
    if q > 2 or not s.any(): return R
    i = np.nonzero(s)[0]; X_, T_ = RD.soude(g.P, g.C[i], g.Q[i]); c = RD.morceaux(T_); n = c.max() + 1; Y = X_[T_]; lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, c, Y.min(1)); np.maximum.at(hi, c, Y.max(1)); taille = np.sort(hi - lo, axis=1)[:, 1]; nm = np.stack([np.bincount(c, g.aire[i] * g.normale[i, k], n) for k in range(3)], 1); nm /= np.maximum(np.linalg.norm(nm, axis=1), 1e-12)[:, None]; v = PX[q].sum(0); o = np.nonzero(ORD & g.vu)[0]
    for k in range(n):
        if taille[k] < (.008, .008, .035)[q]: continue
        j = c == k; ce = np.average(Y[j].mean(1), axis=0, weights=g.aire[i[j]]); a, _, t_, d = arbre(0).find_nearest(Vector(ce))
        if a is None or d > .02 or not v[o[t_]]: continue                       # la tole dessous ne se voit pas d'aussi loin
        R[0].append((i[j], nm[k])); masque[i[j]] = True
    return R


def etiquettes(m, q):
    """etiquettes et bandes fines lisibles, entieres, au-dessus de la tole allegee"""
    L, D = [], np.zeros((len(g.C), 3)); monte = []
    for i, nm in lisibles(m, q)[0]:
        Y = g.X[i]; p = np.concatenate([Y.reshape(-1, 3), Y.mean(1), Y[:, :2].mean(1)]); w = np.repeat(nm[None], len(p), 0); e = max(0.0, dessus(p, w, q).max() + (0, .0003, .0010)[q])
        L.append(i); D[i] = nm * e; monte.append(e)
    if not L: return None
    s = np.zeros(len(g.C), bool); s[np.concatenate(L)] = True; r = couche(s); dep = np.zeros((len(r["P"]), 3)); dep[r["T"]] = D[s][:, None]; r["P"] += dep; print("   etiquettes : %d triangles, %d morceaux, soulevees de %.1f mm au plus" % (s.sum(), len(monte), 1000 * max(monte))); return r


def relief(m, q):
    """joints et rangs de rivets des toles peintes (planches H et N) : entiers jusqu'au niveau 2, poses sommet par sommet au-dessus de la tole allegee, puis plus rien"""
    s = np.isin(g.atlas, RELIEF) & (g.modele == m) & g.vu
    if q > 2 or not s.any(): return None
    r = couche(s); T, n = r["T"], len(r["P"]); bout = [[0], [1], [2], [0, 1, 2], [0, 1], [1, 2], [2, 0]]; p = np.concatenate([r["P"]] + [r["P"][T][:, b].mean(1) for b in bout[3:]]); w = np.concatenate([r["N"]] + [r["N"][T][:, b].mean(1) for b in bout[3:]]); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-12); h = dessus(p, w, q); e = h[:n].copy()
    for k, b in enumerate(bout[3:]):
        for c in b: np.maximum.at(e, T[:, c], h[n + k * len(T):n + (k + 1) * len(T)])      # la tole entre deux sommets compte aussi
    e = np.maximum(e, 0) + (0, .0003, .0010)[q]; r["P"] = r["P"] + r["N"] * e[:, None]; print("   relief des toles : %d triangles, souleves de %.1f mm en moyenne, %.1f mm au plus" % (len(T), e.mean() * 1000, e.max() * 1000)); return r


def films(m, q):
    """immatriculation : film peint par le simulateur. Son image couvre exactement le carre 0-1, ou la part ecrite dans o["cadre"]. De loin, le film suit la tole allegee et s'en ecarte."""
    R = []
    for k, f in enumerate(g.pieces):
        if f["atlas"] not in "IJ" or f["modele"] != m or q > 3: continue
        s = g.Q == k; r = couche(s) if q < 2 else reduite(s, q, s.sum() * (0, 0, .4, .12)[q], ecart=(0, 0, .5, 3)[q], couture=0, image=.3); a = r["U"]; b = (a - a.min(0)) / (a.max(0) - a.min(0)); z = np.array(list(SRC[f["nom"]].get("cadre", (0, 0, 1, 1))), float); r["U"] = z[:2] + b * (z[2:] - z[:2])
        if q: p = np.concatenate([r["P"], r["P"][r["T"]].mean(1), r["P"][r["T"]][:, :2].mean(1), r["P"][r["T"]][:, 1:].mean(1)]); w = np.concatenate([r["N"], r["N"][r["T"]].mean(1), r["N"][r["T"]][:, :2].mean(1), r["N"][r["T"]][:, 1:].mean(1)]); w /= np.linalg.norm(w, axis=1, keepdims=True); e = max(0.0, dessus(p, w, q, .03).max() + (0, .0004, .0015, .005)[q]); r["P"] = r["P"] + r["N"] * e; print("   %s : %d triangles, souleve de %.1f mm" % (f["nom"], len(r["T"]), e * 1000))
        R.append(r)
    return R


VITRES = g.atlas == "V"; PART_V, PART_L = (1, .5, .35, .12, 0), (1, .5, .25, .10, .05)      # vitres et lampes : presentes a tous les niveaux, un feu doit s'allumer de loin [D]


def lampes(m, q, mini=12):
    R = []
    for k, f in enumerate(g.pieces):
        if f["atlas"] == "L" and f["modele"] == m: s = g.Q == k; R.append(couche(s) if not q else reduite(s, q, max(mini, s.sum() * PART_L[q]), couture=0, image=0, bord=1))
    return R


def texel_sombre(l, s):
    """image d'un point noir de la planche l, dans toutes les livrees, pris au milieu d'un triangle du masque s : les vitres opaques du dernier niveau. Rend uv et clarte (0 a 1), ou None."""
    i = np.nonzero(s & (g.atlas == l))[0]; u = g.U[i].reshape(-1, 3, 2).astype(float); e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; ok = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) * 512 * 256 > 3; u = u[ok].mean(1) % 1; clair = np.zeros(len(u)); vues_ = 0
    for d in sorted(os.listdir(PROJET)):
        f = os.path.join(PROJET, d, JF.JEUX[l]["mat"] + "_ALBD.png")
        if (d == "texture" or d.startswith("texture.")) and os.path.exists(f) and len(u): im = bpy.data.images.load(f, check_existing=False); im.scale(512, 512); a = np.empty(512 * 512 * 4, np.float32); im.pixels.foreach_get(a); clair = np.maximum(clair, a.reshape(512, 512, 4)[(u[:, 1] * 512).astype(int) % 512, (u[:, 0] * 512).astype(int) % 512, :3].max(1)); bpy.data.images.remove(im); vues_ += 1
    return (u[clair.argmin()], float(clair.min())) if vues_ else None


SILHOUETTE = {}


def dernier(m, budget):
    """silhouette, portes fermees : la tole, et les vitres en noir opaque, sur la meme image que la tole. Les modules du dehors sortent d'une seule coque fermee (loin.silhouette) : ni trou, ni fente entre eux. La cabine, cachee par ces vitres opaques, est allegee a part."""
    md = g.modele == m; axe = np.array([0, 6.0 * IN, 0]); c = g.X.mean(1) - axe; c[:, 2] = 0; v = VITRES & g.vu & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = ORD & ~g.voile; px = PX[3][0]
    if m == "TBM960_CABINE": o = LO.dernier(g, (t | v) & md, px, LO.reperes(g, px), budget, TMP, v & md)
    else:
        if not SILHOUETTE: X = [x for x in DC.MODELES if x != "TBM960_CABINE" and (t & (g.modele == x)).any()]; SILHOUETTE.update(LO.silhouette(g, t, v, px, X, [DC.PLAFOND[4] - 8 - sum(len(c_["P"]) for c_ in lampes(x, 4, 4) if c_) for x in X], TMP))
        o = SILHOUETTE[m]
    s = o["source"]; o = dict(o, M=g.M[s].copy(), Q=g.Q[s]); w = VITRES[s]; print("   %s dernier niveau : %s" % (m, o["texte"].split(" ; ")[0]))
    if w.any() and (~w).any():
        l = max("AFBQDCGPTS", key=lambda x: g.aire[s[~w]][g.atlas[s[~w]] == x].sum()); n = texel_sombre(l, md & g.vu)
        if n and n[1] < .3: o["U"][np.unique(o["T"][w])] = n[0]; o["M"][w] = np.bincount(g.M[s[~w]][g.atlas[s[~w]] == l]).argmax(); print("   vitres du dernier niveau : point noir de la planche %s, clarte %.2f" % (l, n[1]))
        else: print("   vitres du dernier niveau : aucun point noir, matiere de vitre gardee", n)
    return o


TRIS = {}


def niveau(m, q):
    """couches du modele m au niveau q"""
    md = g.modele == m; n0 = int((md & g.vu).sum())
    if q == 0: return [couche(md & g.vu & ~np.isin(g.atlas, list("IJ")))] + films(m, 0)
    L = lampes(m, q, 4 if q == 4 else 12); compte = lambda L: (sum(len(c["T"]) for c in L if c), sum(len(c["P"]) for c in L if c)); plafond = DC.PLAFOND_PROPRE.get((m, q), DC.PLAFOND[q])
    if q == 4: return [dernier(m, plafond - 8 - compte(L)[1])] + L
    v = VITRES & md & g.vu
    if v.any(): L.append(reduite(v, q, v.sum() * PART_V[q], couture=0, image=.02, bord=10))
    px = PX[q].sum(0); dens = LO.reperes(g, px); t, s = compte(L); c = [couche(np.isin(g.atlas, RELIEF) & md & g.vu), couche(lisibles(m, q)[1])] if q < 3 else []; j = compte(c); t += sum(int((g.Q == k).sum() * (1, 1, .4, .12)[q]) for k, f in enumerate(g.pieces) if f["atlas"] in "IJ" and f["modele"] == m); cible = max(.5 * DC.PART[q] * n0, DC.PART[q] * n0 - t - j[0])      # relief des toles et etiquettes sont gardes entiers : la tole paie pour eux, jusqu'a la moitie de sa part
    if (m, q - 1) in TRIS: cible = min(cible, max(.35 * TRIS[m, q - 1], .52 * TRIS[m, q - 1] - t - j[0]))          # le niveau d'avant a pu etre serre par son plafond de sommets : celui-ci suit, sinon il ne sert a rien
    while True:
        r = LO.niveau(g, ORD & md, px, dens, numeros(q), q, cible, PEINT, TMP, OTE[q], FORCE if q == 1 else g.voile); a = len(r["P"]) + s + j[1] + 100      # 100 : immatriculation
        if a <= plafond: break
        cible *= .985 * plafond / a
    TRIS[m, q] = len(r["T"]) + t + j[0]; print("   %s niveau %d : %s" % (m, q, r["texte"])); return [allegee(r)] + L


# ------------------------------------------------------------------ maillages Blender, un sommet par sommet du jeu
def pose(nom, coll, parent, L):
    """un maillage enfant de parent, sans transformation propre. L : couches (deja limitees aux triangles voulus)"""
    k, A = 0, [[] for _ in range(5)]
    for c in L:
        T = c["T"]; X_ = c["P"][T]; ok = np.linalg.norm(np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]), axis=1) > 1e-12; T = T[ok]
        if not len(T): continue
        v, j = np.unique(T, return_inverse=True)
        for x, y in zip(A, (c["P"][v], c["N"][v], c["U"][v], j.reshape(-1, 3) + k, c["M"][ok])): x.append(y)
        k += len(v)
    if not k: return None
    P, N, U, T, M = [np.concatenate(x) for x in A]; W = np.array(E.REPOS[parent.name].inverted()); B = (P @ A3.T) @ W[:3, :3].T + W[:3, 3]; R = (N @ A3.T) @ W[:3, :3].T; R /= np.maximum(np.linalg.norm(R, axis=1), 1e-12)[:, None]; me = bpy.data.meshes.new(nom + E.SUF); n = len(T)
    me.vertices.add(len(B)); me.vertices.foreach_set("co", B.astype(np.float32).ravel()); me.loops.add(3 * n); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32)); m_, j = np.unique(M, return_inverse=True)
    for x in m_: me.materials.append(MATS[x])
    me.polygons.foreach_set("material_index", j.reshape(-1).astype(np.int32)); me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", U[T.ravel()].astype(np.float32).ravel()); a = me.attributes.new("custom_normal", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", R.astype(np.float32).ravel()); msfs.couleur_blanche(me)      # normales libres, une par sommet : codees en angles, elles se dedoublaient au bord des coutures
    o = bpy.data.objects.new(nom + E.SUF, me); coll.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); E.IDS[o.name] = nom; E.REPOS_LOCAL[E.SUF, nom] = Matrix(); E.bilan[-1][nom] = n; return o


def destinations(q):
    """(maillage, noeud qui le porte) de chaque piece au niveau q"""
    FU = fusion(q); R = []
    for f in g.pieces:
        m, x, n = f["modele"], f["nom"], f["noeud"]; n = FU.get(n, n); base = n or m[7:]; fixe = (n + "_MESH") if n else DC.FIXES[m]; a = f["atlas"]
        if q == 4: R.append((x if a == "L" else DC.FIXES[m], None)); continue
        if f["etire"]: R.append(("CABLE_%s_MESH" % f["etire"], "CABLE_" + f["etire"]))
        elif f["part"]: R.append(("PRISE_DE_PARC_MESH", None) if f["part"] == "PRISE" else ("GPU_CABLE_MESH", "GPU_CABLE"))
        elif a == "V": R.append(((x if x != base else x + "_MESH") if q < 2 else base + "_VITRES", n))
        else: R.append((x if a in "LIJ" else fixe, n))
    return R


def cable(g_, coll, V, FU):
    """squelette a deux os d'un cable qui s'allonge ; rend l'objet et la mesure de la part de chaque os"""
    d = AF.ETIRES[g_]; P = np.vstack([co[n] for n in GR[g_]]); u = AF.axe_etire(g_); c = P.mean(0); s = (P - c) @ u; pA, pB = c + s.min() * u, c + s.max() * u; long_ = float(s.max() - s.min()); pere = d["parent"]
    while pere is not None and FU[pere] != pere: pere = AF.NOEUDS[pere]["parent"]
    nom = "CABLE_" + g_; arm = bpy.data.armatures.new(nom + E.SUF); rig = bpy.data.objects.new(nom + E.SUF, arm); coll.objects.link(rig); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for k, p in (("A", pA), ("B", pB)): b = arm.edit_bones.new("%s_%s" % (g_, k)); b.head = OB(p); b.tail = OB(p + 1.0 * u)
    bpy.ops.object.mode_set(mode="OBJECT"); rig.parent = V[pere]; rig.matrix_parent_inverse = Matrix(); W = TR(ORI(pere)).inverted(); rig.location = W.translation; E.IDS[rig.name] = nom; E.REPOS[rig.name] = Matrix(); E.REPOS_LOCAL[E.SUF, nom] = W
    act = AF.ANIMS[d["cle"]][0]; a = E.ACT.get(act) or bpy.data.actions.new(act + "_X"); E.ACT[act] = a; rig.animation_data_create(); rig.animation_data.action = a
    for i, v in cles(d["cle"]):
        for k, B in zip("AB", AF.bouts(g_, v, pA, pB)):
            pb = rig.pose.bones["%s_%s" % (g_, k)]; pb.rotation_mode = "QUATERNION"; Rm = pb.bone.matrix_local; M = Rm.inverted() @ vers_blender(B) @ Rm; pb.location, pb.rotation_quaternion = M.translation, M.to_quaternion(); pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
    return rig, lambda x: np.clip((x @ np.array(A_)[:3, :3] / IN ** 2 - pA) @ u / long_, 0, 1)


def modele_du_feu(F0):
    pc = F0.get("piece"); return next((f["modele"] for f in g.pieces if f["nom"] == pc), None) or DC.modele_de(pc or "", F0.get("module", ""), "L", None, None, JF.MODULES_CABINE)


for F0 in FEUX: F0["modele"] = modele_du_feu(F0)
# grain fin : une matiere de plus pour les memes images, invisible au-dela de quelques metres. Des le niveau 1, chaque variante se fond dans la matiere de sa planche : un lot d'affichage de moins par piece
M0, LISSE, GRAINS = g.M, np.arange(len(MATS)), {j["mat"] + "_" + d: j["mat"] for j in JF.JEUX.values() for d in JF.DETAILS}
for i, m in enumerate(list(MATS)):
    b = bpy.data.materials.get(GRAINS.get(m.name, "")) if m.name in GRAINS else None
    if b is not None:
        if not any(x is b for x in MATS): MATS.append(b)
        LISSE[i] = next(k for k, x in enumerate(MATS) if x is b)
if (LISSE != np.arange(len(LISSE))).any(): print("grains fins fondus dans leur planche des le niveau 1 :", sorted(MATS[i].name for i in np.nonzero(LISSE != np.arange(len(LISSE)))[0]))

NIVEAUX = {}
for q in range(5):
    g.M = LISSE[M0] if q else M0; FU = fusion(q); DEST = destinations(q); COUCHES = {m: niveau(m, q) for m in DC.MODELES}
    if q in (1, 2, 3): arbre(q, [COUCHES[m][0] for m in DC.MODELES]); [COUCHES[m].extend([etiquettes(m, q), relief(m, q)] + films(m, q)) for m in DC.MODELES]
    for m in DC.MODELES:
        coll, R = E.modele(m, q); V = {None: R}; RIG = {}; L = [c for c in COUCHES[m] if c]
        for n, d in AF.NOEUDS.items():                                            # noeuds articules de ce modele : au repos, axes de l'avion, origine sur l'axe de rotation
            if FU[n] != n or DC.PAR_COMMANDE[d["cle"]] != m: continue
            p = d["parent"]
            while p is not None and FU[p] != p: p = AF.NOEUDS[p]["parent"]
            assert p in V, ("pere dans un autre modele", n, p); V[n] = E.vide(n, coll, V[p], TR(ORI(n)), .06); op = ORI(p)
            E.anime(V[n], AF.ANIMS[d["cle"]][0], [(i, TR(op).inverted() @ vers_blender(AF.relatif(d["groupe"], **{d["cle"]: v})) @ TR(d["origine"])) for i, v in cles(d["cle"])])
        voulus = {DEST[k] for c in L for k in np.unique(c["Q"])}
        for nom, n in sorted(voulus, key=lambda x: (x[1] or "", x[0])):
            c_ = [k for k, x in enumerate(DEST) if x == (nom, n)]; part = [dict(c, T=c["T"][w], M=c["M"][w]) for c in L for w in [np.isin(c["Q"], c_)] if w.any()]; poids = None
            if n == "GPU_CABLE": par = E.vide("GPU_CABLE", coll, R, None, .1)
            elif n and n.startswith("CABLE_") and n not in V: par, poids = cable(n[6:], coll, V, FU)
            else: par = V[n]
            o = pose(nom, coll, par, part)
            if o and poids:
                w = poids(lis(o.data.vertices, "co", 3))
                for k, z in (("A", 1 - w), ("B", w)):
                    G = o.vertex_groups.new(name="%s_%s" % (n[6:], k))
                    for j, x in enumerate(z): G.add([j], float(x), "REPLACE")
                mo = o.modifiers.new("Squelette", "ARMATURE"); mo.object = par
        for F0 in FEUX:                                                           # reperes des feux, a tous les niveaux [D] : axe Z du noeud (glTF) dans le sens du faisceau
            if F0["modele"] != m: continue
            d = np.array(F0["dir"], float); d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d) if abs(d[1]) < .95 else np.array([1.0, 0, 0]); x = x / np.linalg.norm(x); pc = F0.get("piece"); n = AF.PORTEUR.get(SRC[pc]["os"]) if pc in SRC else None; n = FU.get(n, n); E.vide("LUM_" + F0["nom"], coll, V.get(n, R), repos(F0["p"], x, np.cross(d, x)), .06)
        NIVEAUX[m, q] = (sum(len(c["T"]) for c in L), sum(len(c["P"]) for c in L), len({int(x) for c in L for x in np.unique(c["M"])})); E.total(); print("   %s LOD%d : %d triangles, %d sommets prevus, %d matieres" % ((m, q) + NIVEAUX[m, q]), flush=True)
import shutil; shutil.rmtree(TMP, ignore_errors=True)
from squelette import courbes
for a in E.ACT.values():
    for c in courbes(a):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
import comportements, comportements_fus as CF
IDS = set(E.IDS.values()); comportements.MODELES.update(CF.textes(IDS, set(E.ACT))); print("zones de clic absentes du modele :", [x for _, a, z, *_ in CF.OUVRANTS for x in z if x not in IDS and x not in CF.APRES_EXPORT] + [x for x in (CF.ZONE_GPU, CF.ZONE_OXY, CF.ZONE_PRISE) if x not in IDS])
LUEUR = [n for n in SRC if SRC[n]["atlas"] == "L"]                                # pieces lumineuses : chaque feu nomme celle qui s'allume avec lui
f = os.path.join(PROJET, "feux.json")
if os.path.exists(f): json.dump(FEUX, open(f, "w", encoding="utf-8"))
for F0 in FEUX:
    d = {n: float(np.linalg.norm(co[n] - np.array(F0["p"]), axis=1).min()) for n in LUEUR}; n = min(d, key=d.get) if d else None; F0["maille"] = F0["piece"] if F0.get("piece") in LUEUR else n if n and d[n] < 6 else None
json.dump(dict(noeuds={n: d["cle"] for n, d in AF.NOEUDS.items()}, feux=FEUX, cable=bool(CABLE_SOL), animations=sorted(E.ACT), modeles={n: DC.PAR_COMMANDE[d["cle"]] for n, d in AF.NOEUDS.items()}), open(os.path.join(PROJET, "fuselage.json"), "w"), indent=1)
# l'exportateur officiel reecrit toute fiche <image>.png.xml qui differe de la sienne : il efface les reglages de qualite des peintures et des grains fins. Les fiches deja la sont remises telles quelles, sur place (elles sont partagees par liens entre les dossiers d'essai)
FICHES = {p: open(p, "rb").read() for p in {os.path.normpath(bpy.path.abspath(i.filepath)) + ".xml" for i in bpy.data.images if i.filepath} if os.path.exists(p)}
E.termine({m: (70, 30, 11, 3.5, 0) for m in DC.MODELES}, "TBM960_FUSELAGE_EXPORT.blend", max(n for _, n in AF.ANIMS.values())); MODEL = os.path.join(PROJET, "model"); remises = []
for p, b in FICHES.items():
    with open(p, "r+b") as h:
        if h.read() != b: h.seek(0); h.write(b); h.truncate(); remises.append(os.path.basename(p)[:-8])
print("fiches de texture : %d gardees, %d remises apres l'exportateur %s" % (len(FICHES), len(remises), sorted(remises)))
for m in DC.MODELES:                                                              # identifiant fixe de chaque modele, puis seuils au plancher tire du nombre de sommets
    p = os.path.join(MODEL, m + ".xml"); t = open(p, encoding="utf-8").read(); t = re.sub(r'(<ModelInfo\b[^>]*\bguid=")[^"]*"', lambda x: x.group(1) + DC.GUID[m] + '"', t, count=1); assert DC.GUID[m] in t, p; open(p, "w", encoding="utf-8", newline="\n").write(t)
for l in SE.tout(MODEL): print(l)
