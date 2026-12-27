# -*- coding: utf-8 -*-
"""Famille « groupe de parc Guinault GB2/3 » : noms, planches de texture, commandes et budgets lus par les outils communs."""
NOM, TITRE, RACINE, COLLECTION = "gb23", "Groupe de parc Guinault GB2/3", "SOL", "GROUPE_DE_PARC"
MODULES = "carrosserie chassis moteur pupitre cable marquages".split()
ATLAS = (("P", "GB23_CARROSSERIE", 4096), ("N", "GB23_MECANIQUE", 4096))          # planches de texture ; "E" etiquettes (4096), "V" transparents et "L" lumineux n'en ont pas
MINI = dict(P=.05, N=.045)                                                        # largeur minimale d'un ilot, en pouces : trois pixels
BUDGET = dict(carrosserie=12000, chassis=17000, moteur=19500, pupitre=12500, cable=12000, marquages=1000)
CLES = dict(approche=0.0, capot=0.0, timon=0.0, cable=0.0, cle=0.0, dc=0.0, ac=0.0, reset=0.0, arret=0.0, v_dc=0.0, a_dc=0.0, v_ac=0.0, hz=0.0, ventilo=0.0, vibre=0.0, allume=0.0)
# toutes de 0 a 1 ; repos : chariot en place, capot ferme, timon dresse, cable range, moteur arrete, aiguilles a gauche. cle : 0 arret, .5 contact, 1 demarrage. allume (sans animation) : 1 = voyants allumes, pour les images
ANIMS = dict(approche=("GPU_APPROCHE", 180), capot=("GPU_CAPOT", 100), timon=("GPU_TIMON", 80), cable=("GPU_CABLE", 100), cle=("GPU_CLE", 20), dc=("GPU_BOUTON_28VDC", 10), ac=("GPU_BOUTON_400HZ", 10), reset=("GPU_RESET", 10), arret=("GPU_ARRET_URGENCE", 10),
             v_dc=("GPU_AIGUILLE_VDC", 100), a_dc=("GPU_AIGUILLE_ADC", 100), v_ac=("GPU_AIGUILLE_VAC", 100), hz=("GPU_AIGUILLE_HZ", 100), ventilo=("GPU_VENTILATEUR", 60), vibre=("GPU_VIBRATION", 20))
GOUV, LIMITES = (), {}
CACHES = {g: (lambda e: e["allume"] < .5) for g in ("VOYANT_DC", "VOYANT_AC", "VOYANT_TENSION", "VOYANT_FREQUENCE")}; CACHES["VOYANT_SURCHARGE"] = lambda e: e["allume"] < 1.5      # surcharge : eteinte en marche normale
_P = (0, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1)
JEUX = dict(capot=[("capot %.2f" % t, dict(capot=t, timon=1.0)) for t in _P], timon=[("timon %.2f" % t, dict(timon=t)) for t in _P], commandes=[("commandes", dict(cle=1, dc=1, ac=1, reset=1, arret=1, v_dc=1, a_dc=1, v_ac=1, hz=1)), ("mi-course", dict(cle=.5, v_dc=.5, a_dc=.5, v_ac=.5, hz=.5)), ("moteur", dict(ventilo=.3, vibre=.25)), ("moteur 2", dict(ventilo=.7, vibre=.75))],
            cable=[("cable %.2f" % t, dict(cable=t)) for t in (0, .02, .05, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9, 1)], approche=[("approche %.2f" % t, dict(approche=t, timon=1.0)) for t in (0, .02, .05)])
