# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du moteur et du capot pour MSFS 2024, avec l'exporteur officiel du SDK. Les niveaux sont calcules d'un bloc par niveaux_moteur.py : cibles et reglages dans NIVEAUX_M et NIVEAUX_K.
blender --background --python exporter_moteur.py -- <dossier du projet> [dossier de cache]

Deux modeles, a la meme origine que l'helice (centre du plan de calage) :
  TBM960_MOTEUR : COMPARTIMENT_MOTEUR (moteur et entourage, masquable portes fermees), MOTEUR_OUVERTURES (ce qui se voit par la prise d'air et les
                  echappements), MOTEUR_PUITS (ce qui se voit du compartiment par le puits de train), ARBRE_HELICE (tourne avec l'helice), BOUCHON_HUILE
                  (anime, avec point d'attache de la jauge)
  TBM960_CAPOT  : CAPOT_FIXE, AMORCE_FUSELAGE (sans le fuselage seulement), PORTE_G et PORTE_D animees, chacune avec son tirant
Un maillage ne depasse jamais 65 000 sommets exportes : au-dela, les pieces suivantes vont dans un second maillage, CAPOT_FIXE_2 par exemple."""
import sys, os, re, math, json, time, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix
from signes import signes_continus
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import msfs, articulations as AR, atlas as AT, pieces_capot as PC, coque_lointaine as CL, faces_moteur as FM, niveaux_moteur as NM, sommets as SO
from niveaux import lis, tris, uvs, composantes
from niveaux_moteur import IN
from cotes import calage_blender

ARGS = sys.argv[sys.argv.index("--") + 1:]; PROJET = ARGS[0]; CACHE = ARGS[1] if len(ARGS) > 1 else None; T0 = time.time()
msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend"))
SC = bpy.context.scene; SC.render.fps, SC.render.fps_base = 30, 1.0; SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH"}; ART = AR.liste(SC["portes"]); PPI_PEAU = SC["peau_ppi"]

# ------------------------------------------------------------------ repartition des pieces par noeud
OUVERTURES = [n for n in FM.OUVERTURES if n in SRC]
NOEUDS = dict(
    MOTEUR_AVANT="NEZ_REDUCTEUR CARTER_REDUCTEUR BOULONS_BRIDE_A COUVERCLES_LATERAUX BRIDES_REDUCTEUR BRIDE_ARRIERE CAPTEURS_BETA REGULATEUR_HELICE CAPTEUR_COUPLE BALAIS_DEGIVRAGE DETECTEUR_LIMAILLE FERRURES_CONDUIT BRIDE_C".split(),
    MOTEUR_GENERATEUR="CARTER_GAZ INJECTEURS RAMPES_CARBURANT ALLUMEURS CLOISON_MOTEUR_1 CLOISON_MOTEUR_2 CLOISON_MOTEUR_3 ANNEAU_FIXATION VIS_ANNEAU".split(),
    MOTEUR_ARRIERE="CARTER_COMPRESSEUR PRISE_P3 VANNE_DECHARGE JOINT_ENTREE_AV JOINT_ENTREE_AR ENTREE_AIR RESERVOIR_HUILE VOYANT_HUILE PLATINES_DROITES GOULOTTE_HUILE BOITIER_ACCESSOIRES REGULATEUR_CARBURANT ECHANGEUR_HUILE POMPE_RECUPERATION RACCORDS_SUPERIEURS BOITIER_ALLUMAGE".split(),
    MOTEUR_FAISCEAUX="TUBES_HUILE TUBES_DROITE FAISCEAUX COLLIERS CONNECTEURS".split(),
    ENTOURAGE_STRUCTURE="BATI_MOTEUR SILENTBLOCS RUBANS_BATI PLENUM PLENUM_RACCORD CLOISON_PAREFEU POUTRE_CENTRALE FERRURES_VERTES CAISSON_ISOLE CAISSON_FERRURES".split(),
    ENTOURAGE_EQUIPEMENTS="TUBES_PRELEVEMENT COLLIERS_PRELEVEMENT VANNES_PRELEVEMENT ALTERNATEUR_SECOURS COMPRESSEUR_CLIM BRAS_TENDEUR DEMARREUR_GENERATEUR COURROIES BOITIERS_DIVERS VANNE_CLOISON RADIATEUR_HUILE CONDENSEUR_CLIM VERIN_SEPARATEUR".split(),
    ENTOURAGE_GAINES="GAINES_ANTIFEU GAINES_ANNELEES TRESSES COLLIERS_DURITES FAISCEAUX_CLOISON DEGIVRAGE_LEVRE".split(), TAMIS_ENTREE=["GRILLE_ENTREE"])
CAPOT = [n for n, o in SRC.items() if o["groupe"] == "CAPOT"]; AMORCE = [n for n in CAPOT if "VIROLE_AR" in n]; FIXE = [n for n in CAPOT if SRC[n]["os"] == "FIXE" and n not in AMORCE]
PLUS = [n for n in ART if n[:-2] not in ("PORTE", "TIRANT", "TIGE")]; print("autres pieces mobiles du capot :", PLUS)
AVEC_FUS = os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend")) or os.environ.get("AVION_COMPLET") == "1"      # avion complet : la peau du fuselage remplace l'amorce, a tous les niveaux
# une piece ajoutee par un auteur va dans le noeud qu'elle demande (propriete "noeud"), sinon dans celui des equipements ; une piece retiree disparait de la liste
for n in sorted(set(SRC) - set(sum(NOEUDS.values(), []) + OUVERTURES + CAPOT + ["ARBRE_HELICE", "BOUCHON_HUILE"])):
    k = SRC[n].get("noeud", "ENTOURAGE_EQUIPEMENTS" if SRC[n]["groupe"] == "ENTOURAGE" else "MOTEUR_ARRIERE"); NOEUDS[k].append(n); print("piece nouvelle : %s, dans le noeud %s" % (n, k))
perdues = [n for n in sum(NOEUDS.values(), []) + ["ARBRE_HELICE", "BOUCHON_HUILE"] if n not in SRC]; NOEUDS = {k: [n for n in l if n in SRC] for k, l in NOEUDS.items()}; print("pieces qui n'existent plus :", perdues)

# niveaux. seuils : hauteur a l'ecran en %, ceux de la 0.7.0. Le niveau 0 est regarde a 50 cm ; ensuite un pixel d'un ecran 4K vaut environ 0,6, 1,5, 2,8 puis 7,8 mm sur le moteur au moment ou chaque niveau s'affiche.
# degre : decide des noeuds et des pieces gardees ; part : triangles, en part du niveau 0 ; puits : triangles de la copie vue par le puits de train ; petit : morceaux retires en dessous de cette taille, en pouces ;
# doux : aretes de moins de tant de degres, pres d'une facette plus etroite que tant de metres, fondues (un sommet au lieu de deux) ; au niveau 0 c'est deja fait a la construction. poids : bords libres et coutures de l'image ; libre=1 : deux surfaces peuvent se fondre
# gonfle : le dessus des couches minces (bague, bande, etiquette) s'ecarte de tant de pouces de ce qu'il couvre, qui percerait une fois allege
SEUILS = dict(MOTEUR=(160, 70, 36, 13, 3.5, 0), CAPOT=(47.6, 18, 7, 2, 0)); PLEIN_M, PLEIN_P, PLEIN_K = [int(x) for x in os.environ.get("PLEIN", "190000,15000,85000").split(",")]
NIVEAUX_M = (dict(degre=0, part=1.0, puits=PLEIN_P, petit=0, gonfle=0, ecart=.30, poids=dict(couture=.2, bord=2)), dict(degre=1, part=.470, puits=.47 * PLEIN_P, petit=.13, gonfle=.012, doux=(55, .012), poids=dict(couture=.1, bord=1, libre=1)), dict(degre=1, part=.180, puits=.23 * PLEIN_P, petit=.34, gonfle=.030, doux=(62, .02), poids=dict(couture=.1, bord=1, libre=1)),
             dict(degre=2, part=.048, puits=.08 * PLEIN_P, petit=.9, gonfle=.080, doux=(75, .05), poids=dict(couture=.1, bord=1, libre=1)), dict(degre=3, part=.0205, puits=0, petit=3.2, gonfle=.10, doux=(80, .1), poids=dict(couture=.1, bord=1, libre=1)), dict(degre=4))
PLAFOND = dict(MOTEUR=(249000, 139000, 74000, 29500, 8400, 0), CAPOT=(116000, 43800, 17000, 4800, 0))      # sommets permis : le jeu refuse un seuil inferieur a sommets / 2500 (en % de l'ecran) ; au-dela, le niveau est refait avec moins de triangles
PUITS_0 = dict(degre=0, petit=.13, doux=(62, .012), poids=dict(couture=.1, bord=1, libre=1))
NIVEAUX_K = (dict(degre=0, part=1.0, petit=0, ecart=.30, poids=dict(couture=.3, bord=4)), dict(degre=1, part=.475, petit=.33, doux=(55, .012), poids=dict(couture=.1, bord=2)), dict(degre=2, part=.170, petit=.90, doux=(62, .02), poids=dict(couture=.1, bord=2)), dict(degre=3), dict(degre=4))
VISSERIE = .62                                              # en dessous de cette taille, en pouces, une piece est jugee sur toutes ses faces (couches)
NB = dict(ENTOURAGE_EQUIPEMENTS=2, ENTOURAGE_STRUCTURE=2, CAPOT_FIXE=2, MOTEUR_PUITS=3)      # maillages du niveau 0 : autant que dans la 0.7.0, pour garder les memes noms de noeuds
SANS = {1: (), 2: ("CROCHET", "DRAINS", "VIS_", "JONC", "EQUIPEMENTS_PRISE", "FERRURES_CONDUIT"), 3: ("EQUIPEMENTS_PRISE", "FERRURES", "COLLIERS", "CONNECTEURS", "FAISCEAUX", "INJECTEURS", "RAMPES", "TRESSES", "RUBANS", "BOULONS", "VIS_")}


# ------------------------------------------------------------------ faces jamais visibles : calculees a la construction (faces_moteur.py), relues ici sur chaque piece
VIS = {}
for n, o in SRC.items():
    VIS[n] = FM.lit(o, "vue") > 0 if n != "GRILLE_ENTREE" else np.ones(len(o.data.polygons), bool)
    if o["groupe"] != "CAPOT" and n not in OUVERTURES + ["GRILLE_ENTREE", "ARBRE_HELICE", "BOUCHON_HUILE"]:
        VIS["puits:" + n] = FM.lit(o, "puits") > 0
for g in ("MOTEUR", "ENTOURAGE", "CAPOT"):
    q = [VIS[n] for n, o in SRC.items() if o["groupe"] == g]; print("faces cachees retirees, %-10s : %d sur %d" % (g, sum((~x).sum() for x in q), sum(len(x) for x in q)))
print("visibilite : %.0f s" % (time.time() - T0), flush=True)


G = NM.Pieces(SRC); G.dossier = os.path.join(PROJET, "tmp_niveaux"); os.makedirs(G.dossier, exist_ok=True); MASQUE = {l: NM.Ilots(G, l) for l in "MNKI"}; MATS = {o["atlas"]: o.data.materials[0] for o in SRC.values() if len(o.data.materials)}
MORCEAU = NM.RD.morceaux(G.C).astype(np.int32); AIRE = np.linalg.norm(np.cross(G.X[:, 1] - G.X[:, 0], G.X[:, 2] - G.X[:, 0]), axis=1) / 2 / IN ** 2
_X = G.X.astype(float); _v = G.a["vue"].astype(np.uint8)
for _k, _n in enumerate(G.noms):                             # pose de l'image 0 : la tige est fabriquee accrochee, puis rangee d'un quart de tour ; le bout d'arbre est couche ensuite sur l'axe incline de l'helice (3 mm), d'ou le code 2, plus tolerant
    _m = G.piece == _k; _M = FM.pose(SRC[_n], ART, 0)
    if not np.allclose(_M, np.eye(4), atol=1e-7): _X[_m] = _X[_m] @ _M[:3, :3].T + _M[:3, 3]
    if _n == "ARBRE_HELICE": _v[_m] = np.where(_v[_m] == 1, 2, _v[_m])
np.savez(os.path.join(PROJET, "pieces_export.npz"), noms=np.array(G.noms), atlas=G.atlas, mobile=np.array([FM.entiere(SRC[n]) and n != "GRILLE_ENTREE" for n in G.noms]), X=_X.astype(np.float32), U=G.U.reshape(-1, 3, 2).astype(np.float32), piece=G.piece.astype(np.int16), vue=_v, morceau=MORCEAU, etiquette=G.a["sorte"] == 1)      # ce qui doit se retrouver dans le jeu : outils/controle_moteur.py
PEAU = AT.Peau(PC); TMP = bpy.data.collections.new("TMP"); SC.collection.children.link(TMP); print("%d triangles en tableaux, cartes des ilots : %.0f s" % (len(G.piece), time.time() - T0), flush=True)


def sorte(me):
    a = np.zeros(len(me.polygons), np.int32); me.attributes["sorte"].data.foreach_get("value", a); return a


def classes_vues():
    """Classe de chaque face du compartiment, portes ouvertes, vue de trois metres : 0 jamais vue, 1 vue seulement d'en dessous (puits de train), 2 mal vue, 3 bien vue de droite, 4 bien vue de gauche. Pour MOTEUR_PUITS, portes fermees : 0 ou 2. Calcul fait a la construction (attributs vu3 et vup)."""
    v = {}; aire = {n: lis(o.data.polygons, "area", 1) / IN ** 2 for n, o in SRC.items()}
    for n, o in SRC.items():
        if o["groupe"] == "CAPOT":
            continue
        c = FM.lit(o, "vu3"); v[n] = np.where(c > 0, c + 1, FM.lit(o, "puits") > 0)
        if n in OUVERTURES + ["GRILLE_ENTREE", "ARBRE_HELICE", "BOUCHON_HUILE"]:      # vues de face ou de l'arriere, ou mobiles : tout est garde
            v[n] = np.maximum(v[n], 3)
        if "puits:" + n in VIS:
            v["puits:" + n] = FM.lit(o, "vup") > 0
    if "GAINES_ANNELEES" in v:
        v["GAINES_ANNELEES"] = np.maximum(v["GAINES_ANNELEES"], 1)                    # gaine gardee entiere : sans le capot (TBM960_MOTEUR_TOUJOURS_VISIBLE), c'etait le seul trou qui se voyait
    for n in v:                                              # une grande face peut n'etre vue que par un coin : elle est gardee, elle coute peu et evite un trou
        v[n] = np.where((v[n] == 0) & (aire[n.split(":")[-1]] >= .5), 2, v[n])
    return {n: (c > 0) * 2 if ":" in n else c for n, c in v.items()}


def couches(jeu=.12, pres=.05):
    """Morceaux minces poses a moins de jeu pouce d'une autre surface. Pour chaque sommet, de quel cote l'ecarter : le dessus s'eloigne de ce qui le porte, d'une fois pour une bague sur une gaine, de deux pour une bande posee sur cette bague ;
    le pied et tout le reste ne bougent pas. Puis, un booleen par sommet, les morceaux qu'une tole frole par-dessus, a moins de pres pouce : ils ne s'ecartent pas, ils la perceraient."""
    L = [n for n, o in SRC.items() if o["groupe"] != "CAPOT"]; V, F, K, N, n, de = [], [], [], [], 0, {}
    for nom in L:
        me = SRC[nom].data; v = lis(me.vertices, "co", 3).astype(float); f = lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]; P = v[f]; m = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); de[nom] = composantes(me) + n; V.append(v); F.append(f + n); K.append(de[nom][f[:, 0]]); N.append(m); n += len(v)
    V, F, K, N = np.vstack(V), np.vstack(F), np.concatenate(K), np.vstack(N); a = np.linalg.norm(N, axis=1); N /= np.maximum(a, 1e-30)[:, None]; G = V[F].mean(1); t = BVHTree.FromPolygons(V.tolist(), F.tolist())
    c = np.concatenate([VU[nom][lis(SRC[nom].data.loop_triangles, "polygon_index", 1, np.int32)] for nom in L]); k = np.concatenate([de[nom] for nom in L]); lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, k, V); np.maximum.at(hi, k, V)
    juge = c > np.where((np.bincount(K, a * (c > 2), n) > .1 * np.bincount(K, a * (c > 1), n)) & (np.linalg.norm(hi - lo, axis=1) > VISSERIE * IN), 2, 1)[K]; j = np.nonzero(c > 1)[0]; bas, haut = np.full((2, len(j)), -1)      # un morceau est juge sur ses faces bien vues s'il en a, une vis sur toutes
    for i, q in enumerate(j):
        m = Vector(N[q]); reste = jeu * IN; x = Vector(G[q]) - m * 2e-5
        for _ in range(4):                                   # traverse les parois du morceau lui-meme
            h = t.ray_cast(x, -m, reste)
            if h[0] is None:
                break
            if K[h[2]] != K[q] and N[h[2]] @ N[q] > .7:
                bas[i] = K[h[2]]; break
            reste -= h[3] + 2e-5; x = h[0] - m * 2e-5
            if reste <= 0:
                break
        h = t.ray_cast(Vector(G[q]) + m * 2e-5, m, pres * IN)
        if h[0] is not None and K[h[2]] != K[q]:
            haut[i] = K[h[2]]
    k, a, s = K[j], a[j], a[j] * juge[j]; part = lambda m: np.bincount(k, s * m, n) / np.maximum(np.bincount(k, s, n), 1e-30); mince = part(bas >= 0) > .5; rang = mince * (1 + (part((bas >= 0) & mince[bas]) > .5))
    b = np.nonzero(bas >= 0)[0]; u, q = np.unique(k[b].astype(np.int64) * n + bas[b], return_inverse=True); o = np.argsort(np.bincount(q, s[b])); appui = np.full(n, -1); appui[u[o] // n] = u[o] % n      # ce qui porte chaque morceau : son plus grand appui
    coince = mince & (part((haut >= 0) & ~mince[haut] & (haut != appui[k])) > .05); rang[coince] = 0
    d = np.zeros((n, 3)); np.add.at(d, F[j[b]].ravel(), np.repeat(N[j[b]] * a[b, None], 3, 0)); k = np.concatenate([de[nom] for nom in L]); d *= (rang[k] / np.maximum(np.linalg.norm(d, axis=1), 1e-30))[:, None]; o = np.cumsum([0] + [len(de[nom]) for nom in L])
    return {nom: d[i:i + len(de[nom])] for nom, i in zip(L, o)}, {nom: coince[de[nom]] for nom in L}


# ------------------------------------------------------------------ calcul des niveaux
def garde_(n, q): return not any(n.startswith(x) for x in SANS.get(min(q, 3), ())) if q else True


def couche_objet(o, lettre):
    """coque lointaine (coque_lointaine.py) en tableaux, un sommet par place, normale et image"""
    me = o.data; T = tris(me); C = lis(me.loops, "vertex_index", 1, np.int32)[T].reshape(-1, 3); n = np.zeros(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", n); N, U = n.reshape(-1, 3)[T].reshape(-1, 9), uvs(me)[T].reshape(-1, 6)
    t, i = SO.unique(C, N, U, np.zeros(len(C), int)); return dict(P=lis(me.vertices, "co", 3)[C.ravel()[i]], N=N.reshape(-1, 3)[i], U=U.reshape(-1, 2)[i], T=t, M=np.full(len(t), lettre))


def entiers(r, garde):
    """niveau 0 : petits morceaux vus (ecrou, rivet, collier) que l'allegement a effaces ou reduits de plus de 35 %. Rend la couche sans leurs restes, et le masque de leurs triangles d'origine."""
    n = MORCEAU.max() + 1; vu = garde & np.isin(VUE, (1, 2)); X = r["P"][r["T"]].astype(float); a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2 / IN ** 2; g = lambda m, w: np.bincount(MORCEAU[m], w, n); fait, tout = g(garde, AIRE[garde]), g(vu, AIRE[vu]); reste = np.bincount(MORCEAU[r["source"]], a, n); nb = np.bincount(MORCEAU[garde], minlength=n)
    perdu = (tout > .01) & (reste < .65 * fait) & (nb < 1500); m = garde & perdu[MORCEAU]; k = ~perdu[MORCEAU[r["source"]]]; print("      %d petits morceaux effaces par l'allegement : %d triangles a l'origine (%.1f po2)" % (perdu.sum(), m.sum(), tout[perdu].sum()), flush=True); return dict(r, T=r["T"][k], source=r["source"][k]), m


def calcule(garde, noeud, cible, exige, niv, P=None, plafond=0):
    """couches d'un niveau : etiquettes et tamis tels quels, tout le reste allege d'un bloc jusqu'a la cible ; plafond : sommets permis"""
    if "doux" in niv: G.lisse(*niv["doux"])
    elif hasattr(G, "N0"): G.N = G.N0
    tel = garde & ((G.a["sorte"] == 1) | np.isin(G.piece, np.nonzero(G.atlas == "G")[0]))
    if niv["petit"] and tel.any(): X, T = NM.RD.soude(G.P, G.C[tel], noeud[tel]); tel[np.nonzero(tel)[0]] = NM.sans_petits(T, X, np.ones(tel.sum(), bool), niv["petit"])
    complet = not niv["degre"] and niv is not PUITS_0; fin = garde & ~tel; tel0 = tel; exige = np.array(exige, float); fort = np.zeros(len(garde), bool)
    for essai in range(6):
        r = NM.allege(G, garde & ~(G.a["sorte"] == 1) & ~tel, noeud, max(200, cible - tel.sum()), exige, niv["petit"], P, niv.get("ecart"), **niv["poids"])
        if r and complet:                                    # d'abord une exigence bien plus forte pour ces petits morceaux, dans le meme budget ; ceux qui manquent encore sont remis tels qu'ils ont ete fabriques
            r2, m = entiers(r, fin); neuf = m & ~fort
            if essai < 2 and neuf.any(): fort |= m; exige = np.where(neuf, np.maximum(exige * 60, 6.0), exige); continue
            r, tel = r2, tel0 | m
        s = len(np.unique(r["T"])) + 2 * tel0.sum() + (len(NM.couche(G, tel & ~tel0)["P"]) if (tel & ~tel0).any() else 0) if r else 0
        if not plafond or s <= plafond: break
        print("      %d sommets pour %d permis : on recommence avec %d triangles au lieu de %d" % (s, plafond, cible * plafond / s * .985, cible), flush=True); cible = int(cible * plafond / s * .985)
    ab = NM.repare(G, r, MASQUE) if niv["degre"] else 0
    if r: print("      %s ; %d uv ramenees dans leur ilot, image deplacee de %.2f mm (99 %%), %.0f s" % (r["texte"].split(chr(10))[-1], ab, np.percentile(r["glisse"], 99), r["duree"]), flush=True)
    return [c for c in (NM.couche(G, tel, P), r) if c]


def noeud_(nom, coll, parent, inverse, L, q, nb=1, numero=False):
    """un noeud, ou plusieurs s'il depasse MAXI sommets (nom, nom_2... ; numero : nom_1, nom_2...)"""
    T = S_ = 0
    for k, l in enumerate(NM.parts(G, L, nb) if L and "source" in L[0] else [L] if L else [], 1):
        nk = nom + ("_%d" % k if numero or k > 1 else ""); o, t, s = NM.maille(nk + SUF, coll, parent, inverse, l, G, MATS)
        if o is None: continue
        IDS[o.name] = nk; T += t; S_ += s
        if q == 0: print("   %-24s %6d triangles, %6d sommets" % (nk, t, s), flush=True)
    if T: bilan[-1][nom] = T; SOMMETS[-1] += S_
    return T


def extrait(L, m):
    """les triangles des couches L dont l'origine est dans le masque m"""
    return [dict(c, T=c["T"][k], source=c["source"][k]) for c in L for k in (m[c["source"]],) if k.any()]


def bilan_(modele, rang, ref):
    t = sum(v for v in bilan[-1].values() if type(v) is int) - rang; print("%s LOD%d : %d triangles (%.1f %% du niveau 0), %d sommets, %.2f sommet par triangle, %.0f s" % (modele, rang, t, 100 * t / (ref or t), SOMMETS[-1], SOMMETS[-1] / max(1, t), time.time() - T0), flush=True); return t


IDS = {}; bilan = []; ACT = {}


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
SOMMETS = []
# ------------------------------------------------------------------ modele du moteur
MM = MATS["M"]; VU = classes_vues(); COUCHE, COINCE = couches(); print("faces vues de trois metres : %.0f s" % (time.time() - T0), flush=True)
CAP_, OUV, MOB = G.ou(CAPOT), G.ou(OUVERTURES), G.ou(["ARBRE_HELICE", "BOUCHON_HUILE", "GRILLE_ENTREE"]); VUE, PUITS = G.a["vue"], G.a["puits"] > 0; LOIN = G.par_face({n: v for n, v in VU.items() if ":" not in n}); LOIN_P = G.par_face({n[6:]: v for n, v in VU.items() if ":" in n}); BOUGE = G.par_sommet(COUCHE); FROLE = G.par_sommet({n: v[:, None] for n, v in COINCE.items()}, 1)[G.C[:, 0], 0] > 0
# exigence, niveau 0 : l'ecart permis suit la distance de l'oeil le plus proche ; quatre fois plus lache pour ce qu'on ne voit que par une fente, dix fois pour ce qu'on devine a peine ; plus serre pour la barre et la bouche du bati, touchees des yeux
PRES = np.clip((np.maximum(G.a["pres"], .5) / 2.0) ** 2, .12, 3.0) * np.array([.05, 1, .06, .02])[VUE] * np.where(MOB, 2.5, 1.0); MUR = G.ou([n for n in SRC if n.startswith(("BATI_", "TIGE_", "TIRANT_"))]); PRES = np.where(MUR, np.maximum(PRES, 2.0), PRES); REF = None


def decale(d): return G.P + BOUGE * np.minimum(d, .1 / np.maximum(np.linalg.norm(BOUGE, axis=1), 1))[:, None] * IN if d else None


for rang, niv in enumerate(NIVEAUX_M):
    q = niv["degre"]; SUF = "" if rang == 0 else "_L%d" % rang; coll = bpy.data.collections.new("TBM960_MOTEUR_LOD%d" % rang); SC.collection.children.link(coll); bilan.append(dict(modele="MOTEUR", niveau=rang)); SOMMETS.append(0)
    R = vide("TBM960_MOTEUR", coll, taille=.3); C = vide("COMPARTIMENT_MOTEUR", coll, R); Pu = vide("MOTEUR_PUITS", coll, R)      # MOTEUR_PUITS : noeud vide a tous les niveaux, montre ou cache par VISIBILITE_PUITS
    if q == 4:                                               # tout dernier niveau : un seul maillage, un seul materiau, moins de cent triangles
        x = CL.silhouette([o for n, o in SRC.items() if o["groupe"] != "CAPOT" and n != "GRILLE_ENTREE"], os.path.join(PROJET, "texture"), MM, TMP); noeud_("MOTEUR_ENSEMBLE", coll, C, Matrix(), [couche_objet(x, "M")], q); vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05); bilan_("MOTEUR", rang, REF); continue
    lots = {n: [x for x in l if garde_(x, q)] for n, l in NOEUDS.items()}
    if q >= 2: lots = dict(MOTEUR_ENSEMBLE=sum((l for n, l in lots.items() if n != "TAMIS_ENTREE"), []))
    lots.update(MOTEUR_OUVERTURES=[x for x in OUVERTURES if garde_(x, q)], ARBRE_HELICE=["ARBRE_HELICE"], **(dict(BOUCHON_HUILE=["BOUCHON_HUILE"]) if q < 3 else {})); no = np.full(len(G.piece), -1)
    for k, l in enumerate(lots.values()): no[G.ou(l)] = k
    P_ = decale(niv["gonfle"]); garde = (no >= 0) & (VUE > 0)
    if q: garde &= LOIN > 0; ex = np.array([.1, .12, .35, 1, 1])[LOIN] * np.where(FROLE, 3.0, 1.0)
    else: ex = PRES
    if q == 3:                                               # au loin, l'interieur se resserre un peu : rien ne perce la coque simplifiee du capot
        i = np.unique(G.C[~CAP_ & ~OUV]); P_[i, 0] *= .95; P_[i, 2] = (P_[i, 2] / IN + 3.0) * .95 * IN - 3.0 * IN
    L = calcule(garde, no, int(niv["part"] * (REF - PLEIN_P if REF else PLEIN_M)), ex, niv, P_, PLAFOND["MOTEUR"][rang] - int(1.6 * niv["puits"]))
    for k, n in enumerate(lots):
        l = extrait(L, no == k)
        if n == "ARBRE_HELICE": A = vide("ARBRE_HELICE", coll, R, Matrix(calage_blender().tolist()) @ MZ); noeud_("ARBRE_HELICE_MESH", coll, A, MZ.inverted(), l, q)      # le bout d'arbre suit l'axe incline de l'helice (cotes.py)
        elif n == "BOUCHON_HUILE":
            Bm = AR.bouchon(); B = vide("BOUCHON_HUILE", coll, C, Bm, .05); noeud_("BOUCHON_HUILE_MESH", coll, B, Bm.inverted(), l, q); anime(B, "MOTEUR_BOUCHON_HUILE", AR.pose_bouchon)
            if q < 2: vide("ATTACH_POINT_Oil_Dipstick", coll, B, Bm, .04)
        else: noeud_(n, coll, R if n == "MOTEUR_OUVERTURES" else C, Matrix(), l, q, NB.get(n, 1) if rang == 0 else 1)
    if q >= 3: vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05)          # noeud vide : la jauge attachee ne perd pas son repere au loin
    if niv["puits"]:                                         # portes fermees, train sorti : seulement ce que l'ouverture du puits et les ecopes laissent voir du compartiment
        garde = PUITS & ~CAP_ & ~OUV & ~MOB & (VUE > 0)
        if q: garde &= LOIN_P > 0
        noeud_("MOTEUR_PUITS", coll, Pu, Matrix(), calcule(garde, np.zeros(len(G.piece), int), int(niv["puits"]), np.where(VUE == 1, 1.0, .5) if q == 0 else np.ones(len(G.piece)), PUITS_0 if q == 0 else niv, decale(max(niv["gonfle"], .03))), q, NB["MOTEUR_PUITS"] if rang == 0 else 1, True)
    n = bilan_("MOTEUR", rang, REF); REF = REF or n

