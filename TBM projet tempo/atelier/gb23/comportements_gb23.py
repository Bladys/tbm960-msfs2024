# -*- coding: utf-8 -*-
"""Comportements MSFS 2024 du groupe de parc Guinault GB2/3, accessoire du TBM 960 : il n'apparaît que sur demande, avion arrêté au sol. Il remplace l'ancien chariot dans le même paquet.

Demande : clic sur la prise de l'avion (comportements du fuselage) ou variable L:1:TBM960_GPU_DEMANDE mise à 1 (tablette, touche, matériel) ; BRANCHER à 1 pour que le câble suive.
Aller : le chariot arrive timon baissé (5 s), le timon se redresse (1,2 s), la trappe de l'avion s'ouvre, le câble va à la prise (6 s), la clé passe sur contact puis démarrage (1,5 s), le diesel monte en régime (2,5 s),
        les aiguilles et les voyants VOLTAGE et FREQUENCY suivent son régime, le bouton vert s'enfonce, le contacteur se ferme et l'avion est alimenté.
Retour : nouveau clic, sur la prise ou sur la fiche branchée. Contacteur, arrêt du diesel (le câble revient dès que le régime tombe), trappe refermée, timon baissé, départ. Tout peut s'inverser en cours de route.
Dès que l'avion bouge ou quitte le sol, ou quand le groupe de parc habituel du simulateur se branche, le chariot disparaît et l'alimentation est coupée.
À la main : capot (le timon se baisse d'abord), timon, clé, bouton vert, bouton bleu 400 Hz, RESET, arrêt d'urgence (contacteur, puis moteur ; un second clic le déverrouille, la clé et le bouton vert remettent en marche), câble, fiche.
Sol en pente : souris sur une roue, la molette la monte ou la descend, les deux autres ne bougent pas. Remis à plat dès que l'avion bouge.

Variables, portée L:1, début de nom TBM960_GPU_ :
  gardées de l'ancien chariot, même sens : DEMANDE, BRANCHER, ARRET (0/1) ; APPROCHE, CABLE (0 à 1) ; SORTIE (1 : l'avion est alimenté : câble branché, diesel en régime, contacteur fermé) ; SELECTEUR (toujours mis à 1 par la suite) ; HEURE, TRAPPE_T, BRANCHE_T, AUTO, ORDRE (mémoire) ;
    SOL_H, SOL_R, SOL_T : hauteur du chariot au milieu de l'empattement, demi-écart gauche-droite, demi-écart avant-arrière, en pouces
  nouvelles : TIMON, CAPOT (0 à 1), TIMON_V, CAPOT_V (volonté, 0/1) ; DIESEL (volonté, 0/1), CONTACT, DEMARREUR, MONTEE (0 à 1, étapes du démarrage), REGIME (1 = 3 429 tr/min) ; DC, AC (contacteurs 28 V et 400 Hz, 0/1) ; AMPERES ; SURCHARGE (0/1), SURCHARGE_T ;
    MARCHE_T, RETOUR_T : temps écoulé ; DC_R, AC_R, RESET_R, CLAC_R, ARRET_R : temps restant ; ETAT, DIESEL_M : mémoire ; PHASE : ventilateur
  pour le son, 0/1, chacune ouverte pendant la durée de son morceau : SON_DEMARRAGE, SON_BOUCLE, SON_ARRET, SON_ROULAGE, SON_CLAC (son/groupe_parc.xml)
Temps : (E:SIMULATION TIME, second), comme dans les gabarits du SDK. Codes écrits d'après la documentation et rejoués hors du jeu (rpn.py) : à essayer dans le simulateur."""
import re
import comportements as C
import cotes_gb23 as G

P = "TBM960_GPU_"
v = lambda n: "(L:1:%s%s, number)" % (P, n)
w = lambda n: "(&gt;L:1:%s%s, number)" % (P, n)

# ------------------------------------------------------------------ durées, en secondes (la synthèse des sons lit les mêmes)
T_ARRIVEE, T_TIMON, T_TRAPPE, T_CABLE, T_CAPOT = 5.0, 1.2, 1.8, 6.0, 2.2          # 3 m de roulage ; timon ; attente de la trappe ; 6 s pour porter la fiche à l'avion ; capot
T_CONTACT, T_DEMARREUR, T_MONTEE, T_DESCENTE = .4, 1.1, 2.5, 2.3                  # clé sur contact, clé sur démarrage, montée en régime, arrêt du diesel
T_QUEUE, T_SON_ARRET, T_CLAC, T_APPUI = 1.2, 2.6, .5, .3                          # le son du démarrage déborde sur la boucle ; durée du son d'arrêt ; contacteur ; appui sur un bouton
LANCEUR = .09                                                                     # régime au démarreur : 9 % de 3 429 tr/min, soit 310 tr/min [E]
TOURS_VUS = 4.3                                                                   # tours par seconde du ventilateur à l'écran : le vrai (57) paraîtrait immobile ou à l'envers, l'image étant trop lente
EN_REGIME = .9                                                                    # sous ce régime, les contacteurs retombent [E]

