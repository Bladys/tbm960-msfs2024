# -*- coding: utf-8 -*-
"""construit.py : toute la zone plafond. Options apres -- : gravures (range les textures et pose les textes), livre (enregistre le travail), controle, cuit ou cuit2048 (textures puis forme basse finie), v:<vue> (images), petit, bas."""
import os, sys, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forme import *
import superieur as S, plafonnier as F, disj as DJ, voute as V, rendu as RE, controle
ARG = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; Z = "plafond"; T0 = time.time(); TR = dossier(Z, "travail"); IM = dossier(Z, "travail", "vues"); SO = dossier(Z, "sortie")
dit = lambda *a: print("[%4.0f s]" % (time.time() - T0), *a, flush=True)


# position au parc : la forme livree est celle-la (elle vaut 0 dans mouvements.json)
PARC = {"SUP_002": "OFF", "SUP_006": "MINI", "SUP_035": "OFF", "SUP_033": "STBY", "DIS_001": "NORM", **{"SUP_%03d" % k: "OFF" for k in (3, 4, 5, 7, 8, 12, 13, 14, 17, 20, 21)}}


def au_parc():
    """Tourne chaque commande dans sa position au parc et recompte ses positions depuis elle."""
    for m in P.MOUVEMENTS:
        k = PARC.get(m["noeud"]); x = m["positions"].get(k, 0) if k else 0
        if not x: continue
        T = controle.deplacement(m, x); n = m["noeud"]; m["positions"] = {a: round(v - x, 3) for a, v in m["positions"].items()}
        for o in bpy.data.objects:
            if o.name == n or o.name.startswith(n + "__") or o.get("attache") == n or o.name == n + "_GRAV": o.matrix_world = T @ o.matrix_world


# pixels par mm relatifs : moins pour les grands creux unis et les dessous, tout pour ce qu'on lit et qu'on touche
DENS = {"SUP_FONDS": .2, "DIS_PLAQUE": .75, "DIS_COFFRET": .5, "DIS_BANDE": .85, "SUP_026": .72, "SUP_024_FIXE": .5, "SUP_025_FIXE": .5, "SUP_030_01_FIXE": .65, "SUP_030_02_FIXE": .65, "SUP_028_FIXE": .8, "SUP_029_FIXE": .8, "SUP_027_FIXE": .5, "SUP_033_FIXE": .6, "SUP_035_FIXE": .6, "SUP_030_01": .8, "SUP_030_02": .8, "SUP_OUVERTURE_01": .4, "SUP_OUVERTURE_02": .4, "DRO_010": .6}

# ce qui allume chaque voyant
RETRO = "retroeclairage du panneau : s'allume avec le reglage INT LIGHTS / PANEL"
ALLUME = {"SUP_001_LUM": RETRO, "SUP_009_LUM": RETRO, "SUP_010_LUM": RETRO, "SUP_019_LUM": RETRO, "SUP_016_LUM_BLEU": "IGNITION en AUTO", "SUP_016_LUM_VERT": "IGNITION en ON", "SUP_018_LUM_BLEU": "FUEL SEL en AUTO", "SUP_018_LUM_VERT": "FUEL SEL en MAN", "SUP_023_LUM": "clignote quand la balise de detresse emet (TEST ou ON)",
          "SUP_024_LUM": "projecteur de secours, intensite reglee par la molette SUP_027", "SUP_025_LUM": "projecteur de secours, intensite reglee par la molette SUP_027", "SUP_028_LUM": "plafonnier du poste gauche : appui sur la lampe", "SUP_029_LUM": "plafonnier du poste droit : appui sur la lampe", "DRO_010_LUM": "reglette des disjoncteurs : poussoir CB LIGHT de la planche"}


def construit(textes=True):
    vide(); F.finitions(); S.tout(); dit("panneau superieur"); F.tout(); dit("plafond"); DJ.tout(); dit("disjoncteurs"); g = G.Lot(Z); S.gravures(g); F.gravures(g); DJ.gravures(g)
    for v in P.VOYANTS: v["allume"] = ALLUME.get(v["noeud"], ""); v["allume"] or print("voyant sans explication :", v["noeud"])
    for o in coll("BAS").objects:
        if o.name in DENS: o["densite"] = DENS[o.name]
    for o in coll("BAS").objects:                        # anneaux lumineux des poussoirs : 0,07 mm au-dessus de la bague, sinon ils scintillent
        if "_LUM" in o.name and o.name[:7] in ("SUP_001", "SUP_009", "SUP_010", "SUP_016", "SUP_018", "SUP_019"): o.matrix_world = o.matrix_world @ Matrix.Translation((0, 0, .00004))
    g.ecrit(); au_parc(); P.ecrit_mouvements(Z); return g


def bilan():
    n = {}
    for o in coll("BAS").objects:
        k = "disjoncteurs" if o.name.startswith("DIS") else ("gravures" if "GRAV" in o.name else ("panneau" if (R.PLANS["superieur"].uv(R_h(o))[1] < 80 and o.matrix_world.translation.y * 0 == 0 and o.name[:7] in PAN) else "plafond")); n[k] = n.get(k, 0) + tris(o)
    print("triangles :", n, "total", sum(n.values()), " formes hautes", sum(tris(o) for o in coll("HAUT").objects))