_C = (0, 16.0, 0)
VUES = dict(G=(_C, (1, .0, .0), 58), D=(_C, (-1, .0, .0), 58), AV=((0, 16, 0), (0, 0, 1), 34), AR=((0, 16, 0), (0, 0, -1), 34), DESSUS=((0, 16, 0), (0, 1, .001), 58), DESSOUS=((0, 8, 0), (0, -1, .001), 58),
            PHOTO=((0, 15.5, 0), (-.80, .42, .46), 62), FOURNI=((0, 15.5, 0), (-.74, .47, .50), 62), FOURNI_AR=((0, 15.5, -2), (.62, .47, -.66), 60), AVG=(_C, (.72, .36, .62), 62), ARD=(_C, (-.66, .40, -.66), 62),
            PUPITRE=((-7.5, 23.3, -3.4), (-.72, .69, .10), 16), MOTEUR=((0, 13, 9), (-.70, .40, .55), 30), MOTEUR_G=((0, 13, 9), (.72, .40, .50), 30), SOUS_PUPITRE=((-3, 11, -4), (-1, .10, .25), 22), ARRIERE=((0, 21, -24), (.18, .30, -1), 32), BATTERIE=((0, 11, -19), (-.75, .28, -.60), 24),
            ROUE=((-10.4, 5.9, -10.4), (-1, .15, .2), 15), AVANT=((0, 9, 21), (-.55, .20, .80), 22), TIMON=((0, 22, 18), (-.40, .25, .87), 26), BAC_G=((9.4, 18, -3.7), (.80, .55, .15), 22), AVION=((0, 20, -52), (.75, .50, .55), 150), AVION_BAS=((0, 14, -60), (.80, .12, .55), 130))