# ------------------------------------------------------------------ sol en pente : trois roues, donc trois hauteurs qui fixent le plan du chariot
IN = 25.4
VOIE, BRAS_AR, BRAS_AV = G.ROUE_AR["x"] / IN, G.ROUE_AR["a"] / IN, G.ROUE_AV["a"] / IN      # demi-voie arrière 10,354 in ; essieux à a = -10,354 et +20,906 in
CENTRE_SOL = (0.0, 0.0, (BRAS_AR + BRAS_AV) / 2); BRAS = (BRAS_AV - BRAS_AR) / 2             # pivot au sol, milieu de l'empattement (a = +5,276 in, soit 134 mm) ; demi-empattement 15,630 in
CRAN = .25                                                                        # un cran de molette : 6,4 mm sous la roue
SOL_MAX = (("H", 5.0), ("R", 1.05), ("T", 1.35))                                  # bornes, en pouces : ±5 in de hauteur, ±5,8° de roulis, ±4,9° de tangage
COURSE_SOL = dict(HAUTEUR=5.25, ROULIS=6.0, TANGAGE=5.0)                          # demi-courses des animations GPU_SOL_... (celles de l'ancien chariot) : pouces, degrés, degrés
# hauteur sous les roues : arrière gauche H + R - T, arrière droite H - R - T, avant H + T ; donc un cran c sous une roue change (H, R, T) de :
# (roue, boîte de clic invisible, maillage de secours si la boîte manque, part d'un cran donnée à H, R, T)
ROUES = (("ARG", "CLIC_ROUE_ARG", "ROUE_AR_G_MESH", (.25, .5, -.25)), ("ARD", "CLIC_ROUE_ARD", "ROUE_AR_D_MESH", (.25, -.5, -.25)), ("AV", "CLIC_ROUE_AV", "ROUE_AV_MESH", (.5, 0.0, .5)))
AU_REPOS = .24                                                                    # 0,24 pouce de moins : l'avion posé est 7 mm plus haut que le calcul (mesure sur les captures du 23/12/2026, comme pour l'ancien chariot)

PRESENT = "(A:SIM ON GROUND, Bool) (A:GROUND VELOCITY, knots) 0.5 &lt; and (A:INTERACTIVE POINT OPEN:'PriseParc'_n, Percent) 1 &lt; and"
TRAPPE, OUVRE = "(L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool)", "(&gt;L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool)"
# courant débité : variable du circuit électrique modulaire, groupe de parc n° 1 (GroupeParc dans systems.cfg) ; pas encore essayée dans le jeu, d'où la loi de secours [E]
DEBIT = "(A:ELECTRICAL EXTERNAL POWER AMPS:1, Amperes) abs"
SECOURS = "12 (A:AVIONICS MASTER SWITCH:1, Bool) 9 * + (A:LIGHT LANDING ON:1, Bool) 6 * + (A:GENERAL ENG STARTER ACTIVE:1, Bool) 118 * +"
SURCHARGE_A, SURCHARGE_S = 66.0, 60.0                                             # OVERLOAD : plus de 66 A pendant 60 s (la machine tient 60 A en continu, 1 300 A en pointe) [E pour le délai]


def etape(n, si, montee, descente):
    """la variable n va vers 1 en « montee » secondes si la condition est vraie, vers 0 en « descente » secondes sinon (l1 : temps écoulé)"""
    return "%s if{ %s l1 %g / + 1 min %s } els{ %s l1 %g / - 0 max %s }" % (si, v(n), montee, w(n), v(n), descente, w(n))


def reste(n): return "%s l1 - 0 max %s" % (v(n), w(n))                            # compte à rebours


def ecoule(n, si): return "%s if{ %s l1 + 9 min %s } els{ 0 %s }" % (si, v(n), w(n), w(n))


def met(valeur, *noms): return " ".join("%s %s" % (valeur, w(n)) for n in noms)


