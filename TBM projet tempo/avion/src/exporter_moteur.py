# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF du moteur et du capot pour MSFS 2024, avec l'exporteur officiel du SDK.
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
import msfs, articulations as AR, atlas as AT, pieces_capot as PC, coque_lointaine as CL
from niveaux import *
from cotes import calage_blender

ARGS = sys.argv[sys.argv.index("--") + 1:]; PROJET = ARGS[0]; CACHE = ARGS[1] if len(ARGS) > 1 else None; T0 = time.time()
msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend"))
SC = bpy.context.scene; SC.render.fps, SC.render.fps_base = 30, 1.0; SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH"}; ART = AR.liste(SC["portes"]); PPI_PEAU = SC["peau_ppi"]
TAILLE = dict(M=4096, N=4096, K=4096, I=2048, G=512); PPI = dict(M=32, N=29, K=45, I=14, G=145)

# ------------------------------------------------------------------ repartition des pieces par noeud
OUVERTURES = "CONDUIT_ECHAPPEMENT TURBINE_PUISSANCE TUYERE_ADMISSION EQUIPEMENTS_PRISE CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR".split()
NOEUDS = dict(
    MOTEUR_AVANT="NEZ_REDUCTEUR CARTER_REDUCTEUR BOULONS_BRIDE_A COUVERCLES_LATERAUX BRIDES_REDUCTEUR BRIDE_ARRIERE CAPTEURS_BETA REGULATEUR_HELICE CAPTEUR_COUPLE BALAIS_DEGIVRAGE DETECTEUR_LIMAILLE FERRURES_CONDUIT BRIDE_C".split(),
    MOTEUR_GENERATEUR="CARTER_GAZ INJECTEURS RAMPES_CARBURANT ALLUMEURS CLOISON_MOTEUR_1 CLOISON_MOTEUR_2 CLOISON_MOTEUR_3 ANNEAU_FIXATION VIS_ANNEAU".split(),
    MOTEUR_ARRIERE="CARTER_COMPRESSEUR PRISE_P3 VANNE_DECHARGE JOINT_ENTREE_AV JOINT_ENTREE_AR ENTREE_AIR RESERVOIR_HUILE VOYANT_HUILE PLATINES_DROITES GOULOTTE_HUILE BOITIER_ACCESSOIRES REGULATEUR_CARBURANT ECHANGEUR_HUILE POMPE_RECUPERATION RACCORDS_SUPERIEURS BOITIER_ALLUMAGE".split(),
    MOTEUR_FAISCEAUX="TUBES_HUILE TUBES_DROITE FAISCEAUX COLLIERS CONNECTEURS".split(),
    ENTOURAGE_STRUCTURE="BATI_MOTEUR SILENTBLOCS RUBANS_BATI PLENUM PLENUM_RACCORD CLOISON_PAREFEU POUTRE_CENTRALE FERRURES_VERTES CAISSON_ISOLE CAISSON_FERRURES".split(),
    ENTOURAGE_EQUIPEMENTS="TUBES_PRELEVEMENT COLLIERS_PRELEVEMENT VANNES_PRELEVEMENT ALTERNATEUR_SECOURS COMPRESSEUR_CLIM BRAS_TENDEUR DEMARREUR_GENERATEUR COURROIES BOITIERS_DIVERS VANNE_CLOISON RADIATEUR_HUILE CONDENSEUR_CLIM VERIN_SEPARATEUR".split(),
    ENTOURAGE_GAINES="GAINES_ANTIFEU GAINES_ANNELEES TRESSES COLLIERS_DURITES FAISCEAUX_CLOISON DEGIVRAGE_LEVRE".split(), TAMIS_ENTREE=["GRILLE_ENTREE"])
CAPOT = [n for n, o in SRC.items() if o["groupe"] == "CAPOT"]; AMORCE = [n for n in CAPOT if "VIROLE_AR" in n]; FIXE = [n for n in CAPOT if SRC[n]["os"] == "FIXE" and n not in AMORCE]
AVEC_FUS = os.path.exists(os.path.join(PROJET, "TBM960_FUSELAGE.blend"))      # avion complet : la peau du fuselage remplace l'amorce, a tous les niveaux
tous = sum(NOEUDS.values(), []) + OUVERTURES + CAPOT + ["ARBRE_HELICE", "BOUCHON_HUILE"]; assert sorted(tous) == sorted(SRC), (set(SRC) ^ set(tous))

