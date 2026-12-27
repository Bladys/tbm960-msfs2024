# -*- coding: utf-8 -*-
"""Famille « groupe de parc » : noms, planches de texture, commandes et budgets lus par les outils communs."""
NOM, TITRE, RACINE, COLLECTION = "gpu", "Groupe de parc Raystudio GPU TBM SERIES", "SOL", "GROUPE_DE_PARC"
MODULES = "caisse chassis pupitre interieur cable marquages".split()
ATLAS = (("P", "GPU_CAISSE", 4096), ("N", "GPU_CHASSIS", 4096), ("U", "GPU_PUPITRE", 4096))      # planches de texture ; "E" etiquettes, "V" transparents et "L" lumineux n'en ont pas
MINI = dict(P=.09, N=.09, U=.07)                                                  # largeur minimale d'un ilot, en pouces : trois pixels
BUDGET = dict(caisse=22000, chassis=30000, pupitre=19000, interieur=15000, cable=11000, marquages=1500)
CLES = dict(approche=0.0, porte=0.0, cable=0.0, arret=0.0, marche=0.0, selecteur=0.0, sectionneur=0.0, ventilo=0.0)      # toutes de 0 a 1 ; repos : chariot en place, porte fermee, cable range
ANIMS = dict(approche=("GPU_APPROCHE", 180), porte=("GPU_PORTE", 100), cable=("GPU_CABLE", 100), arret=("GPU_ARRET_URGENCE", 10), marche=("GPU_BOUTON_MARCHE", 10), selecteur=("GPU_SELECTEUR", 20), sectionneur=("GPU_SECTIONNEUR", 30), ventilo=("GPU_VENTILATEUR", 60))
GOUV, LIMITES = (), {}
CACHES = {"CABLE_RANGE": lambda e: e["cable"] > 0, "CABLE": lambda e: e["cable"] <= 0, "CABLE_FIXE": lambda e: e["cable"] <= 0, "FICHE": lambda e: e["cable"] <= 0,
          "ECRAN_ATTENTE": lambda e: e["cable"] >= 1, "ECRAN_BRANCHE": lambda e: e["cable"] < 1 or e["selecteur"] > .5, "ECRAN_SERVICE": lambda e: e["cable"] < 1 or e["selecteur"] <= .5}      # cable enroule sur le chariot, ou deroule jusqu'a l'avion
_P = (0, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1)
JEUX = dict(porte=[("porte %.2f" % t, dict(porte=t)) for t in _P], commandes=[("commandes", dict(arret=1, marche=1, selecteur=1, sectionneur=1)), ("ventilateur", dict(ventilo=.3))], cable=[("cable %.2f" % t, dict(cable=t)) for t in (.001, .25, .5, .75, 1)], approche=[("approche %.2f" % t, dict(approche=t)) for t in (0, .02, .05)])
_C = (0, 29, -40)
VUES = dict(G=(_C, (1, .0, .0), 98), D=(_C, (-1, .0, .0), 98), AV=((0, 30, -10), (0, 0, 1), 66), AR=((0, 30, -80), (0, 0, -1), 66), DESSUS=((0, 40, -40), (0, 1, .001), 98), DESSOUS=((0, 10, -40), (0, -1, .001), 98), AVG=(_C, (.75, .35, .9), 104), AVD=(_C, (-.75, .35, .9), 104), ARG=(_C, (.8, .35, -.85), 104), ARD=(_C, (-.8, .35, -.85), 104),
            PHOTO=((3, 25, -16), (.62, .20, 1), 78), PUPITRE=((0, 44, -4), (.12, .35, 1), 30), INTERIEUR=((8, 40, -34), (1, .15, .05), 66), AVION=((-55, 22, -40), (.55, .55, .9), 210))