def leve(k, c):
    """la roue monte de c pouces, les deux autres ne bougent pas ; rien ne change si une borne serait dépassée"""
    calc = " ".join("%s %g + sp%d" % (v("SOL_" + q), a * c, 10 + i) for i, ((q, _), a) in enumerate(zip(SOL_MAX, k)))
    bon = "l10 abs %g &lt;= l11 abs %g &lt;= and l12 abs %g &lt;= and" % tuple(m + 1e-4 for _, m in SOL_MAX)
    return "%s %s if{ %s }" % (calc, bon, " ".join("l%d %s" % (10 + i, w("SOL_" + q)) for i, (q, _) in enumerate(SOL_MAX)))


def part(code, borne): return "%s %g + %g / 100 * 0 max 100 min" % (code, borne, 2 * borne)      # image 50 = à plat


_RAD = 57.29578
_H, _R, _T = "%s %g -" % (v("SOL_H"), AU_REPOS), "%s %g *" % (v("SOL_R"), _RAD / VOIE), "%s %g *" % (v("SOL_T"), _RAD / BRAS)
# part du câble qui a rejoint l'avion : 0 fiche rangée, 1 fiche branchée ; pour la correction de la fin du câble (trois nœuds de plus par os, ajoutés après l'export par outils/apres_export.py)
_PORTE = "%s 0.12 - 0.7 / 0 max 1 min sp20 l20 l20 * 3 l20 2 * - *" % v("CABLE")
SOL = {"GPU_SOL_HAUTEUR": part(_H, COURSE_SOL["HAUTEUR"]), "GPU_SOL_ROULIS": part(_R, COURSE_SOL["ROULIS"]), "GPU_SOL_TANGAGE": part(_T, COURSE_SOL["TANGAGE"]),
       "GPU_SOL_CABLE_HAUTEUR": part("%s %s *" % (_H, _PORTE), COURSE_SOL["HAUTEUR"]), "GPU_SOL_CABLE_ROULIS": part("%s %s *" % (_R, _PORTE), COURSE_SOL["ROULIS"]), "GPU_SOL_CABLE_TANGAGE": part("%s %s *" % (_T, _PORTE), COURSE_SOL["TANGAGE"])}

A_ZERO = ("DEMANDE", "BRANCHER", "CABLE", "APPROCHE") + tuple("SOL_" + q for q, _ in SOL_MAX) + ("ARRET", "DIESEL", "DIESEL_M", "CONTACT", "DEMARREUR", "MONTEE", "REGIME", "DC", "AC", "ETAT", "AMPERES", "SURCHARGE", "SURCHARGE_T", "MARCHE_T", "RETOUR_T",
                                                                                                      "DC_R", "AC_R", "RESET_R", "CLAC_R", "ARRET_R", "SON_DEMARRAGE", "SON_BOUCLE", "SON_ARRET", "SON_ROULAGE", "SON_CLAC")