# seuils : hauteur a l'ecran en % ; morceaux et aretes en pouces, d'apres la taille d'un pixel a ce seuil
NIV_M = dict(seuils=(160, 70, 36, 13, 3.5, 0), petit=(0, .62, 1.6, 6.5), surface=(0, .5, 5, 45), arete=(0, .95, 1.9, 5.0), mini=(1, .13, .06, .03), ecart=(0, .14, .6))
NIV_P = dict(NIV_M, ecart=(0, .4, 1.3))                     # vu seulement par le puits de train et les ecopes
NIV_K = dict(seuils=(47.6, 18, 7, 2, 0), petit=(0, .55, 2.6), surface=(0, .1, 1), arete=(0, 1.0, 2.6), mini=(1, .22, .07), ecart=(0, .05))
# deuxieme niveau du moteur : ce qu'on voit d'environ trois metres reste presque intact, le reste disparait. tol : ecart tolere, en pouces, pour les morceaux bien vus de gauche, bien vus de droite, puis mal vus ; bas : pour les faces
# vues seulement d'en dessous ; precis : pieces a part, avec un second nombre pour les morceaux a petites faces (anneaux fins de la gaine argentee) ; relire : normales reprises sur l'original et reunies sous cet angle (0 : simple lissage) ; bords : contraste a partir duquel le bord
# d'une couleur ne bouge plus
NIV_F = dict(NIV_M, surface=(0, 0), tol=(.05, .09, .2), bas=.4, relire=70, bords=.45, precis=dict(CAISSON_ISOLE=0, BATI_MOTEUR=0, RUBANS_BATI=.03, CAISSON_FERRURES=.03, PLENUM=.025, PLENUM_RACCORD=.025, CONDUIT_ADMISSION=.03, TRESSES=.06, GAINES_ANNELEES=(.045, .022), BOITIERS_DIVERS=.02, BOUCHON_HUILE=.02))
REPRIS, MAX_ECART, PLAT, VISSERIE = [0], 2.5, math.cos(math.radians(12)), .62      # VISSERIE : en dessous de cette taille, en pouces, une piece est toute en lissage
NIV_FP = dict(NIV_P, surface=(0, 1), tol=(.45, .45, .45), bas=.5, relire=0, bords=9, precis=dict(CLOISON_PAREFEU=.08, TUBES_PRELEVEMENT=.12, GAINES_ANTIFEU=.12, DURITES=.12, RAMPES_CARBURANT=.12, FAISCEAUX_CLOISON=.12, CONNECTEURS=.12))      # precis : tuyaux et cables, ronds vus d'en dessous
# niveaux du moteur : degre d'allegement (il decide des noeuds et des pieces gardees), reglages du compartiment, reglages du puits
DEGRES = ((0, NIV_M, NIV_P), (1, NIV_F, NIV_FP), (1, NIV_M, NIV_FP), (2, NIV_M, NIV_P), (3, NIV_M, NIV_P), (4, NIV_M, NIV_P))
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


def yeux(cotes, az, el):
    """Points de vue autour du compartiment, a 85, 120 et 165 pouces a tour de role ; angles en degres, az vers le nez, el vers le haut."""
    L = [(c, a, e) for c in cotes for a in np.radians(az) for e in np.radians(el)]; return np.array([(c * (8 + d * math.cos(a) * math.cos(e)), 56 - d * math.sin(a) * math.cos(e), 3 + d * math.sin(e)) for (c, a, e), d in zip(L, (85, 120, 165) * len(L))]) * IN