FINITIONS = {                                                                     # nom : couleur lineaire, rugosite, metal, variations (couleur, rugosite), usure d'arete (couleur, force), crasse, libelle
    "gb_jaune": ((.870, .520, .0045), .34, 0, .018, .05, ((.36, .35, .33), .22), .12, "tôle d'acier, peinture poudre jaune Guinault"),
    "gb_jaune_int": ((.800, .470, .0050), .42, 0, .03, .06, ((.34, .33, .31), .28), .22, "intérieur de tôle, même peinture jaune"),
    "gb_noir": ((.0060, .0075, .0110), .40, 0, .06, .06, ((.10, .10, .105), .32), .10, "tôle peinte en noir satiné (pupitre)"),
    "gb_sombre": ((.0145, .0170, .0235), .52, 0, .08, .06, ((.13, .13, .14), .35), .14, "acier peint gris très sombre"),
    "gb_bleu": ((.0075, .0290, .1300), .38, 0, .04, .06, ((.045, .085, .23), .22), .12, "polyéthylène bleu de la caisse de batterie"),
    "gb_gris": ((.255, .285, .325), .42, .1, .04, .06, ((.50, .50, .50), .30), .20, "tôle peinte en gris"),
    "gb_zingue": ((.430, .440, .440), .34, .85, .06, .08, ((.62, .62, .61), .30), .24, "acier zingué"),
    "gb_alu_aillettes": ((.480, .490, .495), .36, .9, .05, .07, ((.70, .70, .70), .35), .26, "profilé d'aluminium à ailettes de l'alternateur"),
    "gb_pneu": ((.0125, .0125, .0130), .80, 0, .12, .06, ((.045, .044, .042), .30), .20, "bandage de caoutchouc noir"),
    "gb_jante": ((.0105, .0110, .0120), .50, 0, .08, .07, ((.12, .12, .12), .35), .18, "roue moulée noire à bras"),
    "gb_gaine": ((.0110, .0112, .0118), .62, 0, .10, .06, ((.03, .03, .03), .15), .12, "gaine de caoutchouc noir du câble"),
    "gb_fiche": ((.560, .0110, .0150), .34, 0, .03, .05, ((.50, .12, .10), .16), .10, "corps moulé rouge de la fiche"),
    "gb_rouge": ((.578, .0060, .0180), .30, 0, .03, .05, ((.45, .10, .09), .15), .06, "matière plastique rouge"),
    "gb_vert": ((.0060, .420, .150), .24, 0, .02, .04, ((.10, .45, .25), .10), .05, "capuchon vert translucide éteint"),
    "gb_canard": ((.0030, .150, .205), .24, 0, .02, .04, ((.08, .24, .30), .10), .05, "capuchon bleu canard translucide éteint"),
    "gb_noir_moteur": ((.0095, .0095, .0100), .30, 0, .10, .07, ((.085, .085, .085), .35), .16, "tôle et fonderie laquées noir brillant du moteur"),
    "gb_carter": ((.420, .425, .420), .46, .8, .07, .08, ((.62, .62, .61), .35), .34, "carter d'aluminium moulé, brut de fonderie"),
    "gb_chrome": ((.560, .555, .545), .18, 1, .05, .08, ((.74, .73, .71), .3), .20, "tôle inox du protège-pot"),
    "gb_orange": ((.700, .170, .0080), .34, 0, .03, .05, ((.60, .30, .10), .10), .10, "bouchon orange de remplissage d'huile"),
    "gb_cadran": ((.780, .775, .745), .40, 0, .01, .03, ((.7, .7, .68), 0), .03, "fond blanc de cadran"),
    "gb_etiquette_fond": ((.700, .705, .710), .36, .2, .02, .04, ((.6, .6, .6), .1), .06, "plaque d'aluminium imprimée"),
    "glace_claire": ((.500, .510, .520), .05, 0, 0, .01, ((.6, .6, .6), 0), .02, "méthacrylate incolore"),
    "lumiere_verte": ((.050, .900, .250), .30, 0, 0, .02, ((.1, .8, .2), 0), .02, "capuchon ou voyant vert allumé"),
    "lumiere_bleue": ((.020, .520, .700), .30, 0, 0, .02, ((.1, .6, .8), 0), .02, "capuchon bleu canard allumé"),
    "lumiere_rouge": ((.900, .060, .030), .30, 0, 0, .02, ((.9, .1, .1), 0), .02, "voyant rouge allumé"),
}
GRAIN = {"gb_jaune": ("grain", .12, .0011), "gb_jaune_int": ("grain", .12, .0013), "gb_noir": ("grain", .055, .0016), "gb_sombre": ("grain", .055, .0020), "gb_bleu": ("grain", .045, .0022), "gb_pneu": ("grain", .05, .0024), "gb_jante": ("grain", .06, .0016), "gb_gaine": ("grain", .06, .0012), "gb_carter": ("grain", .07, .0034), "gb_noir_moteur": ("grain", .14, .0007), "gb_gris": ("grain", .10, .0010)}
ARRONDI = {"gb_jaune": .035, "gb_jaune_int": .035, "gb_noir": .03, "gb_sombre": .03, "gb_bleu": .05, "gb_gris": .03, "gb_zingue": .015, "gb_alu_aillettes": .02, "gb_jante": .04, "gb_carter": .05, "gb_noir_moteur": .04, "gb_fiche": .05, "gb_chrome": .03}

# ------------------------------------------------------------------ materiaux transparents et lumineux, export pour MSFS 2024
GLACES = {"glace_claire": ("TBM960_GPU_GLACE", (.92, .94, .95), .10)}
LUMIERES = {"lumiere_verte": ("TBM960_GPU_VOYANT_VERT", (.05, 1.0, .28), 900.0), "lumiere_bleue": ("TBM960_GPU_VOYANT_BLEU", (.02, .60, .85), 900.0), "lumiere_rouge": ("TBM960_GPU_VOYANT_ROUGE", (1.0, .05, .03), 900.0)}      # nom de la matiere, teinte, luminance en candelas par metre carre [E]
import cotes_gb23 as _G
MODELES = {"TBM960_GROUPE_PARC": dict(cote="", seuils=(60, 26, 10, 3.2, 0), place=_G.VERS_AVION)}      # meme nom de modele que l'ancien groupe : il prend sa place dans le paquet
TOUJOURS = ("approche",)
NIV = dict(petit=(0, .4, 1.4, 4.5, 12), surface=(0, .14, 1.2, 9, 90), arete=(0, 1.8, 4.5, 10, 24), mini=(1, .44, .15, .042, .009))      # le chariot n'apparait que sur demande : il peut garder plus de triangles que les pieces de l'avion
REGLAGES = ()                                                                     # a completer apres l'assemblage : ((debuts de nom, dict(part1=.6, part2=.3, loin=4...)), ...)
LOINTAINS = {}
SEPARES = {}