SUITE = "\n\t\t\t\t\t".join((
    # l0 : heure ; l1 : temps écoulé ; l2 : avion présent, arrêté au sol ; l3 : câble avant ce pas ; l4 : chariot en place
    "(E:SIMULATION TIME, second) sp0 l0 %s - 0 max 0.25 min sp1 l0 %s" % (v("HEURE"), w("HEURE")),
    "%s sp2 %s sp3" % (PRESENT, v("CABLE")),
    "l2 ! if{ %s }" % met("0", *A_ZERO),
    # chariot caché : timon baissé, capot fermé, prêt à repartir
    "%s 0 &lt;= if{ %s %s }" % (v("APPROCHE"), met("1", "TIMON"), met("0", "TIMON_V", "CAPOT", "CAPOT_V", "ARRET")),
    "%s ! if{ %s }" % (v("DEMANDE"), met("0", "TIMON_V", "CAPOT_V")),
    # roulage : il reste en place tant que le câble, le diesel, le capot ou le timon ne sont pas prêts pour le départ
    etape("APPROCHE", "%s %s 0 &gt; or %s 0 &gt; or %s 0 &gt; or %s 1 &gt;= %s 1 &lt; and or l2 and" % (v("DEMANDE"), v("CABLE"), v("MONTEE"), v("CAPOT"), v("APPROCHE"), v("TIMON")), T_ARRIVEE, T_ARRIVEE),
    etape("TIMON", "%s 1 &lt; %s or %s or %s 0 &gt; or %s ! %s 0 &lt;= and %s 0 &lt;= and or" % (v("APPROCHE"), v("TIMON_V"), v("CAPOT_V"), v("CAPOT"), v("DEMANDE"), v("CABLE"), v("MONTEE")), T_TIMON, T_TIMON),
    etape("CAPOT", "%s %s 1 &gt;= and %s 1 &gt;= and" % (v("CAPOT_V"), v("TIMON"), v("APPROCHE")), T_CAPOT, T_CAPOT),
    # en place : arrivé et timon redressé, sauf si on l'a baissé exprès
    "%s 1 &gt;= %s 0 &lt;= %s or %s or %s 0 &gt; or %s 0 &gt; or and %s and %s and sp4" % (v("APPROCHE"), v("TIMON"), v("TIMON_V"), v("CAPOT_V"), v("CAPOT"), v("CABLE"), v("DEMANDE"), v("BRANCHER")),
    "l4 %s ! and if{ 1 %s }" % (TRAPPE, OUVRE),
    ecoule("TRAPPE_T", TRAPPE),
    # câble : à l'aller quand la trappe est ouverte ; au retour, contacteur ouvert et diesel qui s'arrête (ou qui reste en marche si l'on ne fait que débrancher)
    "l4 %s %g &gt;= and if{ %s l1 %g / + 1 min %s } els{ l4 ! %s ! and %s ! and %s %s 0.35 &lt; or and if{ %s l1 %g / - 0 max %s } }" % (v("TRAPPE_T"), T_TRAPPE, v("CABLE"), T_CABLE, w("CABLE"), v("DC"), v("ORDRE"), v("DEMANDE"), v("MONTEE"), v("CABLE"), T_CABLE, w("CABLE")),
    "l3 0 &gt; %s 0 &lt;= and %s ! and l2 and if{ 0 %s }" % (v("CABLE"), v("DEMANDE"), OUVRE),
    # suite automatique : diesel dès que la fiche est branchée, contacteur dès qu'il est en régime
    ecoule("BRANCHE_T", "%s 1 &gt;=" % v("CABLE")),
    "%s 1 &lt; l4 ! or if{ %s }" % (v("CABLE"), met("0", "AUTO")),
    "%s 0 == %s 0.4 &gt; and l4 and if{ %s }" % (v("AUTO"), v("BRANCHE_T"), met("1", "AUTO", "SELECTEUR", "DIESEL")),
    "%s 1 == %s 0.8 &gt; and %s ! and l4 and if{ %s %s %g %s }" % (v("AUTO"), v("MARCHE_T"), v("ARRET"), met("2", "AUTO"), met("1", "DC"), T_APPUI, w("DC_R")),
    # retour : le contacteur d'abord, le diesel ensuite ; fiche en route : pas de courant dessus
    "l4 ! %s 0 &gt; and %s 0 &gt; %s 1 &lt; and or if{ %s }" % (v("CABLE"), v("CABLE"), v("CABLE"), met("0", "DC")),
    ecoule("RETOUR_T", "%s ! %s 0 &gt; and" % (v("DEMANDE"), v("APPROCHE"))),
    "%s 0.5 &gt; if{ %s }" % (v("RETOUR_T"), met("0", "DIESEL", "AC")),
    "%s if{ %s %s ! if{ %s } }" % (v("ARRET"), met("0", "DC", "AC"), v("ORDRE"), met("0", "DIESEL")),
    # diesel : contact, démarreur, montée en régime ; arrêt : le régime retombe
    "%s %s %g &gt;= and %s ! and if{ %g %s }" % (v("DIESEL_M"), v("MONTEE"), .6, v("DIESEL"), T_SON_ARRET, w("ARRET_R")),
    "%s %s" % (v("DIESEL"), w("DIESEL_M")),
    "%s if{ %s l1 %g / + 1 min %s %s 1 &gt;= if{ %s l1 %g / + 1 min %s } } els{ %s }" % (v("DIESEL"), v("CONTACT"), T_CONTACT, w("CONTACT"), v("CONTACT"), v("DEMARREUR"), T_DEMARREUR, w("DEMARREUR"), met("0", "CONTACT", "DEMARREUR")),
    etape("MONTEE", "%s %s 1 &gt;= and" % (v("DIESEL"), v("DEMARREUR")), T_MONTEE, T_DESCENTE),
    ecoule("MARCHE_T", "%s %s 1 &gt;= and" % (v("DIESEL"), v("MONTEE"))),
    "%s %s 5 * 1 min %g * max %s" % (v("MONTEE"), v("DEMARREUR"), LANCEUR, w("REGIME")),
    "%s %g &lt; if{ %s }" % (v("REGIME"), EN_REGIME, met("0", "DC", "AC")),
    # sortie 28 V : ordre donné au simulateur à chaque changement seulement
    "%s %s 1 &gt;= and %s and %s ! and l2 and %s" % (v("DC"), v("CABLE"), v("SELECTEUR"), v("ARRET"), w("SORTIE")),
    "%s %s != if{ %s %s %s 'GroupeParc'_n (&gt;K:2:SET_EXTERNAL_POWER) }" % (v("SORTIE"), v("ORDRE"), v("SORTIE"), w("ORDRE"), v("SORTIE")),
    "%s %s 2 * + sp5 l5 %s != l2 and if{ l5 %s %g %s }" % (v("DC"), v("AC"), v("ETAT"), w("ETAT"), T_CLAC, w("CLAC_R")),
    # courant : ce que le simulateur annonce, sinon une loi simple ; aiguille amortie ; OVERLOAD garde sa mémoire jusqu'à RESET
    "%s (A:EXTERNAL POWER ON:1, Bool) and if{ %s sp6 l6 0.5 &lt; if{ %s sp6 } } els{ 0 sp6 } %s l6 %s - l1 4 * 1 min * + %s" % (v("SORTIE"), DEBIT, SECOURS, v("AMPERES"), v("AMPERES"), w("AMPERES")),
    "%s %g &gt; if{ %s l1 + %g min %s } els{ %s l1 - 0 max %s } %s %g &gt;= if{ %s }" % (v("AMPERES"), SURCHARGE_A, v("SURCHARGE_T"), SURCHARGE_S, w("SURCHARGE_T"), v("SURCHARGE_T"), w("SURCHARGE_T"), v("SURCHARGE_T"), SURCHARGE_S, met("1", "SURCHARGE")),
    " ".join(reste(n) for n in ("DC_R", "AC_R", "RESET_R", "CLAC_R", "ARRET_R")),
    "%s l1 %s %g * * + 100 %% %s" % (v("PHASE"), v("REGIME"), 100 * TOURS_VUS, w("PHASE")),
    # sons : une variable 0/1 par morceau
    "%s %s 0 &gt; and %s %g &lt; and %s" % (v("DIESEL"), v("DEMARREUR"), v("MARCHE_T"), T_QUEUE, w("SON_DEMARRAGE")),
    "%s %s 1 &gt;= and %s" % (v("DIESEL"), v("MONTEE"), w("SON_BOUCLE")),
    "%s 0 &gt; %s ! and %s" % (v("ARRET_R"), v("DIESEL"), w("SON_ARRET")),
    "%s 0 &gt; %s 1 &lt; and %s" % (v("APPROCHE"), v("APPROCHE"), w("SON_ROULAGE")),
    "%s 0 &gt; %s" % (v("CLAC_R"), w("SON_CLAC")),
))