def vues(noms, k, Y, parmi=None):
    """Ce qu'on voit de chaque face des points Y, portes ouvertes (k=1) ou fermees (k=0) : 3 vue de gauche depuis trois points au moins, 2 de droite depuis trois points au moins, 1 vue moins souvent, 0 jamais vue. noms : {cle de VIS: piece} ; parmi : faces a essayer, celles de VIS par defaut.
    Un point au hasard de la face est essaye pour chaque point de vue ; les voisines d'une face vue ont au moins la classe 1."""
    V, F, n = [], [], 0; h = np.random.default_rng(len(Y)); out = {}; lit = lambda me: (lis(me.vertices, "co", 3).astype(float), lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]); D, G = np.nonzero(Y[:, 0] < 0)[0], np.nonzero(Y[:, 0] > 0)[0]
    for nom, o in SRC.items():
        M = np.array(ouverte(nom, k)); c, f = lit(o.data); V.append(c @ M[:3, :3].T + M[:3, 3]); F.append(f + n); n += len(c)
    t = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist())
    for cle, nom in noms.items():
        me = SRC[nom].data; co, f = lit(me); po = lis(me.loop_triangles, "polygon_index", 1, np.int32); P = co[f]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-30)[:, None]; vu = np.zeros(len(me.polygons), np.int8); pol = np.nonzero((parmi or VIS)[cle])[0]
        for d in range(0, len(pol), 3000):
            q = pol[d:d + 3000]; a = np.searchsorted(po, q); T = a[:, None] + (h.random((len(q), len(Y))) * (np.searchsorted(po, q, "right") - a)[:, None]).astype(int); X = np.einsum("pyb,pybd->pyd", h.dirichlet((1, 1, 1), T.shape), P[T]) + N[T] * 3e-5; R = Y[None] - X; s = np.einsum("pyd,pyd->py", R, N[T]) / np.linalg.norm(R, axis=2)
            ordre = [(u[np.argsort(-s[:, u], axis=1)].tolist(), (s[:, u] > .04).sum(1).tolist()) for u in (G, D)]; X, R = X.tolist(), R.tolist()
            for i, p in enumerate(q.tolist()):
                for m, (o, z) in zip((3, 2), ordre):
                    c = 0
                    for y in o[i][:z[i]]:
                        c += t.ray_cast(X[i][y], R[i][y], 2.6)[0] is None
                        if c == 3:
                            break
                    vu[p] = max(vu[p], m if c == 3 else min(c, 1))
                    if c == 3:
                        break
        d = lis(me.polygons, "loop_total", 1, np.int32); p = np.repeat(np.arange(len(d)), d); v = lis(me.loops, "vertex_index", 1, np.int32); a = np.zeros(len(co), bool); a[v[vu[p] > 0]] = True; b = np.zeros(len(d), np.int8); b[p[a[v]]] = 1; out[cle] = np.maximum(vu, b)
    return out


def classes_vues():
    """Classe de chaque face du compartiment, portes ouvertes : 0 jamais vue, 1 vue seulement d'en dessous (puits de train), 2 mal vue, 3 bien vue de droite, 4 bien vue de gauche. Pour MOTEUR_PUITS, portes fermees : 0 ou 2.
    Le calcul est garde dans le cache, avec la meme signature que les faces cachees."""
    f = os.path.join(CACHE, "vues_moteur.npz") if CACHE else None; v = None; aire = {n: lis(o.data.polygons, "area", 1) / IN ** 2 for n, o in SRC.items()}
    if f and os.path.exists(f):
        z = np.load(f); v = {n: z[n] for n in z.files if n != "signature"} if str(z["signature"]) == "v3" + sign else None
    if v is None:
        v = {}; A, B = (1, -1), (1,)
        for k, noms, y, z in ((1, {n: n for n, o in SRC.items() if o["groupe"] != "CAPOT"}, yeux(A, range(-70, 71, 14), (-18, -6, 4, 12, 20, 30, 45, 62)), yeux(A, range(-63, 64, 14), (-12, -1, 8, 16, 25, 37, 53))),
                              (0, {n: n[6:] for n in VIS if n.startswith("puits:")}, np.vstack([yeux(A, range(-80, 81, 20), (-80, -60, -40, -20, -5, 10)), yeux(B, (90, -90), (-60, -40, -20, 0))]), yeux(A, range(-70, 71, 20), (-70, -50, -30, -12, 2)))):
            a = vues(noms, k, y); b = vues(noms, k, np.vstack([y, z, y, z]), {n: VIS[n] & (a[n] == 0) & (aire[p] > .05) & (aire[p] < .5) for n, p in noms.items()}); v.update({n: np.maximum(a[n], b[n]) for n in a})     # deuxieme passe, plus serree, pour les faces moyennes pas encore vues : elles se montrent parfois entre deux tubes
        if f:
            np.savez_compressed(f, signature="v3" + sign, **v)
    for n in [n for n in v if ":" not in n]:
        v[n] = np.where(v[n] > 0, v[n] + 1, v.get("puits:" + n, v[n]) > 0)
        if n in OUVERTURES + ["GRILLE_ENTREE", "ARBRE_HELICE", "BOUCHON_HUILE"]:      # vues de face ou de l'arriere, ou mobiles : tout est garde
            v[n] = np.maximum(v[n], 3)
    v["GAINES_ANNELEES"] = np.maximum(v["GAINES_ANNELEES"], 1)                        # gaine gardee entiere : sans le capot (TBM960_MOTEUR_TOUJOURS_VISIBLE), c'etait le seul trou qui se voyait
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