# ------------------------------------------------------------------ modele du capot
MK = SRC["CAPOT_AV_SUP"].data.materials[0]; P_ = ("LEVRE_POLIE", "ECHAPPEMENT_G", "ECHAPPEMENT_D"); POLI = CL.Teinte([SRC[n] for n in P_], [VIS[n] & (sorte(SRC[n].data) != 2) for n in P_])      # faces visibles, hors interieur des tubes
im = bpy.data.images.load(os.path.join(PROJET, "texture", "TBM960_CAPOT_ALBD.png")); px = np.zeros(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(im.size[1], im.size[0], 4)[..., :3].sum(2)
e = SRC["ECHAPPEMENT_G"].data; U_ = uvs(e); cand = [U_[list(p.loop_indices)].mean(0) for p, k in zip(e.polygons, sorte(e)) if k == 2]; noir = lambda u: float(px[int(u[1] * im.size[1]), int(u[0] * im.size[0])])
SOMBRE = min(cand, key=noir); print("point le plus sombre du tube d'echappement : %.2f" % (noir(SOMBRE) / 3)); bpy.data.images.remove(im); del px      # teinte des ouvertures dans les coques lointaines
PEINT = G.ou([n for n in CAPOT if SRC[n]["atlas"] == "K"]) & (G.a["sorte"] == 0); EXK = np.where(PEINT, 2.0, 1.0) * np.array([.05, 1, .2, .08])[VUE] * np.clip((np.maximum(G.a["pres"], .5) / 2.0) ** 2, .25, 3.0); EXK = np.where(MUR, 3.0, EXK); REF = None; ANGLE = lambda d, i: d["repos"] @ Matrix.Rotation(math.radians(d["angle"]) * AR.lisse(*d["plage"], i), 4, "Z")
for rang, niv in enumerate(NIVEAUX_K):
    q = niv["degre"]; SUF = "" if q == 0 else "_L%d" % q; coll = bpy.data.collections.new("TBM960_CAPOT_LOD%d" % q); SC.collection.children.link(coll); bilan.append(dict(modele="CAPOT", niveau=q)); SOMMETS.append(0); R = vide("TBM960_CAPOT", coll, taille=.3)
    if q < 3:
        lots = {"CAPOT_FIXE": FIXE, **({} if AVEC_FUS else {"AMORCE_FUSELAGE": AMORCE}), **{o + "_" + c: [n for n in CAPOT if SRC[n]["os"] == o + "_" + c] for c in "GD" for o in ("PORTE", "TIRANT", "TIGE")}, **{m: [n for n in CAPOT if SRC[n]["os"] == m] for m in PLUS}}; no = np.full(len(G.piece), -1)
        for k, l in enumerate(lots.values()): no[G.ou([x for x in l if garde_(x, q)])] = k
        P_ = None
        if q > 0:                                            # etiquettes decollees de la peau simplifiee (0,5 mm au niveau 1, sinon la tole allegee les perce) ; aux niveaux 2 et plus, paroi interieure des tubes tenue a distance de la paroi polie, sauf au bord
            P_ = G.P.copy(); w = np.zeros_like(P_); np.add.at(w, G.C.ravel(), np.repeat(G.normale * G.aire[:, None], 3, 0)); w /= np.maximum(np.linalg.norm(w, axis=1), 1e-30)[:, None]; i = np.unique(G.C[CAP_ & (G.a["sorte"] == 1)]); P_[i] += w[i] * (.02 if q == 1 else .12) * IN
            if q > 1: m = CAP_ & (G.a["sorte"] == 2); e = np.sort(np.vstack([G.C[m][:, (0, 1)], G.C[m][:, (1, 2)], G.C[m][:, (2, 0)]]), 1); u, nb = np.unique(e, axis=0, return_counts=True); i = np.setdiff1d(np.unique(G.C[m]), u[nb == 1].ravel()); P_[i] += w[i] * .45 * IN
        L = calcule((no >= 0) & (VUE > 0), no, int(niv["part"] * (REF or PLEIN_K)), EXK if q == 0 else np.where(PEINT, 1.5, 1.0) * np.array([.05, 1, .25, .1])[VUE], niv, P_, PLAFOND["CAPOT"][rang]); L = {n: extrait(L, no == k) for k, n in enumerate(lots)}
    else:                                                    # derniers niveaux : coque reconstruite, UV exactes ; le tout dernier est sans animation
        L = {n: [couche_objet(o, "K")] for n, o in CL.peau(q, PEAU, PPI_PEAU, TMP, SOMBRE).items()}; L["CAPOT_FIXE"] += [couche_objet(o, "K") for o in [CL.levre(q, POLI, SOMBRE, TMP)] + [CL.tube(q, c, POLI, SOMBRE, TMP) for c in (1, -1)]]
        x = NM.allege(G, G.ou(["COL_PRISE"]) & (VUE > 0) & (G.a["sorte"] == 4), np.zeros(len(G.piece), int), 220 if q == 3 else 90, np.ones(len(G.piece))); NM.repare(G, x, MASQUE); L["CAPOT_FIXE"].append(dict(x, M=np.full(len(x["T"]), "K")))      # tole de col entre le cone et la levre, reduite a quelques triangles
    noeud_("CAPOT_FIXE", coll, R, Matrix(), L["CAPOT_FIXE"], q, NB["CAPOT_FIXE"] if q == 0 else 1)
    if L.get("AMORCE_FUSELAGE") and not AVEC_FUS: noeud_("AMORCE_FUSELAGE", coll, R, Matrix(), L["AMORCE_FUSELAGE"], q)
    for c in "GD":
        d, t = ART["PORTE_" + c], ART["TIRANT_" + c]
        if q == 4:
            continue
        H = vide("PORTE_" + c, coll, R, d["repos"], .1); noeud_("PORTE_%s_MESH" % c, coll, H, d["repos"].inverted(), L["PORTE_" + c], q)
        anime(H, "CAPOT_PORTE_" + c, lambda i, d=d: ANGLE(d, i))
        if q < 3:
            M_ = d["repos"].inverted() @ t["repos"]; H2 = vide("TIRANT_" + c, coll, H, t["repos"], .1); noeud_("TIRANT_%s_MESH" % c, coll, H2, t["repos"].inverted(), L["TIRANT_" + c], q)
            anime(H2, "CAPOT_PORTE_" + c, lambda i, L=M_, t=t: L @ AR.mouvement(t, i))
            g = ART["TIGE_" + c]; L3 = t["repos"].inverted() @ g["repos"]; H3 = vide("TIGE_" + c, coll, H2, g["repos"], .1); noeud_("TIGE_%s_MESH" % c, coll, H3, g["repos"].inverted(), L["TIGE_" + c], q)
            anime(H3, "CAPOT_PORTE_" + c, lambda i, L=L3, g=g: L @ AR.mouvement(g, i))      # glisse, et tourne d'un quart de tour en sortant
            NO = {"PORTE_" + c: H, "TIRANT_" + c: H2, "TIGE_" + c: H3}
            for m in [m for m in PLUS if ART[m]["cote"] == c and L.get(m)]:      # palette du loquet, ou toute autre piece mobile ajoutee dans articulations.py, enfant de la porte
                g = ART[m]; NO[m] = vide(m, coll, NO[g["parent"]], g["repos"], .1); noeud_(m + "_MESH", coll, NO[m], g["repos"].inverted(), L[m], q); anime(NO[m], "CAPOT_PORTE_" + c, lambda i, L=ART[g["parent"]]["repos"].inverted() @ g["repos"], g=g: L @ AR.mouvement(g, i))
    n = bilan_("CAPOT", q, REF); REF = REF or n
for x in list(TMP.objects):
    bpy.data.objects.remove(x)
import shutil as _sh; _sh.rmtree(G.dossier, ignore_errors=True)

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
    niv = SEUILS["MOTEUR"] if "MOTEUR" in g.name else SEUILS["CAPOT"] if "CAPOT" in g.name else None; g.enabled = niv is not None
    if niv:
        g.folder_path = MODEL; g.generate_xml = True
        for i, l in enumerate(g.lods):
            l.enabled = True; l.lod_value = niv[i]
    print("groupe", g.name, bool(niv), [l.name for l in g.lods])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR_EXPORT.blend"), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
# l'exporteur du SDK simplifie les materiaux en memoire : le fichier est enregistre avant l'export, jamais apres
try:
    mode = next((m for m in multi_export_mode.ExportMode if "COLLECTION" in str(m).upper()), None); print("controle avant export :", pre_export.pre_export_check(mode, None))
except Exception as e:
    print("controle avant export impossible :", repr(e))
import fiches_textures
with fiches_textures.garde(PROJET): print("export", bpy.ops.msfs2024.multi_export_gltf(export_mode="COLLECTIONS", called_in_subprocess=True))
json.dump(bilan, open(os.path.join(MODEL, "bilan_triangles_moteur.json"), "w"), indent=1)

# memes noms de noeuds dans tous les niveaux de detail
for n in sorted(os.listdir(MODEL)):
    if n.endswith(".gltf") and n.startswith(("TBM960_MOTEUR", "TBM960_CAPOT")):
        p = os.path.join(MODEL, n); g = json.load(open(p, encoding="utf-8"))
        for k in g["nodes"]:
            k["name"] = k.get("extensions", {}).get("ASOBO_unique_id", {}).get("id", k.get("name"))
        json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p), [a["name"] for a in g.get("animations", [])])