def bloc(ident, note, gabarits): return "\t\t<!-- %s -->\n\t\t<Component ID=\"%s\">\n%s\t\t</Component>\n" % (note, ident, gabarits)


# titre d'infobulle en texte libre : écriture donnée par Asobo, devsupport 14125 ; TOOLTIPS_TITLE_ID n'accepte qu'un identifiant de traduction
INFOBULLE = "\t\t\t\t<SaveParameters ID=\"Interaction_Parameters\">\n\t\t\t\t\t<TOOLTIPS_TITLE>'%s'</TOOLTIPS_TITLE>\n\t\t\t\t\t<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>\n\t\t\t\t</SaveParameters>\n"


def gabarit(nom, **q): return "\t\t\t<UseTemplate Name=\"%s\">\n%s\t\t\t</UseTemplate>\n" % (nom, "".join(INFOBULLE % x.replace("'", "’") if k == "TITRE" else "\t\t\t\t<%s>%s</%s>\n" % (k, x, k) if x is not None else "\t\t\t\t<%s/>\n" % k for k, x in q.items()))


def visible(noeud, code): return gabarit("ASOBO_GT_Component_Visibility_Template", NODE_ID=noeud, COMPONENT_ID="VISIBILITE_" + noeud, VISIBILITY_CODE=code)


def anime(nom, code, **q): return gabarit("ASOBO_GT_Anim_Template", ANIM_NAME=nom, ANIM_CODE=code, **q)


def clic(zone, ie, code, titre): return gabarit("ASOBO_CT_Simple_Interaction_Template", IN_BASE_NAME=zone, IE_NAME=ie, ON_EVENT=code, TITRE=titre, IE_TOOLTIP_DESCRIPTION_ID="@TT_Package.ACTION.TOGGLE", NO_TOOLTIP_VALUE=None)


# ------------------------------------------------------------------ aiguilles : 0 à 100 = début à fin d'échelle
_U = "%s 0.5 - 0.38 / 0 max 1 min" % v("REGIME")                                  # l'alternateur s'amorce vers la moitié du régime et tient sa tension dès 88 % [E]
AIGUILLES = {"GPU_AIGUILLE_VAC": "%s 115 * 150 / 100 *" % _U,                     # 115 V : 76,7
             "GPU_AIGUILLE_VDC": "%s 28.5 * %s 0.012 * - 0 max 36 / 100 *" % (_U, v("AMPERES")),      # 28,5 V à vide : 79,2 ; un peu moins en charge [E]
             "GPU_AIGUILLE_ADC": "%s 150 / 100 * 100 min" % v("AMPERES"),
             "GPU_AIGUILLE_HZ": "%s 400 * %s 0.03 * - 340 - 120 / 100 * 0 max 100 min" % (v("REGIME"), v("AMPERES"))}      # 400 Hz : 50 ; 14 pôles, 3 429 tr/min
