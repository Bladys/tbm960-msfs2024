# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du fuselage pour MSFS 2024, avec l'exporteur officiel du SDK.
blender --background --python exporter_fus.py -- <dossier du projet> [dossier de cache] [tout]

Modele TBM960_FUSELAGE, meme origine que l'helice. Une animation par ouvrant (articulation_fus.ANIMS) : image 0 = ferme ; gouvernes : 0 = butee basse, 50 = neutre, 100 = butee haute.
Chaque vitre et chaque feu est un noeud a part. Les cables qui s'allongent sont des peaux a deux os, sans changement d'echelle : le simulateur n'en lit pas.
GPU_CABLE (cable et prise du groupe de parc) est un noeud a part, cache par les comportements tant que le groupe n'est pas la."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import msfs, articulation_fus as AF, exportation as X, niveaux as NV, jeux_fus as JF
from exportation import *

ARGS = sys.argv[sys.argv.index("--") + 1:]; PROJET = ARGS[0]; CACHE = ARGS[1] if len(ARGS) > 1 else None
SOL = (("GPU_CABLE",),)                                                          # debuts de nom des pieces du groupe de parc
E = Export(PROJET, "TBM960_FUSELAGE.blend", {l: j["cote"] for l, j in JF.JEUX.items()}, CACHE, sans={2: ("ETIQUETTE",)}); E.SC.frame_set(0); SRC = E.SRC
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
PRISE = [n for n in SRC if n == "GPU_PRISE"]                                     # prise de parc : maillage a part, zone de clic qui appelle le groupe de parc
RETIRE = ("KARMAN_CARENAGE_FERMETURE_",) if os.environ.get("SANS_AILES") == "1" else ("KARMAN_CARENAGE_NERVURE_", "KARMAN_CARENAGE_RAIDISSEURS_")      # sans ailes : grande nervure verte ; avec les ailes : petite paroi peinte derriere le longeron
LOTS = {n: [x for x in L if x not in PRISE and not x.startswith(RETIRE or ("\0",))] for n, L in LOTS.items()}
f = os.path.join(PROJET, "feux.json"); FEUX = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
co = {n: (lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3]) / IN ** 2 for n, o in SRC.items()}      # positions dans H, en pouces
PEAU = dict(part2=.14, part3=.045, part4=.045, petit4=12.0, surface4=60.0, coutures="2")      # la peau reste fermee, meme de loin : sous 4 %, elle se troue
FOND = ("CABINE_PAROIS_POSTE", "CABINE_PLAFOND", "CABINE_MUR_BAS_", "CABINE_GARNI_HAUT_", "CABINE_CASQUETTE", "CABINE_SOUTE_PAROI", "CABINE_SOUTE_CLOISON", "PC_GARNI_", "PP_GARNITURE_")
REGLAGES = ((("QUEUE_DIRECTION_GOUVERNE",), dict(PEAU, coutures="12")), (("QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_DROITE"), dict(PEAU, coutures="12")),
            (("QUEUE_BOUDIN_",), dict(part2=.20, part3=.20, part4=.20)),          # degivreurs noirs : trop alleges, ils passaient sous la peau de la derive
            (("ISSUE_CADRE",), dict(part2=.20, part3=.16, petit3=0.0, surface3=0.0, niv=4)),      # cadre interieur de l'issue : trop allege, il traversait la tole
            (("PEAU_FEUILLURE",), dict(niv=2)),                                   # levre noire sous le capot : fente de 3 mm, invisible a 23 m
            (("CABLE_CAB_",), dict(petit1=0.0, surface1=0.0)),
            (("IMMAT_",), dict(niv=4, part3=.10)),                                # immatriculation : encore lisible a 90 m
            (("SOUTE_PORTE_PEAU",), dict(PEAU, part3=.16)),                       # traversee par une bande oblique
            (("PEAU_AV_",), dict(PEAU, part3=.10, part4=.06)),                    # flancs du nez : les bandes de peinture obliques se cassaient en zigzag ; plus allegees, une fente s'ouvrait au milieu du toit
            (("QUEUE_JOINTS", "QUEUE_CHARNIERES", "QUEUE_GUIGNOL_", "QUEUE_DETECTEUR_GIVRE", "QUEUE_ANTENNES_NAV"), dict(PEAU, niv=4, petit1=0.0, petit2=0.0, petit3=0.0, surface1=0.0, surface2=0.0, surface3=0.0)),      # petites pieces posees sur la tole : moins d'un pixel au dernier niveau
            (("KARMAN_FERRURE_",), dict(PEAU, niv=4)),
            (("QUEUE_OUIES",), dict(PEAU, part4=.015)),
            (("KARMAN_CARENAGE_AV", "KARMAN_CARENAGE_AR"), dict(PEAU, part3=.12, part4=.08)),      # son bord du haut se redressait : une fente sur le ciel au-dessus de l'emplanture
            (("VITRE_PB_CADRE_INT", "VITRE_DROITE_CADRE_INT", "VITRE_PILOTE_CADRE_INT"), dict(part3=.05, part4=.05)),      # encadrements clairs du poste : trop alleges, une pointe barrait la glace
            (("EQ_GRILLE_FOND", "EQ_GRILLE_CAISSON"), {}),
            (("CABINE_PAROIS_POSTE", "CABINE_PYLONE", "CABINE_DISJONCTEURS", "CABINE_EXTINCTEUR"), dict(part3=.12, part4=.05, petit3=2.6, surface3=5.0)),      # bas du poste, vu par la porte pilote ouverte : comme au deuxieme niveau
            (FOND, dict(part3=.08, part4=.05, petit3=8.0, surface3=30.0)),        # garnitures vues par les glaces et par les portes ouvertes : trop allegees, on voyait le ciel a travers l'avion
            (("CABINE_ARMOIRES",), dict(petit3=8.0, surface3=30.0)),
            (("VITRE_HUBLOT_F", "VITRE_HUBLOT_R", "VITRE_DROITE", "VITRE_PILOTE"), dict(part4=.05)),      # au dernier niveau, il ne restait d'un hublot qu'un triangle
            (("PEAU_", "PC_TOLE", "PP_PEAU", "SOUTE_PORTE_PEAU", "ISSUE_PEAU", "QUEUE_", "KARMAN_"), PEAU),
            (("PC_SEUIL", "PC_CONTREMARCHE", "PC_HABILLAGE_"), dict(petit3=0.0, surface3=0.0, part3=.10)),      # seuil et montants de la porte
            (("PC_", "PP_CAISSON", "ISSUE_REBORD"), dict(petit3=5.0, surface3=25.0, part3=.016)))      # portes ouvertes, au troisieme niveau : la porte de cabine relevee etait en lambeaux