FINITIONS = {                                                                     # nom : couleur lineaire, rugosite, metal, variations, usure d'arete (couleur, force), crasse, libelle
    "gpu_blanc": ((.780, .788, .815), .38, 0, .015, .04, ((.34, .34, .33), .25), .12, "tôle d'acier, peinture blanche"),
    "gpu_chassis": ((.0190, .0200, .0240), .60, 0, .10, .07, ((.13, .13, .135), .35), .14, "acier, peinture texturée gris anthracite"),
    "gpu_arceau": ((.0085, .0085, .0095), .40, 0, .06, .06, ((.10, .10, .10), .35), .08, "tube d'acier, peinture noire satinée"),
    "gpu_grille": ((.0225, .0225, .0265), .52, 0, .08, .06, ((.10, .10, .11), .30), .14, "lames d'aluminium laquées noir"),
    "gpu_fond": ((.0060, .0060, .0065), .72, 0, .10, .05, ((.02, .02, .02), .1), .10, "intérieur peint en noir mat"),
    "gpu_rouge": ((.600, .0110, .0150), .34, 0, .03, .05, ((.45, .10, .09), .20), .08, "peinture rouge"),
    "gpu_jaune": ((.830, .550, .0080), .36, 0, .03, .05, ((.60, .42, .05), .20), .08, "matière plastique jaune"),
    "gpu_jante": ((.0110, .0110, .0115), .46, 0, .08, .07, ((.16, .16, .16), .40), .18, "jante d'acier peinte en noir"),
    "gpu_moyeu": ((.420, .350, .270), .28, 1, .06, .08, ((.60, .54, .46), .35), .24, "chapeau de moyeu en acier"),
    "gpu_gaine": ((.0120, .0120, .0125), .78, 0, .12, .06, ((.03, .03, .03), .15), .10, "gaine tressée noire du câble"),
    "gpu_traceur": ((.560, .0120, .0140), .70, 0, .08, .05, ((.40, .05, .05), .1), .10, "fil traceur rouge de la gaine"),
    "gpu_tole_int": ((.430, .440, .450), .40, .2, .04, .06, ((.55, .55, .55), .25), .18, "tôle zinguée de l'intérieur"),
    "gpu_transfo": ((.060, .058, .056), .44, .5, .12, .08, ((.26, .25, .24), .35), .22, "tôles magnétiques vernies"),
    "gpu_bobinage": ((.270, .105, .032), .34, .35, .12, .08, ((.45, .22, .10), .25), .20, "bobinage de cuivre émaillé"),
    "gpu_isolant": ((.600, .560, .420), .55, 0, .06, .06, ((.55, .52, .42), .1), .15, "papier isolant du transformateur"),
    "gpu_carte": ((.0080, .0750, .0300), .42, 0, .10, .06, ((.10, .20, .12), .1), .08, "circuit imprimé"),
    "gpu_barre": ((.560, .300, .170), .30, 1, .08, .08, ((.72, .46, .32), .3), .20, "barre de cuivre"),
    "glace_claire": ((.500, .510, .520), .05, 0, 0, .01, ((.6, .6, .6), 0), .02, "glace de feu incolore"),
    "glace_rouge": ((.450, .0080, .0080), .10, 0, 0, .01, ((.5, .1, .1), 0), .02, "glace rouge"),
    "glace_ambre": ((.750, .300, .0100), .10, 0, 0, .01, ((.7, .4, .1), 0), .02, "glace ambre"),
    "lumiere_blanche": ((.900, .920, .950), .30, 0, 0, .02, ((.9, .9, .9), 0), .02, "diodes blanches"),
    "lumiere_rouge": ((.900, .060, .030), .30, 0, 0, .02, ((.9, .1, .1), 0), .02, "diodes rouges"),
    "lumiere_ambre": ((.950, .420, .030), .30, 0, 0, .02, ((.9, .5, .1), 0), .02, "diodes ambre"),
    "lumiere_verte": ((.050, .800, .130), .30, 0, 0, .02, ((.1, .8, .2), 0), .02, "voyant vert"),
}
GRAIN = {"gpu_blanc": ("grain", .20, .0012), "gpu_chassis": ("grain", .055, .0026), "gpu_arceau": ("grain", .16, .0008), "gpu_grille": ("grain", .10, .0014), "gpu_gaine": ("tresse", .085, .0060), "gpu_traceur": ("tresse", .085, .0060), "gpu_jante": ("grain", .10, .0014), "gpu_isolant": ("grain", .12, .0020)}
ARRONDI = {"gpu_blanc": .035, "gpu_chassis": .04, "gpu_arceau": .04, "gpu_grille": .02, "gpu_gaine": .02, "gpu_traceur": .02, "gpu_carte": .01, "gpu_barre": .02, "gpu_tole_int": .025, "gpu_bobinage": .02}