def POINTS_DE_VUE():
    """points d'ou le chariot peut etre vu (pouces, son repere) : dome a 2,2 m et a 1,2 m, pupitre et moteur vus de pres ; jamais sous le sol."""
    import numpy as np
    def dome(n, r, c, bas=2.5):
        i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - i / n * 1.02; s = np.sqrt(np.clip(1 - z * z, 0, 1)); P = np.stack([c[0] + r[0] * s * np.cos(ph), c[1] + r[1] * z, c[2] + r[2] * s * np.sin(ph)], 1); P[:, 1] = np.maximum(P[:, 1], bas); return P
    loin = np.vstack([dome(140, (88, 80, 96), (0, 12, 0)), dome(140, (40, 46, 52), (0, 10, 0))]); g = np.linspace(-1, 1, 5); t = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    ras = np.vstack([np.stack([r * np.cos(t), np.full(32, h), 1.2 * r * np.sin(t)], 1) for r, h in ((80, 3.0), (46, 5.0), (34, 9.0))]); pres = np.array([(-20 - 8 * z, 26 + 8 * y, -4 + 13 * x) for x in g for y in g for z in (0, 1)])
    arriere = np.array([(x * 16, 24 + 13 * y, -34 - 12 * z) for x in g for y in g for z in (0, 1)]); gauche = np.array([(20 + 10 * z, 20 + 13 * y, -4 + 16 * x) for x in g for y in g for z in (0, 1)]); dessus = np.array([(x * 12, 40 + 8 * z, 24 * y) for x in g for y in g for z in (0, 1)])
    P = np.vstack([loin, ras, pres, arriere, gauche, dessus]); ouvert = np.vstack([np.array([(s * (14 + 12 * z), 16 + 12 * y, 10 + 9 * x) for s in (-1, 1) for x in g for y in g for z in (0, 1)]), np.array([(x * 12, 14 + 14 * y, 34 + 10 * z) for x in g for y in g for z in (0, 1)])])
    C = np.vstack([dome(90, (60, 40, 90), (0, 6, -60)), dome(60, (40, 30, 40), (4, 14, -110))]); return [({}, P), (dict(capot=1.0, timon=1.0, cle=1.0, dc=1.0, ac=1.0, reset=1.0, arret=1.0), np.vstack([P, ouvert])), (dict(cable=.35), C), (dict(cable=.65), C), (dict(cable=1.0, allume=1.0, v_dc=.8, v_ac=.77, hz=.5, a_dc=.3), np.vstack([P, C]))]


LUISANTES = ()
FICHIER = "TBM960_GROUPE_PARC.blend"
CAMERA = ((-1.55, -1.35, 1.25), (0, 0, .42), 40, (0, 0, .40), 1.0)                # vue d'ouverture du fichier Blender


def GROUPE_VISIONNEUR(n, o):
    """groupe de la liste des pieces, dans le visionneur."""
    m = str(o.get("module", "")); return {"carrosserie": "PARC_CAISSE", "chassis": "PARC_CHASSIS", "pupitre": "PARC_PUPITRE", "moteur": "PARC_INTERIEUR", "cable": "PARC_CABLE"}.get(m, "PARC_CAISSE")


PEAUX_VISIONNEUR, GROUPES_PEAUX = ("CAR_CAPOT",), ("CAPOT",)                      # tolerie que le visionneur sait retirer