VOYANTS = {"VOYANT_DC": v("DC"), "VOYANT_AC": v("AC"), "VOYANT_TENSION": "%s 0.86 &gt;" % v("REGIME"), "VOYANT_FREQUENCE": "%s 0.95 &gt;" % v("REGIME"), "VOYANT_SURCHARGE": v("SURCHARGE")}
_VOY = (("VOYANT_DC", r"(VOYANT|LAMPE|LENTILLE|CAPUCHON|ALLUME).*_(DC|28V|VERT)(_|$)|_DC_(ALLUME|LUM)"), ("VOYANT_AC", r"(VOYANT|LAMPE|LENTILLE|CAPUCHON|ALLUME).*_(AC|400HZ|BLEU)(_|$)|_AC_(ALLUME|LUM)"), ("VOYANT_TENSION", r"TENSION|VOLTAGE"), ("VOYANT_FREQUENCE", r"FREQUENC"), ("VOYANT_SURCHARGE", r"SURCHARGE|OVERLOAD"))


def voyant(n):
    """groupe de voyant auquel appartient un nœud, d'après son nom (une pièce lumineuse garde son nom de pièce à l'export)"""
    return next((g for g, motif in _VOY if n.startswith(g) or (n.startswith("PUP_") and not n.endswith(("_MESH", "_VITRES")) and re.search(motif, n))), None)


CLE = "%s if{ %s 0 &gt; %s 1 &lt; and if{ 100 } els{ 50 } } els{ 0 }" % (v("DIESEL"), v("DEMARREUR"), v("DEMARREUR"))
VENTILO = "%s (E:SIMULATION TIME, second) %s - 0 max 0.1 min %s %g * * + 100 %%" % (v("PHASE"), v("HEURE"), v("REGIME"), 100 * TOURS_VUS)      # tour cumulé par la suite, prolongé jusqu'à l'image en cours
# vibration : 13 allers et retours par seconde ; tout l'aller-retour au démarreur et pendant l'arrêt, moins de la moitié en régime. Image 25 : écart d'un côté, 75 : de l'autre, 0 et 50 : milieu
VIBRATION = "%s 0.02 &lt; if{ 0 } els{ (E:SIMULATION TIME, second) 13 * 1 %% 0.5 - abs 4 * 1 - %s 0.9 &lt; if{ 25 } els{ 11 } * 100 + 100 %% }" % (v("REGIME"), v("REGIME"))
ANIMATIONS = {"GPU_APPROCHE": ("%s sp0 1 3 l0 2 * - l0 * l0 * - 100 *" % v("APPROCHE"), dict(ANIM_LAG=40)),      # départ et arrêt doux ; ANIM_LAG : images par seconde au plus, un peu plus que la vitesse voulue, pour lisser les pas de la suite
              "GPU_TIMON": ("%s 100 *" % v("TIMON"), dict(ANIM_LAG=100)), "GPU_CAPOT": ("%s 100 *" % v("CAPOT"), dict(ANIM_LAG=55)), "GPU_CABLE": ("%s 100 *" % v("CABLE"), dict(ANIM_LAG=21)),
              "GPU_CLE": (CLE, dict(ANIM_LAG=300)), "GPU_BOUTON_28VDC": ("%s 0 &gt; 100 *" % v("DC_R"), dict(ANIM_LAG=1000)), "GPU_BOUTON_400HZ": ("%s 0 &gt; 100 *" % v("AC_R"), dict(ANIM_LAG=1000)), "GPU_RESET": ("%s 0 &gt; 100 *" % v("RESET_R"), dict(ANIM_LAG=1000)),
              "GPU_ARRET_URGENCE": ("%s 100 *" % v("ARRET"), dict(ANIM_LAG=700)), "GPU_VENTILATEUR": (VENTILO, dict(ANIM_WRAP="True")), "GPU_VIBRATION": (VIBRATION, dict(ANIM_WRAP="True")),
              **{n: (c, dict(ANIM_LAG=90)) for n, c in AIGUILLES.items()}, **{n: (c, dict(ANIM_LAG=60)) for n, c in SOL.items()}}