# ------------------------------------------------------------------ materiaux transparents et lumineux, export pour MSFS 2024
GLACES = {"glace_claire": ("TBM960_GLACE_FEUX", (.90, .92, .94), .14), "glace_rouge": ("TBM960_GPU_GLACE_ROUGE", (.45, .008, .008), .72), "glace_ambre": ("TBM960_GPU_GLACE_AMBRE", (.78, .31, .010), .70)}
# nom de la matiere, teinte, luminance en candelas par metre carre : diodes de feux 12 000 a 40 000, voyant 2 500, dalle d'ecran 450 [E]
LUMIERES = {"lumiere_blanche": ("TBM960_GPU_FEU_BLANC", (.93, .95, 1.0), 40000.0), "lumiere_rouge": ("TBM960_GPU_FEU_ROUGE", (1.0, .05, .03), 12000.0), "lumiere_ambre": ("TBM960_GPU_FEU_AMBRE", (1.0, .42, .03), 14000.0),
            "lumiere_verte": ("TBM960_GPU_VOYANT", (.05, 1.0, .16), 2500.0), "ecran": ("TBM960_GPU_ECRAN", (.030, .050, .085), 60.0)}
LUISANCE = 450.0                                                                  # pages de l'ecran : image lumineuse, candelas par metre carre
import cotes_gpu as _G
MODELES = {"TBM960_GROUPE_PARC": dict(cote="", seuils=(60, 26, 10, 3.2, 0), place=_G.VERS_AVION)}      # place : le chariot est dessine dans son repere, un noeud fixe le porte a cote de l'avion
TOUJOURS = ("approche",)
# ------------------------------------------------------------------ niveaux eloignes : le chariot n'apparait que sur demande, il peut garder plus de triangles que les pieces de l'avion
NIV = dict(petit=(0, .5, 1.6, 5, 14), surface=(0, .2, 1.6, 12, 120), arete=(0, 2.0, 5.0, 11, 26), mini=(1, .42, .13, .036, .007))
REGLAGES = ((("ETIQUETTE_GPU_LOGO", "ETIQUETTE_GPU_SERIE", "ETIQUETTE_GPU_BANDE", "ETIQUETTE_GPU_PUISSANCE", "ETIQUETTE_GPU_ECRAN"), dict(loin=4)),
            (("ETIQUETTE_GPU_TRIANGLE", "ETIQUETTE_GPU_ARRIVEE", "ETIQUETTE_GPU_PLAQUE", "ETIQUETTE_GPU_DANGER", "ETIQUETTE_GPU_ARRET_", "ETIQUETTE_GPU_TXT_URGENCE", "ETIQUETTE_GPU_SELECTEUR", "ETIQUETTE_GPU_LEVAGE", "ETIQUETTE_GPU_CROCHET", "ETIQUETTE_GPU_PICTO", "ETIQUETTE_GPU_FICHE_NOM", "ETIQUETTE_GPU_ARRIMAGE", "ETIQUETTE_GPU_CHARGE"), dict(loin=2)),
            (("INT_CAISSON", "INT_CLOISON", "INT_CAPOT_AV", "INT_COFFRET", "CHASSIS_PLATEAU", "CHASSIS_DESSOUS"), dict(niv=5, part1=1.0, part2=.6, part3=.35, part4=.2)), (("INT_",), dict(garde=.55, niv=3)),
            (("ROUE_AR_G_PAVES", "ROUE_AR_D_PAVES", "ROUE_AV_G_PAVES", "ROUE_AV_D_PAVES"), dict(part1=.62)), (("ROUE_AR_G_PNEU", "ROUE_AR_D_PNEU", "ROUE_AV_G_PNEU", "ROUE_AV_D_PNEU"), dict(part1=.6, part2=.34, part3=.14, petit2=0.0, surface2=0.0, petit3=0.0, surface3=0.0)), (("ROUE_",), dict(part2=.16, part3=.05)),
            (("CABLE_ENROULE_TIRETS", "CABLE_DEROULE_TIRETS", "CABLE_SOUPLE_TIRETS"), dict(part1=.62, part2=.34, petit2=0.0, surface2=0.0)), (("CABLE_ENROULE", "CABLE_DEROULE", "CABLE_SOUPLE"), dict(part1=.6, part2=.30, part3=.12, petit2=0.0, surface2=0.0, petit3=0.0, surface3=0.0)), (("FICHE_",), dict(part2=.2, part3=.08)),
            (("CAISSE_GRILLE", "PUPITRE_GRILLE", "CAISSE_LAMES"), dict(part2=.5, part3=.25, petit2=0.0, surface2=0.0, petit3=0.0, surface3=0.0)), (("ARCEAU_TUBE",), dict(part2=.24, part3=.10, part4=.03)),
            (("CAISSE_FLANC", "CAISSE_PORTE_G", "CAISSE_PANNEAU_D", "CAISSE_TOIT", "CAISSE_CAPOT_TOIT", "CAISSE_MONTANT", "CAISSE_COIN", "CAISSE_QUART", "CAISSE_BANDE", "PUPITRE_FACADE", "PUPITRE_POCHE", "PUPITRE_ARRIERE", "CHASSIS_JUPE", "CHASSIS_PARECHOC", "CHASSIS_GARDE_BOUE"), dict(part2=.24, part3=.09, part4=.02, petit3=0.0, surface3=0.0)))