BOUCHONS = dict(EQ_TRAPPE_ELT=24, EQ_GRILLE=60, EQ_GRILLE_FOND=16, GPU_TRAPPE_PEAU=24, ISSUE_CACHE=24, CARB_PORTE=12, PC_CUVETTE=24, PP_POIGNEE_BOITE=16, PP_LEVIER_EXT=16, VITRE_PB_COUVRE_JOINT=200)      # petites pieces qui ferment un trou de la tole -> triangles gardes aux niveaux 3 et 4 : trop petites pour les reglages communs, elles laissaient voir le ciel
for n, o in SRC.items():
    for k, v in next((d for debuts, d in REGLAGES if n.startswith(debuts)), {}).items(): o[k] = v
for n in [x for x in BOUCHONS if x in SRC]:
    for q in (3, 4): SRC[n]["petit%d" % q] = SRC[n]["surface%d" % q] = 0.0


def diag(L):
    if not L: return 0.0
    P = np.vstack([co[n] for n in L]); return float(np.linalg.norm(P.max(0) - P.min(0)))


# ------------------------------------------------------------------ faces cachees : vues depuis l'exterieur, la cabine et les ouvertures, tout ferme puis tout ouvert
def points_de_vue():
    """[(matrices des groupes, points)] : autour de l'avion, dans la cabine, dans l'embrasure de chaque ouvrant."""
    n = 220; i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; c = 1 - 2 * i / n; s = np.sqrt(1 - c * c); Q = np.stack([s * np.cos(ph), c, s * np.sin(ph)], 1); loin = np.array([0, 6.0, -215.0]) + Q * np.array([150.0, 130.0, 260.0]); pres = np.vstack([np.stack([Q[::3, 0] * 62, 4 + Q[::3, 1] * 55, np.full(len(Q[::3]), a) + Q[::3, 2] * 20], 1) for a in (-90, -135, -180, -220, -270, -330, -385)])
    dedans = np.array([(x, y, a) for a in (-118, -135, -160, -185, -205, -220, -240, -262) for x in (-13, 0, 13) for y in (4, 16, 27)], float); porte = np.array([(x, y, a) for x in (15.0, 24.0, 32.0, 44.0) for y in (-12.0, 4.0, 20.0, 30.0) for a in (-201.0, -211.0, -222.0, -234.0)] + [(x, y, a) for x in (17.0, 27.0, 38.0) for y in (-6.0, 6.0, 20.0) for a in (-117.0, -127.0, -138.0)] + [(x, y, a) for x in (6.0, 16.0, 30.0) for y in (-4.0, 4.0) for a in (-79.0, -85.0, -91.0)], float)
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
    if not E.VIS:
        E.VIS = vues([n for n in SRC if n not in CABLE_SOL])
        if NV.PART: os.makedirs(CACHE, exist_ok=True); np.savez_compressed(fc[:-4] + "_%d.npz" % NV.PART[0], signature=sign, **E.VIS); print("PART", NV.PART, flush=True); os._exit(0)
        if fc: os.makedirs(CACHE, exist_ok=True); np.savez_compressed(fc, signature=sign, **E.VIS)
    for n, o in SRC.items():
        E.VIS.setdefault(n, np.ones(len(o.data.polygons), bool))
        if o["atlas"] in JF.ENTIERES: E.VIS[n] = np.ones(len(o.data.polygons), bool)
    print("faces jamais vues : %d sur %d, %.0f s" % (sum((~v).sum() for v in E.VIS.values()), sum(len(v) for v in E.VIS.values()), time.time() - T0), flush=True)