PAN = {"SUP_%03d" % i for i in range(1, 24)} | {"SUP_PAN", "SUP_ELT"}
R_h = lambda o: (lambda t: np.array([t.x, t.z, -t.y]) / .0254)(o.matrix_world.translation)


def cache_lum(allume=()):
    for o in coll("BAS").objects:
        if "_LUM" in o.name: o.hide_render = o.name not in allume


# vues : nom -> fonction(fichier)
def plafond_essai():
    """Garniture d'essai percee (images de la zone seule)."""
    pts = [(12.8, -172), (12.8, -131.8), (-12.8, -131.8), (-12.8, -172)]; T = []; f = lambda x, a: np.array([x, float(V.y_plafond(x, a)), a])
    # contour avant : bord de la tole bombee
    pl = R.PLANS["superieur"]; av = [pl.p(u, 60.8, 1.0) for u in np.linspace(284, -280, 40)]; c = [(-12.8, -172), (12.8, -172)] + [(p[0], p[2]) for p in av[::-1]]; c = [(x, -y) for x, y in c]
    for k in V.PLACES:
        Q = V.contour_H(k, .3 if k != "SUP_026" else .3); T.append([(p[0], -p[2]) for p in Q])
    c = np.array(c); c = c if aire(c) > 0 else c[::-1]; V2, F_ = peau(c, T, (1.0, 1.0), ecart=.3); W = Piece().ajoute([f(x, -y) for x, y in V2], [tuple(reversed(g_)) for g_ in F_], [[(0.0, 0.0)] * 3 for _ in F_], "garniture_creme"); o = objet(W, "ESSAI_PLAFOND", None, "ESSAI"); n = o.data.polygons[0].normal
    if n.z > 0: o.data.flip_normals()
    return o


def vues(q, noms=None, taille=(1280, 720), ech=48, suff=""):
    B = R.PLANS["superieur"]; MA.habille(); RE.prepare("studio", ech, taille); RE.montre(q == "haut"); cache_lum()
    for o in coll("BAS").objects:
        if "GRAV" in o.name: o.hide_render = False
    d = lambda n: os.path.join(IM, n + "_" + q + suff + ".png"); ce = lambda x, a: V.cadre_plafond(x, a); dessous = lambda x, a, f, ec, cap=0, s=0, ch=34: RE._camera(ce(x, a)[0] + (ce(x, a)[3] * math.cos(math.radians(cap)) * math.cos(math.radians(s)) + ce(x, a)[1] * math.sin(math.radians(cap)) * math.cos(math.radians(s)) + ce(x, a)[2] * math.sin(math.radians(s))) * ec / 25.4, ce(x, a)[0], ch, haut=ce(x, a)[2], d_lum=ec * .001) and RE.fait(f)
    L = {"panneau_g": lambda: RE.face(B, -190, 29, 200, d("panneau_g")), "panneau_c": lambda: RE.face(B, 0, 29, 210, d("panneau_c")), "panneau_d": lambda: RE.face(B, 190, 29, 210, d("panneau_d")), "panneau": lambda: RE.vise(B.p(0, 28), d("panneau"), 640, -8, 14, 52, B),
         "elec": lambda: RE.vise(B.p(-5, 30), d("elec"), 260, -18, 24, 40, B), "moteur": lambda: RE.vise(B.p(105, 30), d("moteur"), 240, -20, 22, 40, B), "elt": lambda: RE.vise(B.p(228, 30), d("elt"), 190, -16, 20, 42, B),
         "oxygene": lambda: dessous(-2.5, -137.0, d("oxygene"), 260, -30, 24, 36), "bouche": lambda: dessous(-6.9, -138.7, d("bouche"), 260, -20, 26, 30), "molette": lambda: dessous(-.3, -148.3, d("molette"), 200, -28, 10, 34), "projecteur": lambda: dessous(7.85, -153.0, d("projecteur"), 300, -20, -26, 32), "plafond": lambda: dessous(0, -146, d("plafond"), 620, 0, 4, 62), "ouvertures": lambda: dessous(0, -138.5, d("ouvertures"), 330, 6, 16, 44),
         "disj": lambda: RE.vise(R.PLANS["disj_plaque"].p(4, 14), d("disj"), 620, -8, 9, 28, R.PLANS["disj_plaque"]), "disj_haut": lambda: RE.vise(DJ.BN.p(-20, -6), d("disj_haut"), 260, -24, 14, 34, DJ.BN), "tie": lambda: RE.vise(DJ.BN.p(-74, 4), d("tie"), 150, -20, 20, 40, DJ.BN), "disj_coin": lambda: RE.vise(DJ.BN.p(45, -4), d("disj_coin"), 210, 22, 16, 38, DJ.BN), "garde": lambda: RE.vise(B.p(71, 30), d("garde"), 130, -40, 15, 40, B), "barre": lambda: RE.vise(B.p(0, 30), d("barre"), 210, -46, 12, 44, B), "disj_pres": lambda: RE.vise(R.PLANS["disj_plaque"].p(30, 40), d("disj_pres"), 200, -24, 16, 36, R.PLANS["disj_plaque"]),
         "oeil_haut": lambda: RE.oeil(d("oeil_haut"), 14, 34, 78), "oeil_droite": lambda: RE.oeil(d("oeil_droite"), 78, -30, 60)}
    for k in (noms or L):
        if k in L: L[k]()