def _bande(x0, x1, yc, ac, R, r, n, flanc=0):
    """pneu vu de loin : bande de roulement et deux epaules, n cotes ; flanc = +1 ou -1 : un disque ferme aussi le cote exterieur."""
    import numpy as np
    t = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n; k = 1 / np.cos(np.pi / n) ** .5; c = lambda x, q, i: (x, yc + q * k * np.sin(t[i % n]), ac + q * k * np.cos(t[i % n])); b = .16 * (x1 - x0); L = []
    for i in range(n):
        m = (t[i] + np.pi / n); u = np.array([0, np.sin(m), np.cos(m)])
        for xa, ra, xb, rb in ((x0, r, x0 + b, R), (x0 + b, R, x1 - b, R), (x1 - b, R, x1, r)): L.append(([c(xa, ra, i), c(xb, rb, i), c(xb, rb, i + 1), c(xa, ra, i + 1)], tuple(np.array([(xa + xb) / 2, yc, ac]) + u * R)))
    if flanc: x = x1 if flanc > 0 else x0; P = [c(x, r, i) for i in range(n)]; L.append((P if flanc > 0 else P[::-1], (x, yc + .8 * r, ac)))
    out = []
    for P, q in L:                                                               # sens direct vu de dehors
        P = np.array(P, float); v = np.cross(P[1] - P[0], P[2] - P[0]); d = P.mean(0) - np.array([(x0 + x1) / 2, yc, ac]); out.append((P if v @ d > 0 else P[::-1], q))
    return out


def _pneu(x0, x1, yc, ac, R, r, s): return lambda q: None if q < 2 else _bande(x0, x1, yc, ac, R, r, {2: 28, 3: 16}.get(q, 10), s if q > 3 else 0)
def _fond(P, q): return lambda n: None if n < 2 else [(P, q)]      # de loin, un fond noir ferme le trou d'une grille : l'interieur n'y est plus
LOINTAINS = {"ROUE_AR_G_PAVES": _pneu(14.9, 21.96, 11.89, -67.05, 11.88, 10.7, 1), "ROUE_AR_D_PAVES": _pneu(-21.96, -14.9, 11.89, -67.05, 11.88, 10.7, -1), "ROUE_AV_G_PAVES": _pneu(14.67, 21.31, 9.45, -11.93, 9.44, 8.4, 1), "ROUE_AV_D_PAVES": _pneu(-21.31, -14.67, 9.45, -11.93, 9.44, 8.4, -1),
             "CAISSE_MANCHON_G": _fond([(13.45, 26.3, -46.9), (13.45, 26.3, -78.3), (13.45, 46.3, -78.3), (13.45, 46.3, -46.9)], (13.6, 40, -70)), "CAISSE_MANCHON_D": _fond([(-13.45, 26.3, -46.9), (-13.45, 46.3, -46.9), (-13.45, 46.3, -78.3), (-13.45, 26.3, -78.3)], (-13.6, 40, -70)),
             "INT_FILTRE_AR": _fond([(-9.6, 36.4, -79.3), (-9.6, 50.4, -79.3), (9.6, 50.4, -79.3), (9.6, 36.4, -79.3)], (0, 43, -79)), "INT_PLENUM": _fond([(-8.2, 54.4, -46.5), (8.2, 54.4, -46.5), (8.2, 54.4, -64.1), (-8.2, 54.4, -64.1)], (0, 49, -70))}
for _n in ("ROUE_AR_G", "ROUE_AR_D", "ROUE_AV_G", "ROUE_AV_D"):
    for _m in ("_PNEU", "_JANTE", "_CHAPEAU"): LOINTAINS[_n + _m] = lambda q: [] if q > 3 else None
SEPARES = {"BOUTON_ARRET": ("PUPITRE_ARRET_BP", "ETIQUETTE_GPU_PICTO_ARRET")}     # zone de clic a part