E.entier = True                                                                  # niveau 0 complet : la camera se promene dans la cabine ; les faces cachees sont retirees a partir du niveau 1 (14 m)
if "tout" not in ARGS: visibilite()                                              # "tout" : essai rapide, aucune face retiree
else: E.VIS = {n: np.ones(len(o.data.polygons), bool) for n, o in SRC.items()}

# lampes : une matiere par sorte de feu, avec sa vraie luminance en candelas par metre carre [D] page Exterior Lights ; feu arriere : bloc central = position, les deux rangees = eclats [E]
LAMPES = {"CABINE_PLAFONNIERS": ("TBM960_LAMPE_CABINE", 4000.0), "SOUTE_ECLAIRAGE": ("TBM960_LAMPE_COFFRE", 6000.0), "PP_PHARE_DIODES": ("TBM960_FEU_GIVRE", 60000.0), "QUEUE_FEU_DIODES": ("TBM960_FEU_ARRIERE", 20000.0), "QUEUE_FEU_ECLATS": ("TBM960_FEU_ECLATS", 150000.0)}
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

NIV = dict(seuils=(70, 30, 11, 3.5, 0), petit=(0, .7, 2.6, 9, 26), surface=(0, .35, 5, 60, 500), arete=(0, 3.0, 7.0, 14, 30), mini=(1, .195, .040, .009, .0025))
NIV_FEU = dict(petit=(0, 0, 0, 0, 0), surface=(0, 0, 0, 0, 0), arete=(0, .3, .6, 1.2, 2.5), mini=(1, .5, .25, .10, .05))      # verres et diodes : gardes a tous les niveaux, un feu doit s'allumer de loin [D]
NIV_CAB = dict(NIV, petit=(0, .7, 2.6, 22, 30), surface=(0, .35, 5, 200, 700), mini=(1, .20, .040, .010, .010))      # amenagement de la cabine : a 100 m, seulement ce qui assombrit les vitres ; les parois ont leurs reglages (FOND) : portes ouvertes, elles cachent le ciel
NIV_VIT = dict(NIV, petit=(0, .7, 2.6, 6, 8), surface=(0, .35, 5, 25, 40), mini=(1, .20, .040, .02, .01))      # vitres : presentes a tous les niveaux
FOND = {2: 4.0, 3: 16.0}                                                          # noeud mobile plus petit que cela (pouces) : fondu dans son pere a ce niveau


