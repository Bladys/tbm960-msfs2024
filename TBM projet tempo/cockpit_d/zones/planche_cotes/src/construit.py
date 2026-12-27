# -*- coding: utf-8 -*-
"""construit.py : monte toute la zone planche_cotes (formes haute et basse), pose les gravures, enregistre et fait les images demandees.
blender -b --factory-startup -t 4 --python construit.py -- [images=face_g,face_d,...] [haut] [bas] [sauve] [controle]"""
import math, os, sys, time
T0 = time.time(); SRC = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.dont_write_bytecode = True
for q in (SRC, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"): sys.path.insert(0, q)
import atelier as A
HOR = "TBM960_ECRAN_HOR"                                # afficheur du compteur d'heures : page de g3000, 512 x 125 pixels
if HOR not in A.ECRANS: A.ECRANS += (HOR,); A.COMMUNES += (HOR,)
from atelier import *
import pieces as P, matieres as MA, gravures as G, rendu as RE, repere as R
import geo
from geo import cercle, tra
import plan as PL, structure as S, familles as F, places as PLA, gtc
tole = F.tole                                             # sans triangles nuls
ZONE = "planche_cotes"; Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes"; A.BUDGET[ZONE] = 45000
BAS, COL = R.PLANS["bas"], R.PLANS["colonne"]; FOND = R.Plan("fond_cotes", o=COL.p(0, 0, S.N_COL), v=COL.v, n=COL.n); CASQUE = (-319.6, -280.6); _a, _b = float(COL.v[1]), float(COL.v[2]); POCHE = R.Plan("poche", o=COL.p(*CASQUE, S.N_COL - S.POCHE_F - float(S.recul(CASQUE[1]))), v=(0, _a + S.PLI_T * _b, _b - S.PLI_T * _a), n=(0, _b - S.PLI_T * _a, -(_a + S.PLI_T * _b))); PLAN = dict(bas=BAS, colonne=COL, fond=FOND, poche=POCHE); PORTES = set()

# ------------------------------------------------------------------ finitions propres a la zone
MA.ajoute("touche_carree", (52, 53, 56), .46, grain_=("grain", .30, .004), libelle="touches carrees du degivrage")
MA.ajoute("face_legende", (57, 58, 61), .34, libelle="face des touches carrees"); MA.ajoute("face_grise", (96, 98, 101), .32, libelle="face grise de DUMP"); MA.ajoute("face_claire", (122, 124, 128), .28, libelle="face gris clair d'ANCILL et de MICRO")      # rapport de clarte avec la tole voisine lu sur les photos A, D, E et 03a (1,3 a 1,4 pour DUMP, 1,7 a 2,4 pour les deux autres), corrige de l'ombre cuite au fond du puits (0,59)
MA.ajoute("voyant_train", (78, 74, 69), .40, libelle="voyant du train eteint, gris beige un peu plus clair que la tole (photos 03e et 03g)"); MA.ajoute("bande_levier", (222, 222, 218), .30, libelle="bande blanche du levier de train")
MA.ajoute("plastique_noir", (31, 31, 33), .52, grain_=("grain", .45, .012), libelle="plastique noir moule"); MA.ajoute("plastique_gris", (172, 171, 166), .46, grain_=("grain", .40, .006), libelle="tirette RAM AIR, gris clair")
MA.ajoute("acier_sombre", (92, 91, 89), .38, 1, libelle="acier sombre"); MA.ajoute("isolant", (168, 150, 112), .55, libelle="isolant beige d'une prise"); MA.ajoute("bleu_usb", (28, 84, 176), .42, libelle="langue bleue d'une prise USB"); MA.ajoute("capteur", (196, 194, 188), .22, libelle="capteur de lumiere du GTC"); MA.ajoute("cristaux", (128, 124, 146), .20, libelle="afficheur du compteur d'heures, eteint"); MA.ajoute("etiquette_blanche", (222, 222, 220), .46, libelle="etiquette blanche RAM AIR")

# vis bombees : gris brun presque neutre sur la photo 03b (109, 108, 102 a cote d'une tole claire) ; une seule a la tete cuivree, en bas a droite de la colonne gauche
MA.ajoute("vis_brunie", (74, 70, 64), .42, .85, usure=((170, 156, 138), .45), libelle="visserie brunie"); MA.ajoute("vis_cuivree", (112, 86, 68), .40, .85, usure=((186, 144, 110), .50), libelle="visserie brunie, tete usee cuivree"); CUIVREES = {21}


def platine_haute(c, trous, lam, r=3.6, prof=.9):
    """Forme haute d'une platine : bords ronds, et un lamage (creux rond) sous chaque vis bombee."""
    R_ = r + .16; q = tole(c, list(trous) + [cercle(u, v, R_ - .45, 96) for u, v in lam], 2.0, .45, 15, "planche", haut=True); X = np.array(q.v); g = np.ones(len(q.f), bool)
    for u, v in lam:
        d = np.hypot(X[:, 0] - u, X[:, 1] - v) < R_ + .01
        for i, f in enumerate(q.f):
            if g[i] and all(d[j] for j in f) and min(X[j][2] for j in f) < -1e-6: g[i] = False      # la paroi que tole a faite pour ce rond
    p = geo.Piece(); k = [i for i in range(len(q.f)) if g[i]]; p.v, p.f, p.uv, p.m = q.v, [q.f[i] for i in k], [q.uv[i] for i in k], [q.m[i] for i in k]; creux = P.tour([(R_ - .16 + .16 * math.cos(t), -.16 + .16 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 5)][:0] + [(R_, 0), (R_ - .05, -.02), (R_ - .11, -.06), (R_ - .15, -.12), (r, -.2), (r, -prof + .1), (r - .1, -prof), (.5, -prof)], 96, fins=["planche"] * 4 + ["fond_joint"] * 3)      # le fond du lamage reste noir : un anneau sombre cerne chaque vis, comme sur 03b
    for u, v in lam: p = p + F.dep(creux, u, v)
    return p


TIGE = (316.6, -43.2)                                    # axe de la prise statique sur la tole ; sa tige traverse la platine


def platines():
    """Les dix tolles rapportees. Rend dict nom -> objet bas."""
    TR = {"HM": [F.anneau(42.8, 10.6, .4, 1, -456.4, 38.6)], "VOLG": [("rond", PL.TUBE["G"])], "VOLD": [("rond", PL.TUBE["D"]), cercle(*TIGE, 6.6, 16)], "TRAIN": [("fente", (-211.8, -1.0, 5.6, 66.0, 2.0))], "PRESS": [("fente", (-131.8, 28.2, 7.3, 15.5, 3.64))], "PRISES": [F.anneau(14.2, 6.8, .5, 1, 450.0, -25.4), F.anneau(9.4, 3.7, 1.84, 3, 450.0, -37.0)]}; NOM = {"HM": "PLQ_HORAMETRE", "DEICE": "PLQ_DEGIVRAGE", "VOLG": "PLQ_VOLANT_G", "TRAIN": "PLQ_TRAIN", "PRESS": "PLQ_PRESS_ECS", "VOLD": "PLQ_VOLANT_D", "PRISES": "PLQ_PRISES", "COLG": "PLQ_COLONNE_G", "COLD": "PLQ_COLONNE_D"}; out = {}
    V = PLA.VIS_HEX
    for k, nom in NOM.items():
        pl, c = PL.T[k]; fr = lambda h: [t if isinstance(t[0], tuple) else (cercle(*t[1], PL.TUBE["R"], 48 if not h else 144) if t[0] == "rond" else F.anneau(t[1][2], t[1][3], t[1][4], 4 if not h else 12, t[1][0], t[1][1])) for t in TR.get(k, [])]
        o = objet(PL.soude(tole(PL.coupe(c), [PL.coupe(t) for t in fr(False)], 2.0, .4, 30, "planche")), nom, PLAN[pl].M(0, 0), "BAS"); quadrangles(o); ponderees(o); lam = [(u, v) for p_, u, v in V if p_ == pl and PL.dedans((u, v), c)]; objet(platine_haute(c, fr(True), lam), nom + "__H", PLAN[pl].M(0, 0), "HAUT", recalcul=False)
        o["densite"] = {"PRISES": .8, "VOLG": .8, "VOLD": .8, "COLD": .8}.get(k, 1.0); out[k] = o
    return out


def ilots_coupes(o, case):
    """Partage les grands ilots de texture en cases de case mm, sans toucher a la forme : une tole de 1,1 m ne tiendrait pas dans l'image a la bonne echelle. A faire apres quadrangles."""
    if type(o).__name__ == "Objet": return               # apercu logiciel
    me = o.data; C = A._coins(me); I = A.ilots(C); fl = C["fl"]; uv = np.array(C["uv"], float); n = I.max() + 1; lc = I[fl]; mn, mx = np.full((n, 2), 1e18), np.full((n, 2), -1e18); k = 0
    for i in (0, 1): np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
    nf = len(me.polygons); c = np.stack([np.bincount(fl, uv[:, i], nf) / np.bincount(fl, minlength=nf) for i in (0, 1)], 1); d = np.zeros((nf, 2))
    for q in range(n):
        t = mx[q] - mn[q]
        if t.max() <= case * 1.25: continue
        m = np.maximum(1, np.ceil(t / case)).astype(int); g = I == q; ij = np.minimum(((c[g] - mn[q]) / np.maximum(t / m, 1e-9)).astype(int), m - 1); r = k + ij[:, 0] + ij[:, 1] * m[0]; d[g] = np.stack([8000.0 + 700.0 * (r % 12), 700.0 * (r // 12)], 1); k += int(m[0] * m[1])
    A._ecrit(me, uv + d[fl])


def monte():
    # peinture, levre, dessous, tole de fond, fonds noirs
    for nom, f, M, ds in (("PLC_BAS", S.face_bas, BAS.M(0, 0), .60), ("PLC_FOND", S.tole_fond, COL.M(0, 0), .45)):
        o = objet(f(False), nom, M, "BAS"); quadrangles(o); ponderees(o); ilots_coupes(o, 190.0); o["densite"] = ds; objet(f(True), nom + "__H", M, "HAUT")
    b, c = S.fonds()
    for nom, p, pl in (("PLC_NOIR_BAS", b, BAS), ("PLC_NOIR_COL", c, COL)): o = objet(p, nom, pl.M(0, 0), "BAS"); quadrangles(o); ilots_coupes(o, 380.0); o["densite"] = .12
    print("structure", round(time.time() - T0, 1), flush=True); platines(); print("platines", round(time.time() - T0, 1), flush=True)
    # cadres des deux controleurs tactiles
    fam = P.Famille(("cadre_gtc",), {"FIXE": gtc.cadre(False)}, {"FIXE": gtc.cadre(True)}); 
    for code, u, e in (("CEN_032", -17.8, "TBM960_ECRAN_TAC_G"), ("CEN_036", 174.2, "TBM960_ECRAN_TAC_D")): fam.pose(code, BAS.M(u, 0)); P.Famille(("image_gtc", e), {"FIXE": gtc.image(e)}, {}).pose(code + "_VERRE", BAS.M(u, 0))
    lcd = F.quad(-21.3, 21.3, -5.2, 5.2, -.25, HOR, True); P.Famille(("lcd",), {"FIXE": lcd}, {}).pose("GAU_015_VERRE", BAS.M(-456.4, 38.6)); P.Famille(("lcd_fond",), {"FIXE": F.quad(-21.4, 21.4, -5.3, 5.3, -.6, "cristaux")}, {}).pose("GAU_015", BAS.M(-456.4, 38.6))
    # visserie
    for i, (pl, u, v) in enumerate(PLA.VIS_HEX): F.vis_six(6.2, 2.3, "vis_cuivree" if i in CUIVREES else "vis_brunie").pose("PLC_VIS_%02d" % (i + 1), PLAN[pl].M(u, v, 0, (37 * i) % 60))
    for i, (pl, u, v) in enumerate(PLA.VIS_CROIX): F.vis_plate(9.3).pose("PLC_VIX_%02d" % (i + 1), PLAN[pl].M(u, v, 0, (53 * i) % 90))
    # commandes ; les lampes d'une piece mobile sont portees par elle
    def pose(code, fam, M, k):
        r = fam.pose(code, M, **k); porteur = r.get("MOBILE")
        for part, o in r.items():
            if part.startswith("LUM_") and part in fam.mouv and porteur: P.attache(o, porteur); PORTES.add(o.name)
    for code, fam, pl, u, v, k in PLA.liste(): pose(code, fam, PLAN[pl].M(u, v), k)
    # commandes rondes a socle : axe 5 degres au-dessus de l'horizontale, passant par le point (u, v) de la tole
    c, s = math.cos(F.INCL), math.sin(F.INCL)
    for code, fam, u, v in (("GAU_033", F.frein(), -319.3, -41.23), ("DRO_006", F.statique(), *TIGE)): pose(code, fam, R.cadre(BAS.p(u, v), (-1, 0, 0), (0, c, s), (0, s, -c)), {})
    P.MOUVEMENTS[:] = [m for m in P.MOUVEMENTS if m["noeud"] not in PORTES]; piv = {m["noeud"]: m["pivot"] for m in P.MOUVEMENTS}
    for n, (pl, nom, c) in PLA.APPUIS.items(): P.note_mouvement(n, "translation", PLAN[pl].n, piv.get(n, (0, 0, 0)), {"RELACHE": 0, nom: c}, True)
    o = objet(tole(PL.coupe(PL.rect(340.6, 370.0, -66.0 + 1.0, -46.2, 1.2, 45), 8.0), (), .2, .2, 9, "etiquette_blanche", z=.2), "PLQ_ETIQUETTE", BAS.M(0, 0), "BAS")
    for n, nom in DEPART.items(): depart(n, nom)
    print("commandes", round(time.time() - T0, 1), flush=True)


# La forme livree doit etre une des positions (valeur 0) : BLEED est livre sur AUTO, FAN sur OFF.
DEPART = {"CEN_042": "AUTO", "CEN_043": "OFF"}


def tourne(n, m, x):
    """Tourne la piece n et ce qu'elle porte de x degres suivant son mouvement m."""
    import controle as C
    D = C.deplacement(m, x); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name in (n, n + "__H") or o.get("attache") == n: o.matrix_world = D @ o.matrix_world


def depart(n, nom):
    m = next(m for m in P.MOUVEMENTS if m["noeud"] == n); x = float(m["positions"][nom]); tourne(n, m, x); m["positions"] = {k: round(float(v) - x, 3) for k, v in m["positions"].items()}


# ------------------------------------------------------------------ positions d'un avion au parc, pour les images seulement (la livraison garde la position 0)
AU_PARC = {"CEN_042": "AUTO", "CEN_043": "OFF", "CEN_044": -40.0, "GAU_033": "ON"}


def au_parc(met=True):
    import controle as C
    from mathutils import Matrix
    import json
    mv = {m["noeud"]: m for m in reversed(P.MOUVEMENTS or json.load(open(Z + "/sortie/mouvements.json", encoding="utf-8")))}
    for n, x in AU_PARC.items():
        m = mv[n]; D = C.deplacement(m, m["positions"][x] if isinstance(x, str) else x)
        for o in bpy.data.objects:
            if o.name in (n, n + "__H") or o.name.startswith(n + "_GRAV"): o.matrix_world = (D if met else D.inverted()) @ o.matrix_world


def images(opt, haut, bas, suffixe=None):
    IM = Z + "/travail/rendus/"; au_parc(True); bpy.context.view_layer.update()
    for h in ([True] if haut else []) + ([False] if bas else []):
        RE.montre(h)
        for o in coll("BAS").objects:
            if "LUM_" in o.name or o.name.endswith("_LUM"): o.hide_render = o.name not in ALLUMES
            if "GRAV" in o.name: o.hide_render = False
            if o.name == "GAU_015_VERRE": o.hide_render = o.name not in ALLUMES      # la page ne se montre que dix secondes apres le poussoir DISPLAY ; au repos on voit l'afficheur gris violet derriere
        for v in opt.split(","):
            f = IM + v + (suffixe or ("_h" if h else "_b")) + ".png"; p = lambda u, w: BAS.p(u, w)
            if v == "oeil": RE.oeil(f, 0, -30, 74)
            elif v == "tout": RE.vise(p(0, 62), f, 1120, -6, 14, 62, BAS)
            elif v == "face_g": RE.face(BAS, -330, 0, 480, f)
            elif v == "face_c": RE.face(BAS, 40, 0, 480, f)
            elif v == "face_d": RE.face(BAS, 400, 0, 380, f)
            elif v == "col_g": RE.face(COL, -525, -10, 380, f)
            elif v == "col_d": RE.face(COL, 525, -10, 380, f)
            elif v == "degivrage": RE.vise(p(-465, 0), f, 300, -18, 22, 44, BAS)
            elif v == "train": RE.vise(p(-240, 0), f, 300, 22, 20, 42, BAS)
            elif v == "gauche": RE.vise(p(-345, -4), f, 420, 14, 20, 56, BAS)
            elif v == "gtc": RE.vise(p(0, 0), f, 330, 16, 20, 42, BAS)
            elif v == "droite": RE.vise(p(390, -5), f, 330, -20, 22, 44, BAS)
            elif v == "dessous_g": RE._camera((13.0, 3.2, -124), (13.2, 4.0, -114.2), 62, d_lum=.3); RE.fait(f)
            elif v == "dessous_d": RE._camera((-13.5, 3.2, -124), (-13.2, 4.0, -114.2), 62, d_lum=.3); RE.fait(f)
    au_parc(False); bpy.context.view_layer.update()


def livre_formes(quoi=(("BAS", "bas"), ("HAUT", "haut"))):
    """Depose les deux formes dans sortie/ : la basse (collection BAS) et la haute (collection HAUT), chacune dans son fichier."""
    for c, n in quoi: f = Z + "/sortie/planche_cotes_%s.blend" % n; bpy.data.libraries.write(f + ".neuf", {coll(c)}, fake_user=True, compress=True); os.replace(f + ".neuf", f); print("depose", f, os.path.getsize(f) // 1024, "Ko", flush=True)


ALLUMES = set()                                          # voyants montres allumes dans les images
# au sol, reseau de bord alimente, train verrouille bas, tout le degivrage sur OFF (couleurs de voyants.json)
SCENES = {"sol": {"GAU_001_LUM", "DRO_004_LUM", "GAU_012_LUM_BLANC", "GAU_003_LUM_BLANC", "GAU_038_LUM_OFF", "GAU_016_LUM_MICRO", "GAU_018_LUM_BLANC", "GAU_019_LUM_MAN", "GAU_020_LUM_OFF", "GAU_021_LUM_BLANC", "GAU_022_LUM_BLANC", "GAU_023_LUM_BLANC", "GAU_024_LUM_OFF", "GAU_025_LUM", "GAU_026_LUM", "GAU_027_LUM", "CEN_040_LUM_NORM", "CEN_045_LUM_VERT", "CEN_046_LUM_BLANC"}}
if __name__ == "__main__":
    # sans option : tout sauf la cuisson, dans l'ordre qui met le plus utile a l'abri d'abord
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; a = a or ["textes", "haut", "range", "volumes", "sauve", "controle", "allume=sol", "images=oeil,gauche,degivrage,train,gtc,droite,col_g"]; opt = dict(x.split("=", 1) for x in a if "=" in x); ALLUMES |= SCENES.get(opt.get("allume", ""), set()); vide(); monte(); B = [o for o in coll("BAS").objects]; n = {}
    for o in B: n[o.name] = tris(o)
    print("TOTAL %d triangles, %d noeuds" % (sum(n.values()), len(B))); print(sorted(n.items(), key=lambda e: -e[1])[:24], flush=True)
    if "range" in a: import serre; serre.range_serre(); print("rangement", round(time.time() - T0, 1), flush=True)
    if "textes" in a: import textes; g = textes.lot(PLAN); g.ecrit(); P.ecrit_mouvements(ZONE); import livre; livre.voyants(ZONE); livre.noms_kit(ZONE); g.pose(os.path.join(Z, "travail", "atlas")); print("gravures", round(time.time() - T0, 1), flush=True)
    if "volumes" in a and not os.path.exists(Z + "/sortie/texture/CKP_PLANCHE_B_ALBD.png"): livre_formes()      # des que des cartes existent, seul cuit.py depose, forme et cartes ensemble
    if "sauve" in a: sauve(Z + "/travail/monte.blend")
    if "images" in opt: MA.habille(); RE.prepare("studio", int(opt.get("ech", 48)))
    if "controle" in a and "images" in opt and "," in opt["images"]: v, r = opt["images"].split(",", 1); images(v, "haut" in a, "bas" in a); opt["images"] = r      # une image d'abord, le controle ensuite
    if "controle" in a: import controle; controle.tout(ZONE); print("controle", round(time.time() - T0, 1), flush=True)
    if "images" in opt: images(opt["images"], "haut" in a, "bas" in a)
    print("fini en %.0f s" % (time.time() - T0), flush=True)