# ------------------------------------------------------------------ clics
LA, POSE = "%s 0 &gt;" % v("APPROCHE"), "%s 1 &gt;= %s and" % (v("APPROCHE"), v("DEMANDE"))
_BASCULE = lambda n: "%s ! %s" % (v(n), w(n))
_OUVERT, _BAS = "%s 0.5 &gt;=" % v("CAPOT"), "%s 0.5 &gt;=" % v("TIMON")
_ENTIER = "%s %g &gt;= %s and %s ! and" % (v("MONTEE"), .98, v("DIESEL"), v("ARRET"))
C_CAPOT = "%s if{ %s }" % (POSE, _BASCULE("CAPOT_V"))
C_TIMON = "%s if{ %s %s 0 &gt; or if{ %s } els{ %s } }" % (POSE, v("CAPOT_V"), v("CAPOT"), met("0", "CAPOT_V", "TIMON_V"), _BASCULE("TIMON_V"))      # capot ouvert : il se ferme d'abord
C_CLE = "%s if{ %s if{ %s } els{ %s ! if{ %s } } }" % (POSE, v("DIESEL"), met("0", "DC", "AC", "DIESEL"), v("ARRET"), met("1", "DIESEL"))
C_DC = "%s if{ %g %s %s if{ %s } }" % (POSE, T_APPUI, w("DC_R"), _ENTIER, _BASCULE("DC"))
C_AC = "%s if{ %g %s %s if{ %s } }" % (POSE, T_APPUI, w("AC_R"), _ENTIER, _BASCULE("AC"))
C_RESET = "%s if{ %g %s %s %g &lt; if{ %s } }" % (POSE, T_APPUI, w("RESET_R"), v("AMPERES"), SURCHARGE_A, met("0", "SURCHARGE", "SURCHARGE_T"))
C_ARRET = "%s if{ %s }" % (POSE, _BASCULE("ARRET"))
C_CABLE = "%s if{ %s }" % (POSE, _BASCULE("BRANCHER"))
C_FICHE = "%s 0.5 &gt; if{ %s } els{ %s if{ %s } }" % (v("CABLE"), met("0", "BRANCHER", "DEMANDE"), POSE, met("1", "BRANCHER"))      # branchée, elle couvre la prise de l'avion : c'est elle qui renvoie le chariot (défaut trouvé le 24/12/2026)
# commande : (nom, infobulle, code, boîtes invisibles et état où elles sont à leur place, maillage de secours). Une boîte est cachée, donc sans effet, hors de cet état
CLICS = (("CAPOT", "Groupe de parc : capot du moteur", C_CAPOT, (("CLIC_CAPOT_G", "%s !" % _OUVERT), ("CLIC_CAPOT_D", "%s !" % _OUVERT), ("CLIC_CAPOT_DESSUS", "%s !" % _OUVERT), ("CLIC_CAPOT_LEVE", _OUVERT)), "CAPOT_MESH"),
         ("TIMON", "Groupe de parc : timon", C_TIMON, (("CLIC_TIMON_DRESSE", "%s !" % _BAS), ("CLIC_TIMON_BAISSE", _BAS)), "TIMON_MESH"),
         ("CLE", "Groupe de parc : clé du diesel (démarrer, arrêter)", C_CLE, (("CLIC_CLE", "1"),), "CLE_MESH"),
         ("DC", "Groupe de parc : contacteur 28 V", C_DC, (("CLIC_DC", "1"),), "BOUTON_DC_MESH"),
         ("AC", "Groupe de parc : contacteur 400 Hz", C_AC, (("CLIC_AC", "1"),), "BOUTON_AC_MESH"),
         ("RESET", "Groupe de parc : réarmer la protection", C_RESET, (("CLIC_RESET", "1"),), "BOUTON_RESET_MESH"),
         ("ARRET", "Groupe de parc : arrêt d'urgence", C_ARRET, (("CLIC_ARRET", "1"),), "ARRET_URGENCE_MESH"),
         ("CABLE", "Groupe de parc : brancher, débrancher le câble", C_CABLE, (("CLIC_CABLE", "1"),), None),
         ("FICHE", "Groupe de parc : brancher ; débrancher et renvoyer", C_FICHE, (), "FICHE_MESH"))