def partie(nom, garde, vu=None, gonfle=0):
    """Copie d'une piece limitee aux faces choisies. vu : classe de chaque face, gardee dans l'attribut du meme nom ; gonfle : le dessus des couches minces s'ecarte de tant de pouces, ou du double, de ce qu'elles couvrent, qui percerait une fois allege."""
    me = SRC[nom].data.copy(); n = bpy.data.objects.new("t_" + nom, me); TMP.objects.link(n)
    if vu is not None:
        me.attributes.new("vu", "INT", "FACE").data.foreach_set("value", vu.astype(np.int32)); c, m = lis(me.vertices, "co", 3), COUCHE[nom]; c += m * np.minimum(gonfle, .1 / np.maximum(np.linalg.norm(m, axis=1), 1))[:, None] * IN; me.vertices.foreach_set("co", c.ravel()); me.update()
    garde_faces(me, garde); return n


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


def classe(me, morceau=False):
    """Classe de vue de chaque face ; avec morceau, numero du morceau connexe d'origine, que l'allegement ne change pas."""
    a = np.zeros(len(me.polygons), np.int32); me.attributes["vu"].data.foreach_get("value", a); return a >> 3 if morceau else a & 7


def numerote(me):
    """Ajoute a l'attribut de vue le numero de morceau connexe de chaque face."""
    v = lis(me.loops, "vertex_index", 1, np.int32)[lis(me.polygons, "loop_start", 1, np.int32)]; k = np.unique(composantes(me)[v], return_inverse=True)[1].ravel() if len(v) else v; me.attributes["vu"].data.foreach_set("value", (classe(me) + 8 * k).astype(np.int32))


def case(k):
    """Decalage du morceau numero k : chacun est mesure et relu dans sa propre case, a deux metres des autres."""
    return 2.0 * np.stack([k % 16, k // 16 % 16, k // 256], 1)


def arbre_cases(me):
    """Arbre des triangles, chaque morceau dans sa case : deux plaques posees l'une sur l'autre ne se confondent pas."""
    P = coins(me)[3] + case(classe(me, True)[lis(me.loop_triangles, "polygon_index", 1, np.int32)])[:, None]; return BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(3 * len(P)).reshape(-1, 3).tolist())


class Original:
    """La piece avant allegement, interrogee morceau par morceau : une bague posee sur une gaine n'en prend ni les normales ni la couleur."""
    def __init__(s, me):
        s.me = me; s.T, s.v, s.co, s.P, s.f, _ = coins(me); s.t = arbre_cases(me)

    def cherche(s, X, k):
        """Pour chaque point X du morceau k : triangle le plus proche, et place dans ce triangle (coordonnees barycentriques)."""
        d = case(k); z = [s.t.find_nearest(Vector(x))[:3:2] for x in (X + d).tolist()]; h = np.array([x[1] for x in z]); X = np.array([x[0] for x in z]) - d; A = s.P[h, 0]; x, y, w = s.P[h, 1] - A, s.P[h, 2] - A, X - A
        xx, xy, yy, wx, wy = [(i * j).sum(1) for i, j in ((x, x), (x, y), (y, y), (w, x), (w, y))]; e = np.maximum(xx * yy - xy * xy, 1e-30); u, v = (yy * wx - xy * wy) / e, (xx * wy - xy * wx) / e; return h, np.stack([1 - u - v, u, v], 1).clip(0, 1)


def coins(me):
    """Triangles : boucle et sommet de chaque coin, positions des sommets, positions des coins, normale et aire double de chaque triangle."""
    T = tris(me); v = lis(me.loops, "vertex_index", 1, np.int32); c = lis(me.vertices, "co", 3); P = c[v[T]].astype(float); f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(f, axis=1); return T.ravel(), v[T].ravel(), c, P, f / np.maximum(a, 1e-30)[:, None], a


def tire(me, k):
    """Points au hasard sur la surface (au plus k) et sommets (au plus k), chacun dans la case de son morceau : d'abord ceux des faces vues d'en dessous seulement, puis les autres."""
    h = np.random.default_rng(7); co = lis(me.vertices, "co", 3).astype(float); F = lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]; i = lis(me.loop_triangles, "polygon_index", 1, np.int32); c, d = classe(me)[i], case(classe(me, True)[i]); P = co[F]; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) + 1e-12; P += d[:, None]; co[F] = P; out = []
    for j in (np.nonzero(c < 2)[0], np.nonzero(c > 1)[0]):
        m = min(k, 3 * len(j)); v = np.unique(F[j]); out.append(np.vstack([np.einsum("kb,kbd->kd", h.dirichlet((1, 1, 1), m), P[h.choice(j, m, p=a[j] / a[j].sum())]), co[h.choice(v, min(len(v), k), replace=False)]]) if m else co[:0])
    return out