def POINTS_DE_VUE():
    """points d'ou le chariot peut etre vu (pouces, son repere) : dome a 2,6 m et a 1,5 m, pupitre et flanc ouvert vus de pres ; jamais sous le sol."""
    import numpy as np
    def dome(n, r, c, bas=3.0):
        i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - i / n * 1.02; s = np.sqrt(np.clip(1 - z * z, 0, 1)); P = np.stack([c[0] + r[0] * s * np.cos(ph), c[1] + r[1] * z, c[2] + r[2] * s * np.sin(ph)], 1); P[:, 1] = np.maximum(P[:, 1], bas); return P
    loin = np.vstack([dome(130, (104, 90, 118), (0, 20, -40)), dome(110, (52, 62, 72), (0, 16, -40))]); g = np.linspace(-1, 1, 5)
    pupitre = np.array([(x * 16, 50 + 9 * y, 14 + 8 * z) for x in g for y in g for z in (0, 1)]); flanc = np.array([(30 + 14 * z, 34 + 15 * y, -34 + 26 * x) for x in g for y in g for z in (0, 1)]); arriere = np.array([(x * 18, 30 + 14 * y, -104 - 14 * z) for x in g for y in g[::2] for z in (0, 1)])
    t = np.linspace(0, 2 * np.pi, 28, endpoint=False); ras = np.vstack([np.stack([r * np.cos(t), np.full(28, h), -40 + 1.15 * r * np.sin(t)], 1) for r, h in ((100, 4.0), (66, 9.0))])      # au ras du sol
    P = np.vstack([loin, ras, pupitre, arriere]); C = np.vstack([dome(90, (150, 70, 90), (-70, 6, -50)), dome(60, (60, 40, 50), (-125, 14, -50))]); return [({}, P), (dict(porte=1.0, arret=1.0, marche=1.0, selecteur=1.0, sectionneur=1.0), np.vstack([P, flanc])), (dict(cable=.35), C), (dict(cable=.62), C), (dict(cable=1.0), np.vstack([P, C]))]

LUISANTES = ("gpu_ecran_attente", "gpu_ecran_branche", "gpu_ecran_service")       # pages de l'ecran : elles eclairent
FICHIER = "TBM960_GROUPE_PARC.blend"
CAMERA = ((3.6, -.2, 1.55), (0, -1.0, .62), 40, (0, -1.0, .55), 1.7)              # vue d'ouverture du fichier Blender


def GROUPE_VISIONNEUR(n, o):
    """groupe de la liste des pieces, dans le visionneur."""
    m = str(o.get("module", "")); return {"caisse": "PARC_CAISSE", "chassis": "PARC_CHASSIS", "pupitre": "PARC_PUPITRE", "interieur": "PARC_INTERIEUR", "cable": "PARC_CABLE"}.get(m) or next((g for d, g in (("ETIQUETTE_GPU_FICHE", "PARC_CABLE"), ("ETIQUETTE_GPU_PLAQUE", "PARC_INTERIEUR"), ("ETIQUETTE_GPU_DANGER", "PARC_INTERIEUR"), ("ETIQUETTE_GPU_ARRIMAGE", "PARC_CHASSIS"), ("ETIQUETTE_GPU_PNEUS", "PARC_CHASSIS"), ("ETIQUETTE_GPU_TXT", "PARC_PUPITRE"), ("ETIQUETTE_GPU_PICTO", "PARC_PUPITRE"), ("ETIQUETTE_GPU_ECRAN", "PARC_PUPITRE"), ("ETIQUETTE_GPU_CROCHET", "PARC_PUPITRE"), ("ETIQUETTE_GPU_ARRET", "PARC_PUPITRE"), ("ETIQUETTE_GPU_SELECTEUR", "PARC_PUPITRE")) if n.startswith(d)), "PARC_CAISSE")


PEAUX_VISIONNEUR = ("CAISSE_PORTE_G", "CAISSE_PANNEAU_D", "CAISSE_FLANC_", "CAISSE_QUART_", "CAISSE_TOIT", "ETIQUETTE_GPU_LOGO", "ETIQUETTE_GPU_SERIE", "ETIQUETTE_GPU_PUISSANCE", "ETIQUETTE_GPU_BANDE", "CAISSE_VIS", "CAISSE_CHARNIERE", "CAISSE_GRILLE", "CAISSE_ENCADREMENT", "CAISSE_GACHE", "CAISSE_FENTE_TOIT", "CAISSE_LAMES_TOIT", "CAISSE_BOUCHON", "CAISSE_CAPOT_TOIT", "CAISSE_TRAPPE_D"); GROUPES_PEAUX = ("PORTE", "LOQUET", "VERIN_CORPS", "VERIN_TIGE")      # tolerie que le visionneur sait retirer