def fusion(q):
    """noeud -> noeud qui porte ses pieces au niveau q."""
    if q < 2: return {n: n for n in AF.NOEUDS}
    F_ = {}
    for n in AF.NOEUDS:                                                          # l'ordre de NOEUDS met toujours le pere avant le fils
        p = AF.NOEUDS[n]["parent"]; p = F_.get(p, p); gouv = AF.NOEUDS[n]["cle"] in ("direction", "profondeur"); F_[n] = n if (q < 4 and diag(LOTS[n]) > FOND[q]) or any(AF.NOEUDS[m]["parent"] == n and q < 4 and diag(LOTS[m]) > FOND[q] for m in AF.NOEUDS) else p
    return F_


def cles(c): return [(i, AF.valeur(c, i)) for i in AF.images(c)]


RECALE = ("PEAU_", "PC_TOLE", "PP_PEAU", "SOUTE_PORTE_PEAU", "ISSUE_PEAU", "QUEUE_", "KARMAN_")      # toles peintes : l'image est relue sur la vraie tole en chaque sommet allege ; les bandes se cassaient au raccord des deux peintures


def morceau(nom, q, niv, faire=E.morceau):
    """Une piece au niveau q ; la reparation de l'image connait sa piece d'origine."""
    for m in E.MASQUE.values(): m.piece, m.recale = SRC[nom], nom.startswith(RECALE) or nom in BOUCHONS
    if nom == "EQ_GRILLE_FOND" and q > 2: E.VIS[nom] = np.ones(len(SRC[nom].data.polygons), bool)      # sans la grille, tout le fond se voit
    if nom in BOUCHONS and q > 2: SRC[nom]["part%d" % q] = min(1.0, BOUCHONS[nom] / max(1, int(E.VIS[nom].sum())))
    NV.ANGLE = (42, 42, 42, 60, 80)[q]                                            # de loin, seules les aretes tres vives restent nettes : jusqu'a un quart de sommets en moins
    return faire(nom, q, niv)


E.morceau = morceau