def teintes(cote=1024):
    """Couleur des deux atlas du moteur, reduite."""
    out = {}
    for l, n in (("M", "TBM960_MOTEUR"), ("N", "TBM960_ALENTOUR")):
        im = bpy.data.images.load(os.path.join(PROJET, "texture", n + "_ALBD.png")); im.scale(cote, cote); a = np.zeros(cote * cote * 4, np.float32); im.pixels.foreach_get(a); out[l] = a.reshape(cote, cote, 4)[..., :3].copy(); bpy.data.images.remove(im)
    return out


def frontieres(me, l, ecart):
    """Sommets ou deux couleurs se touchent : bord d'une bande peinte, d'une bague, d'une etiquette. Les deplacer melangerait les couleurs."""
    f = np.zeros(len(me.vertices), bool)
    if l in TEINTE and len(me.polygons):
        T = tris(me); u = uvs(me)[T]; u = u + .3 * (u.mean(1)[:, None] - u); n = len(TEINTE[l]); p = np.clip((u * n).astype(int), 0, n - 1); c = TEINTE[l][p[..., 1], p[..., 0]].reshape(-1, 3); v = lis(me.loops, "vertex_index", 1, np.int32)[T].ravel(); a, b = np.full((len(f), 3), 9.), np.full((len(f), 3), -9.); np.minimum.at(a, v, c); np.maximum.at(b, v, c); f = (b - a).max(1) > ecart
    return f


def allege_fin(x, l, bas, tol, relire, bords):
    """Allege d'abord les faces vues d'en dessous seulement, les autres restant bloquees, puis le tout : 99 points sur 100 restent a moins de bas ou de tol pouces de l'original, aucun a plus de MAX_ECART fois autant."""
    numerote(x.data); R = x.data.copy(); A0, P0 = arbre_cases(R), tire(R, 900); fait = False; pres = lambda P, t, d: not len(P) or (lambda e: np.percentile(e, 99) <= d and e.max() <= MAX_ECART * d)(np.array([t.find_nearest(Vector(p))[3] for p in P.tolist()]) / IN)
    for s, d in ((0, (bas, 1)), (1, (1.5 * bas, tol))):
        me = x.data; c = classe(me); n = len(tris(me))
        if n < 8 or not d[s] or not ((c < 2) if s == 0 else (c > 1)).any():
            continue
        libre = ~frontieres(me, l, bords); a, b, bon = 0, int(math.log(n / 4) / math.log(1.25)) + 1, None
        if s == 0:
            libre[lis(me.loops, "vertex_index", 1, np.int32)[np.repeat(c > 1, lis(me.polygons, "loop_total", 1, np.int32))]] = False
        if not libre.any():                                  # un groupe de sommets vide serait ignore, et tout serait allege
            continue
        while b - a > 1:
            m = (a + b) // 2; y = bpy.data.objects.new("t_essai", me.copy()); TMP.objects.link(y); e = y.modifiers.new("d", "DECIMATE"); e.ratio = .8 ** m; e.use_collapse_triangulate = True
            if not libre.all():
                y.vertex_groups.new(name="libre").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); e.vertex_group = "libre"; e.vertex_group_factor = 1
            applique(y); y.vertex_groups.clear()
            if len(y.data.polygons) > 1 and all(pres(P, t, k) for L, t in ((P0, arbre_cases(y.data)), (tire(y.data, 450), A0)) for P, k in zip(L[:s + 1], d)):
                a, bon, y = m, y, bon
            else:
                b = m
            if y:
                z = y.data; bpy.data.objects.remove(y); bpy.data.meshes.remove(z)
        if bon:
            x.data = bon.data; bpy.data.objects.remove(bon); fait = True
    if fait:
        O = Original(R)
        if relire:
            renormale(x.data, O, relire)
        else:
            adoucit(x.data, LISSE); w = x.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; applique(x)
        if l not in "GW" and len(x.data.polygons):
            ABIMES[0] += MASQUE[l].repare(x.data, PPI[l]); REPRIS[0] += recolore(x.data, O, l)
    bpy.data.meshes.remove(R)