def texte(modele, noeuds, anims):
    """comportements complets, ou limités aux nœuds et animations qui existent (essais partiels)"""
    N, T = set(noeuds), C.REGLAGES; g = lambda L: "".join(L)
    T += bloc("GPU_SUITE", "Suite complète : arrivée, trappe, câble, diesel, mise sous tension, et retour. Voir l'en-tête de comportements_gb23.py", gabarit("ASOBO_Update_Template", UPDATE_FREQUENCY=30, UPDATE_CODE="\n\t\t\t\t\t" + SUITE + "\n\t\t\t\t"))
    S = {n: LA for n in ("CHARIOT__APPROCHE", "CHARIOT") if n in N}
    if len(S) == 2: S.pop("CHARIOT")
    for n in sorted(N):                                                            # chaque maillage porte aussi sa condition : la documentation ne dit pas si un nœud caché cache ses enfants
        q = voyant(n)
        if q: S[n] = "%s %s and" % (LA, VOYANTS[q])
        elif n.endswith(("_MESH", "_VITRES")) or n.startswith(("CAR_", "CHA_", "MOT_", "PUP_", "CAB_", "MAR_")): S[n] = LA
    boites = {b: etat for _, _, _, B, _ in CLICS for b, etat in B if b in N}; boites.update({b: "1" for _, b, _, _ in ROUES if b in N})
    S.update({b: "%s %s and" % (POSE, etat) if etat != "1" else POSE for b, etat in boites.items()})
    T += bloc("GPU_VISIBILITE", "Rien n'est affiché tant que le chariot n'est pas demandé ; voyants ; zones de clic seulement là où la pièce se trouve", g(visible(n, c) for n, c in S.items())) if S else ""
    A = [anime(n, c, **q) for n, (c, q) in ANIMATIONS.items() if n in anims]
    T += bloc("GPU_MOUVEMENTS", "Mouvements : une animation par commande", g(A)) if A else ""
    for nom, titre, code, B, secours in CLICS:
        L = [b for b, _ in B if b in N] or [z for z in (secours,) if z in N]
        T += g(bloc("GPU_CLIC_" + (z[5:] if z.startswith("CLIC_") else nom), titre.replace("--", "-"), clic(z, "GPU_CLIC_" + (z[5:] if z.startswith("CLIC_") else nom), code, titre)) for z in L)
    for q, b, secours, k in ROUES:
        z = b if b in N else secours
        if z in N and "GPU_SOL_HAUTEUR" in anims: T += bloc("GPU_SOL_" + q, "Sol en pente : molette sur la roue", gabarit("ASOBO_CT_Simple_Interaction_Template", IN_BASE_NAME=z, IE_NAME="GPU_SOL_" + q, ON_EVENT_INC=leve(k, CRAN), ON_EVENT_DEC=leve(k, -CRAN), TITRE="Groupe de parc : hauteur de la roue (molette)", NO_TOOLTIP_VALUE=None))
    return T


NOEUDS_ESSAI = {"CHARIOT", "CHARIOT_MESH", "CAPOT", "CAPOT_MESH", "TIMON", "TIMON_MESH", "CLE_MESH", "BOUTON_DC_MESH", "BOUTON_AC_MESH", "BOUTON_RESET_MESH", "ARRET_URGENCE_MESH", "FICHE", "FICHE_MESH", "CABLE", "CHAINE_CABLE", "CHAINE_CABLE_MESH", "ROUE_AR_G_MESH", "ROUE_AR_D_MESH", "ROUE_AV_MESH",
                "VOYANT_DC", "VOYANT_AC", "VOYANT_TENSION", "VOYANT_FREQUENCE", "VOYANT_SURCHARGE", "PUP_VOYANT_DC", "PUP_VOYANT_AC", "PUP_VOYANT_TENSION", "PUP_VOYANT_FREQUENCE", "PUP_VOYANT_SURCHARGE", "CHARIOT_VITRES"} | {b for _, _, _, B, _ in CLICS for b, _ in B} | {b for _, b, _, _ in ROUES}


def codes(t): return re.findall(r"<(?:UPDATE_CODE|ANIM_CODE|ON_EVENT|ON_EVENT_INC|ON_EVENT_DEC|VISIBILITY_CODE|EMISSIVE_CODE)>(.*?)</", t, re.S)


if __name__ == "__main__":
    import xml.dom.minidom as X
    t = texte("TBM960_GROUPE_PARC", NOEUDS_ESSAI, set(ANIMATIONS)); X.parseString("<a>%s</a>" % t); print("texte XML correct,", len(t), "caractères,", t.count("<Component "), "composants")
    for code in codes(t): assert code.count("{") == code.count("}") and code.count("(") == code.count(")"), code
    ids = re.findall(r'<Component ID="([^"]+)"', t); assert len(ids) == len(set(ids)), "identifiants en double"
    print("bras de levier du sol : demi-voie %.3f in, demi-empattement %.3f in, pivot a = %.3f in ; %.3f degrés de roulis et %.3f de tangage par pouce" % (VOIE, BRAS, CENTRE_SOL[2], _RAD / VOIE, _RAD / BRAS))