for q in range(5):
    coll, R = E.modele("TBM960_FUSELAGE", q); FU = fusion(q); V = {None: R}
    def repos_noeud(n):
        """matrice Blender du noeud n au repos : axes de l'avion, origine sur son axe de rotation."""
        return TR(ORI(n))
    for n, d in AF.NOEUDS.items():
        if FU[n] != n: continue
        p = d["parent"]
        while p is not None and FU[p] != p: p = AF.NOEUDS[p]["parent"]
        V[n] = E.vide(n, coll, V[p], repos_noeud(n), .06); op = ORI(p)
        E.anime(V[n], AF.ANIMS[d["cle"]][0], [(i, TR(op).inverted() @ vers_blender(AF.relatif(d["groupe"], **{d["cle"]: v})) @ TR(d["origine"])) for i, v in cles(d["cle"])])
    porte = {n: [] for n in V}
    for n, L in LOTS.items(): porte[FU[n] if n else None] += L
    for n, L in porte.items():
        nom = n or "FUSELAGE"; vit = [x for x in L if SRC[x]["atlas"] == "V"]; feux = [x for x in L if SRC[x]["atlas"] == "L"]; cab = [x for x in L if n is None and (SRC[x]["atlas"] in "CSM" or SRC[x].get("dedans"))]; imm = [x for x in L if SRC[x]["atlas"] in "IJ"]; E.groupe([x for x in L if x not in vit + feux + cab + imm], nom + "_MESH", coll, V[n], q, NIV)
        if cab: E.groupe(cab, "CABINE_MESH", coll, V[n], q, NIV_CAB)
        if q < 2:
            for x in vit: E.groupe([x], x if x != nom else x + "_MESH", coll, V[n], q, NIV_VIT)
        elif vit: E.groupe(vit, nom + "_VITRES", coll, V[n], q, NIV_VIT)
        for x in feux: E.groupe([x], x, coll, V[n], q, NIV_FEU)
        for x in (imm if q < 4 else ()):                                              # l'image de l'immatriculation couvre exactement le carre 0-1, ou la part ecrite dans o["cadre"] : les sommets deplaces par l'allegement y sont ramenes
            o = E.groupe([x], x, coll, V[n], q, NIV)
            if o:
                if q == 3: c_, n_ = lis(o.data.vertices, "co", 3), lis(o.data.vertices, "normal", 3); o.data.vertices.foreach_set("co", (c_ + n_ * .5 * IN).ravel())      # peau tres allegee : le film s'en ecarte
                u = o.data.uv_layers[0].data; a = np.empty(2 * len(u), np.float32); u.foreach_get("uv", a); a = a.reshape(-1, 2); b = (a - a.min(0)) / (a.max(0) - a.min(0)); k_ = np.array(list(SRC[x].get("cadre", (0, 0, 1, 1))), np.float32); b = (k_[:2] + b * (k_[2:] - k_[:2])).astype(np.float32); u.foreach_set("uv", b.ravel()); o.data.update()
    if PRISE and q < 3: E.groupe(PRISE, "PRISE_DE_PARC_MESH", coll, R, q, NIV)
    if CABLE_SOL and q < 3: E.groupe(CABLE_SOL, "GPU_CABLE_MESH", coll, E.vide("GPU_CABLE", coll, R, None, .1), q, NIV)
    for g, d in AF.ETIRES.items():                                                # cables : peau a deux os
        L = GR.get(g, [])
        if not L or q > 1: continue
        P = np.vstack([co[n] for n in L]); u = AF.axe_etire(g); c = P.mean(0); s = (P - c) @ u; pA, pB = c + s.min() * u, c + s.max() * u; long_ = float(s.max() - s.min()); pere = d["parent"]
        while pere is not None and FU[pere] != pere: pere = AF.NOEUDS[pere]["parent"]
        nom = "CABLE_" + g; arm = bpy.data.armatures.new(nom + E.SUF); rig = bpy.data.objects.new(nom + E.SUF, arm); coll.objects.link(rig); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
        for k, p in (("A", pA), ("B", pB)): b = arm.edit_bones.new("%s_%s" % (g, k)); b.head = OB(p); b.tail = OB(p + 1.0 * u)
        bpy.ops.object.mode_set(mode="OBJECT"); rig.parent = V[pere]; rig.matrix_parent_inverse = Matrix(); W = TR(ORI(pere)).inverted(); rig.location = W.translation; E.IDS[rig.name] = nom; E.REPOS[rig.name] = Matrix(); E.REPOS_LOCAL[E.SUF, nom] = W
        act = AF.ANIMS[d["cle"]][0]; a = E.ACT.get(act) or bpy.data.actions.new(act + "_X"); E.ACT[act] = a; rig.animation_data_create(); rig.animation_data.action = a
        for i, v in cles(d["cle"]):
            for k, B in zip("AB", AF.bouts(g, v, pA, pB)):
                pb = rig.pose.bones["%s_%s" % (g, k)]; pb.rotation_mode = "QUATERNION"; Rm = pb.bone.matrix_local; M = Rm.inverted() @ vers_blender(B) @ Rm; pb.location, pb.rotation_quaternion = M.translation, M.to_quaternion(); pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
        o = E.groupe(L, nom + "_MESH", coll, rig, q, NIV)
        if o:
            w = np.clip((lis(o.data.vertices, "co", 3) @ np.array(A_)[:3, :3] / IN ** 2 - pA) @ u / long_, 0, 1)
            for k, z in (("A", 1 - w), ("B", w)):
                G = o.vertex_groups.new(name="%s_%s" % (g, k))
                for j, x in enumerate(z): G.add([j], float(x), "REPLACE")
            m = o.modifiers.new("Squelette", "ARMATURE"); m.object = rig
    if True:                                                                      # reperes des feux, a tous les niveaux [D] : axe Z du noeud (glTF) dans le sens du faisceau
        for F0 in FEUX:
            d = np.array(F0["dir"], float); d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d) if abs(d[1]) < .95 else np.array([1.0, 0, 0]); x = x / np.linalg.norm(x); pc = F0.get("piece"); n = AF.PORTEUR.get(SRC[pc]["os"]) if pc in SRC else None; n = FU.get(n, n); E.vide("LUM_" + F0["nom"], coll, V.get(n, R), repos(F0["p"], x, np.cross(d, x)), .06)
    E.total()