def travail():
    """Etat du moment pour l'assemblage : forme basse et forme haute, avec leurs finitions."""
    for n in ("ESSAI_PLAFOND",):
        o = bpy.data.objects.get(n)
        if o: o.hide_render = True
    sauve(os.path.join(SO, "plafond_bas.blend"))


def ouvre(*noms):
    """Met des commandes hors du repos pour une image (gardes ouvertes, disjoncteur tire) ; rend de quoi les remettre."""
    D_ = []
    for n, k in noms:
        for m in P.MOUVEMENTS:
            if m["noeud"] == n:
                T = controle.deplacement(m, m["positions"][k])
                for o in bpy.data.objects:
                    if o.name == n or o.name.startswith(n + "__") or o.get("attache") == n or o.name == n + "_GRAV": D_.append((o, o.matrix_world.copy())); o.matrix_world = T @ o.matrix_world
    return D_


def remet(D_):
    for o, M in D_: o.matrix_world = M


def cuit(taille):
    """Cuisson, matiere unique, enregistrement des deux formes."""
    import cuire
    e = bpy.data.objects.get("ESSAI_PLAFOND")
    if e: bpy.data.objects.remove(e)
    sauve(os.path.join(SO, "plafond_haut.blend")); dit("forme haute enregistree"); cuire.zone(Z, taille=taille); dit("cuisson faite"); finalise(Z); MA.texturee("CKP_PLAFOND", dossier(Z, "sortie", "texture")); sauve(os.path.join(TR, "cuit.blend"))
    for o in list(coll("HAUT").objects): bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True); sauve(os.path.join(SO, "plafond_bas.blend")); dit("forme basse texturee enregistree")


def constat():
    """Facettes visibles en plein jour, carte de normales comprise, et defauts de livraison (memes controles que le socle, sans second passage)."""
    import livraison as LI
    try:
        B_ = list(coll("BAS").objects); O = [o for o in B_ if not o.name.endswith(("_GRAV", "_GRAVURES")) and "LUM_" not in o.name and not o.name.endswith("_LUM")]; f = os.path.join(dossier(Z, "sortie", "texture"), "CKP_PLAFOND_NORM.png")
        r = controle.facettes(O, cartes={"CKP_PLAFOND": controle._pixels(f)} if os.path.exists(f) else {}); dit("facettes de plus de 3 degres : %d pieces, %.2f m d'aretes" % (len(r), sum(v["mm"] for v in r.values()) / 1000))
        for k, v in list(r.items())[:20]: print("    %-24s %6d mm (%3.0f %%), pire %4.1f deg, %4d aretes ; %s" % (k, v["mm"], 100 * v["part"], v["pire"], v["aretes"], v["places"][:2]))
        L = LI.defauts(Z, B_); dit("defauts de livraison : %d" % len(L)); [print("    -", t[:500]) for t in L]
    except Exception:
        import traceback; traceback.print_exc()


if __name__ == "__main__":
    g = construit(); bilan()
    if {"gravures", "controle", "cuit", "cuit2048"} & set(ARG): range_textures(marge=8, taille=4096); g.pose(); dit("textures rangees, gravures posees")
    if "livre" in ARG: travail()
    if "controle" in ARG: controle.tout(Z); dit("controle fait")
    if "cuit" in ARG or "cuit2048" in ARG: cuit(4096 if "cuit" in ARG else 2048)
    if {"controle", "cuit", "cuit2048"} & set(ARG): constat()
    # v:nom : image 1280 x 720 ; v:nom- : petite image de controle ; + a la fin : gardes ouvertes et disjoncteurs tires
    plafond_essai(); N = [a[2:] for a in ARG if a.startswith("v:")]; q = "bas" if {"bas", "cuit", "cuit2048"} & set(ARG) else "haut"
    for ouvert in (False, True):
        S_ = ouvre(("SUP_015", "OUVERTE"), ("DIS_002", "OUVERTE"), ("SUP_034", "OUVERTE"), ("DIS_007", "TIRE"), ("DIS_010", "TIRE")) if ouvert and any("+" in n for n in N) else []
        for petit in (False, True):
            L_ = [n.strip("+-") for n in N if ("+" in n) == ouvert and ("-" in n or "petit" in ARG) == petit]
            if "disj" in L_ and not petit: L_.remove("disj"); vues(q, ["disj"], (1080, 1080), 48, suff="_ouvert" if ouvert else "")      # panneau entier : image carree
            if L_: vues(q, L_, *(((960, 540), 20) if petit else ((1280, 720), 48)), suff="_ouvert" if ouvert else ""); dit("vues " + " ".join(L_))
        remet(S_)
    if "sauve" in ARG: sauve(os.path.join(TR, "essai.blend"))
    dit("fini")