def recolore(me, O, l):
    """Une facette allegee dont les UV tombent dans un autre ilot de l'atlas en prend la couleur. Chaque facette est comparee a l'original O en sept points ; la ou il est uni et d'une autre teinte, elle en reprend la couleur."""
    if l not in TEINTE:
        return 0
    C = TEINTE[l]; n = len(C); teinte = lambda u: C[np.clip((u[..., 1] * n).astype(int), 0, n - 1), np.clip((u[..., 0] * n).astype(int), 0, n - 1)]; T = tris(me); P = lis(me.vertices, "co", 3).astype(float)[lis(me.loops, "vertex_index", 1, np.int32)[T]]; U = uvs(me); k = classe(me, True)[lis(me.loop_triangles, "polygon_index", 1, np.int32)]
    b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (4, 4, 1), (1, 4, 4), (4, 1, 4)], float); b /= b.sum(1, keepdims=True); h, W = O.cherche(np.einsum("sb,kbd->ksd", b, P).reshape(-1, 3), np.repeat(k, len(b))); u = np.einsum("kb,kbd->kd", W, uvs(O.me)[O.T.reshape(-1, 3)][h]).reshape(-1, len(b), 2)
    juste, vue = teinte(u), teinte(np.einsum("sb,kbd->ksd", b, U[T])); k = np.nonzero((np.ptp(juste, axis=1).max(1) < .15) & (np.abs(vue - juste).max(2).mean(1) > .15))[0]
    if len(k):
        U[T[k]] = u[k, :1] + np.array([(0, 0), (.6, 0), (0, .6)]) / n; ecrit_uv(me, U)
    return len(k)