from squelette import courbes
for a in E.ACT.values():
    for c in courbes(a):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
import comportements, comportements_fus as CF
comportements.MODELES["TBM960_FUSELAGE"] = CF.texte({v for k, v in E.IDS.items()}, set(E.ACT)); absents = [x for _, a, z, *_ in CF.OUVRANTS for x in z if x not in E.IDS.values()] + [x for x in (CF.ZONE_GPU, CF.ZONE_OXY, CF.ZONE_PRISE) if x not in E.IDS.values()]; print("zones de clic absentes du modele :", absents)
LUEUR = [n for n in SRC if SRC[n]["atlas"] == "L"]                                # pieces lumineuses : chaque feu nomme celle qui s'allume avec lui
for F0 in FEUX:
    d = {n: float(np.linalg.norm(co[n] - np.array(F0["p"]), axis=1).min()) for n in LUEUR}; n = min(d, key=d.get) if d else None; F0["maille"] = F0["piece"] if F0.get("piece") in LUEUR else n if n and d[n] < 6 else None
json.dump(dict(noeuds={n: d["cle"] for n, d in AF.NOEUDS.items()}, feux=FEUX, cable=bool(CABLE_SOL), animations=sorted(E.ACT)), open(os.path.join(PROJET, "fuselage.json"), "w"), indent=1)
E.termine({"TBM960_FUSELAGE": NIV["seuils"]}, "TBM960_FUSELAGE_EXPORT.blend", max(n for _, n in AF.ANIMS.values()))
# seuils : jamais sous le plancher que le simulateur tire du nombre de sommets (page LOD Selection System) ; il changerait de niveau plus tot que prevu
import re
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float); px = os.path.join(PROJET, "model", "TBM960_FUSELAGE.xml"); tx = open(px, encoding="utf-8").read(); S_ = []
for a, b in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', tx):
    g = json.load(open(os.path.join(PROJET, "model", b), encoding="utf-8")); n = sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g["meshes"] for p in m["primitives"]); S_.append((b, float(a), float(np.interp(n, COURBE[:, 0], COURBE[:, 1])), n))
for i, (b, a, w, n) in enumerate(S_):
    v = a if i == len(S_) - 1 else max(a, float(np.ceil(w * 10.2) / 10)); tx = re.sub(r'minSize="[\d.]+" ModelFile="%s"' % re.escape(b), 'minSize="%g" ModelFile="%s"' % (v, b), tx); print("seuil %-28s %7d sommets, plancher %.1f %%, demande %g, ecrit %g" % (b, n, w, a, v))
open(px, "w", encoding="utf-8").write(tx)