import comportements; comportements.inscrit(MODEL, ("TBM960_MOTEUR", "TBM960_CAPOT"))
# seuils : jamais sous le plancher que le simulateur tire du nombre de sommets (page LOD Selection System) ; il changerait de niveau plus tot que prevu
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float)


def releve_seuils(xml):
    """Reecrit les minSize du fichier xml : le plus grand du seuil voulu et du plancher de ses sommets, avec 2 % de marge ; le dernier niveau reste a 0."""
    tx = open(xml, encoding="utf-8").read(); L = re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', tx)
    for i, (a, b) in enumerate(L):
        g = json.load(open(os.path.join(os.path.dirname(xml), b), encoding="utf-8")); n = sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g["meshes"] for p in m["primitives"]); w = float(np.interp(n, COURBE[:, 0], COURBE[:, 1])); v = float(a) if i == len(L) - 1 else max(float(a), float(np.ceil(w * 10.2) / 10))
        tx = re.sub(r'minSize="[\d.]+" ModelFile="%s"' % re.escape(b), 'minSize="%g" ModelFile="%s"' % (v, b), tx); print("seuil %-26s %7d sommets, plancher %.1f %%, demande %s, ecrit %g" % (b, n, w, a, v))
    open(xml, "w", encoding="utf-8").write(tx)


for m in ("MOTEUR", "CAPOT"): releve_seuils(os.path.join(MODEL, "TBM960_%s.xml" % m))
print("export termine en %.0f s" % (time.time() - T0))