def renormale(me, O, angle, retrait=.2):
    """Normales de l'original O. Un coin pose sur un sommet d'origine y reprend la normale de la face d'origine orientee comme la sienne, a 20 degres pres. Ailleurs, la normale est lue un peu en retrait du coin,
    ou au milieu si l'original y est plat. Autour d'un sommet, celles qui different de moins de angle degres sont reunies : la plus grande face l'emporte, une tole plane le reste."""
    T, v, c, P, f, a = coins(me); g = np.repeat(f, 3, 0); N = np.zeros((len(T), 3)); km = classe(me, True)[lis(me.loop_triangles, "polygon_index", 1, np.int32)]; nr = np.zeros(len(O.me.loops) * 3, np.float32); O.me.corner_normals.foreach_get("vector", nr); nr = nr.reshape(-1, 3).astype(float)[O.T]
    k = np.unique(np.vstack([O.co, c]), axis=0, return_inverse=True)[1].ravel(); kR, kM = k[O.v], k[len(O.co) + v]; o = np.argsort(kR, kind="stable"); d, e = np.searchsorted(kR[o], kM), np.searchsorted(kR[o], kM, "right"); fixe = e > d      # coins de l'original au meme endroit
    q = np.nonzero(fixe)[0]; nb = (e - d)[q]; r = np.repeat(np.arange(len(q)), nb); m = o[np.repeat(d[q], nb) + np.arange(nb.sum()) - np.repeat(np.cumsum(nb) - nb, nb)]; s = np.einsum("kd,kd->k", g[q][r], O.f[m // 3]); u = np.lexsort((-s, r)); u = u[np.unique(r[u], return_index=True)[1]] if len(u) else u; b = s[u] > .94; N[q[b]] = nr[m[u[b]]]; fixe[q[~b]] = False      # face d'origine trop inclinee (chanfrein efface) : normale lue en retrait
    q = np.nonzero(~fixe)[0]
    if len(q):
        def lit(X, face, k):                                 # normales de l'original aux points les plus proches de X ; la facette elle-meme s'il regarde ailleurs
            h, W = O.cherche(X, k); n = np.einsum("kb,kbd->kd", W, nr.reshape(-1, 3, 3)[h]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; m = (n * face).sum(1) < .25; n[m] = face[m]; return n
        N[q] = lit((P + retrait * (P.mean(1)[:, None] - P)).reshape(-1, 3)[q], g[q], km[q // 3])
        k = np.unique(q // 3); b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (9, 9, 2), (2, 9, 9), (9, 2, 9), (3, 1, 1), (1, 3, 1), (1, 1, 3)], float); b /= b.sum(1, keepdims=True); n = lit(np.einsum("sb,kbd->ksd", b, P[k]).reshape(-1, 3), np.repeat(f[k], len(b), 0), np.repeat(km[k], len(b))).reshape(len(k), len(b), 3)
        m = n @ n.transpose(0, 2, 1) > math.cos(math.radians(8)); j = m.sum(2).argmax(1); m = m[np.arange(len(k)), j]; n = (n * m[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]; u = np.full(len(T) // 3, -1); u[k[m.sum(1) >= 6]] = np.nonzero(m.sum(1) >= 6)[0]; j = u[q // 3]; m = (j >= 0) & ((n[j] * N[q]).sum(1) < PLAT); N[q[m]] = n[j[m]]        # facette posee sur une face plane : elle le reste, meme si son bord a mange un chanfrein
    w = np.repeat(a, 3) ** 3; o = q[np.argsort(v[q], kind="stable")]; b = np.nonzero(np.diff(v[o], prepend=-1, append=-2))[0]; L = np.zeros((len(me.loops), 3)); L[T] = N; of = np.nonzero(fixe)[0]; of = of[np.argsort(v[of], kind="stable")]; vf = v[of]
    k = composantes(me); lo, hi = np.full((len(k), 3), 9.0), np.full((len(k), 3), -9.0); np.minimum.at(lo, k, c); np.maximum.at(hi, k, c); co = np.where(np.linalg.norm(hi - lo, axis=1)[k] < VISSERIE * IN, -.5, math.cos(math.radians(angle)))
    for i, j in zip(b[:-1], b[1:]):
        reste = o[i:j]; z = v[reste[0]]; d, e = np.searchsorted(vf, (z, z + 1))
        if e > d:                                            # d'abord les normales d'origine deja posees sur ce sommet
            F = N[of[d:e]]; s = N[reste] @ F.T; m = s.max(1) > .8; L[T[reste[m]]] = F[s[m].argmax(1)]; reste = reste[~m]
        reste = reste[np.argsort(-w[reste])]
        while len(reste):
            m = N[reste] @ N[reste[0]] > co[z]; e = reste[m]; s = w[e] @ N[e]; L[T[e]] = s / max(np.linalg.norm(s), 1e-9); reste = reste[~m]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(L.tolist()); me.update()


def sans_nuls(me):
    """Retire les triangles de surface nulle ; une face a plusieurs cotes qui en contient un est d'abord recoupee."""
    T = tris(me); P = lis(me.vertices, "co", 3).astype(float)[lis(me.loops, "vertex_index", 1, np.int32)[T]]; nul = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) < 1e-12
    if nul.any():
        f = np.unique(lis(me.loop_triangles, "polygon_index", 1, np.int32)[nul]); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.triangulate(bm, faces=[bm.faces[i] for i in f], ngon_method="BEAUTY")
        bmesh.ops.delete(bm, geom=[x for x in bm.faces if x.calc_area() < 5e-13], context="FACES"); bm.to_mesh(me); bm.free(); me.update()


def morceau(nom, q, niv, faces=None, tol=None):
    """Une piece au niveau q : liste d'objets. Les decors gardent leurs faces ; les deux parois d'un tube se simplifient separement, sans melanger leurs couleurs."""
    if faces is None and "tol" in niv:                       # deuxieme niveau : la finesse depend de ce qu'on voit de chaque morceau connexe
        me = SRC[nom.split(":")[-1]].data; c = VU[nom]; k = composantes(me)[lis(me.loops, "vertex_index", 1, np.int32)[lis(me.polygons, "loop_start", 1, np.int32)]]; a = lis(me.polygons, "area", 1) * VIS[nom]; n = len(me.vertices); f = VIS[nom] & (c > 0)
        s = np.bincount(k, a * (c > 1), n); g, d = ((np.bincount(k, a * (c >= i), n) > .3 * s)[k] for i in (4, 3)); g |= COINCE[nom.split(":")[-1]][k]; p = niv["precis"].get(nom.split(":")[-1], 9); p, u = p if type(p) is tuple else (p, p)
        fin = (np.bincount(k, lis(me.polygons, "area", 1), n) < .025 * IN ** 2 * np.bincount(k, minlength=n))[k] & (u < p); return [x for m, t in zip((f & g, f & d & ~g, f & ~d & ~g), niv["tol"]) for h, e in ((m & ~fin, p), (m & fin, u)) if h.any() for x in morceau(nom, q, niv, h, min(t, e))]
    vis = VIS[nom] if faces is None else faces; vu = None if tol is None else VU[nom]; nom = nom.split(":")[-1]; o = SRC[nom]; l = o["atlas"]; n = partie(nom, vis, vu, min(.1, .6 * tol) if tol else 0); me = n.data
    if l in "GW":                                          # motif repete : UV centrees sur zero, le format 16 bits y est le plus precis
        U = uvs(me); ecrit_uv(me, U - (U.min(0) + U.max(0)) / 2)
    if not q:
        sans_nuls(me); return [n]
    sans_petits(me, niv["petit"][q] * (.6 if l == "I" else 1) if tol is None else min(niv["petit"][q], 3 * tol), niv["surface"][q]); so = sorte(me); out = []
    for k in np.unique(so):
        x = bpy.data.objects.new("t_" + nom, me.copy()); TMP.objects.link(x); garde_faces(x.data, so == k); out.append(x)
        if k == 1:
            if q > 1:
                ecarte(x.data, .12)                          # plaque decollee : la peau simplifiee ne la traverse pas
            continue
        if k == 2 and q > 1:
            ecarte(x.data, .45, True)                        # paroi interieure du tube, tenue a distance de la paroi polie
        if vu is not None:
            allege_fin(x, l, niv["bas"], tol, niv["relire"], niv["bords"]); x.data.attributes.remove(x.data.attributes["vu"]); sans_nuls(x.data); continue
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
    x = partie("COL_PRISE", VIS["COL_PRISE"] & (sorte(SRC["COL_PRISE"].data) == 4)); simplifie(x, (220 if q == 3 else 90) / max(1, len(tris(x.data)))); MASQUE["K"].repare(x.data, PPI["K"]); return x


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
VU, TEINTE = classes_vues(), teintes(); COUCHE, COINCE = couches(); print("faces vues de trois metres : %.0f s" % (time.time() - T0), flush=True)
for rang, (q, NM, NP) in enumerate(DEGRES):
    SUF = "" if rang == 0 else "_L%d" % rang; coll = bpy.data.collections.new("TBM960_MOTEUR_LOD%d" % rang); SC.collection.children.link(coll); bilan.append(dict(modele="MOTEUR", niveau=rang)); ABIMES[0] = 0
    R = vide("TBM960_MOTEUR", coll, taille=.3); C = vide("COMPARTIMENT_MOTEUR", coll, R); Pu = vide("MOTEUR_PUITS", coll, R)      # MOTEUR_PUITS : noeud vide a tous les niveaux, montre ou cache par VISIBILITE_PUITS
    if q == 4:                                               # tout dernier niveau : un seul maillage, un seul materiau, moins de cent triangles
        x = CL.silhouette([o for n, o in SRC.items() if o["groupe"] != "CAPOT" and n != "GRILLE_ENTREE"], os.path.join(PROJET, "texture"), MM, TMP); groupe([x], "MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NM); vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05); print("MOTEUR LOD%d : %d triangles" % (rang, bilan[-1]["MOTEUR_ENSEMBLE"])); continue
    if q < 2:
        for n, l in NOEUDS.items():
            groupe(l, n, coll, C, Matrix(), q, NM)
    else:
        groupe(sum((l for n, l in NOEUDS.items() if n != "TAMIS_ENTREE"), []), "MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NM)
    groupe(OUVERTURES, "MOTEUR_OUVERTURES", coll, R, Matrix(), q, NM)
    if q < 3:                                                # portes fermees, train sorti : seulement ce que l'ouverture du puits et les ecopes laissent voir du compartiment
        groupe([n for n in VIS if n.startswith("puits:") and VIS[n].any() and n[6:] not in ("ARBRE_HELICE", "BOUCHON_HUILE")], "MOTEUR_PUITS", coll, Pu, Matrix(), q, NP, numero=True)
    A = vide("ARBRE_HELICE", coll, R, Matrix(calage_blender().tolist()) @ MZ);      # le bout d'arbre suit l'axe incline de l'helice (cotes.py)
    groupe(["ARBRE_HELICE"], "ARBRE_HELICE_MESH", coll, A, MZ.inverted(), q, NM)
    if q < 3:
        Bm = AR.bouchon(); B = vide("BOUCHON_HUILE", coll, C, Bm, .05); groupe(["BOUCHON_HUILE"], "BOUCHON_HUILE_MESH", coll, B, Bm.inverted(), q, NM)
        anime(B, "MOTEUR_BOUCHON_HUILE", AR.pose_bouchon)
        if q < 2:
            vide("ATTACH_POINT_Oil_Dipstick", coll, B, Bm, .04)
    else:
        vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05)          # noeud vide : la jauge attachee ne perd pas son repere au loin
    print("MOTEUR LOD%d : %d triangles, %d UV repares, %d couleurs relues, %.0f s" % (rang, sum(v for v in bilan[-1].values() if type(v) is int) - rang, ABIMES[0], REPRIS[0], time.time() - T0), flush=True); REPRIS[0] = 0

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
    groupe(lots["CAPOT_FIXE"], "CAPOT_FIXE", coll, R, Matrix(), q, NIV_K, False); AVEC_FUS or groupe(lots["AMORCE_FUSELAGE"], "AMORCE_FUSELAGE", coll, R, Matrix(), q, NIV_K, False)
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
