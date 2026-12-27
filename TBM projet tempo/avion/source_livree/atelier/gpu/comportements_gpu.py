# -*- coding: utf-8 -*-
"""Comportements MSFS 2024 du groupe de parc Raystudio, accessoire du TBM 960 : il n'apparaît que sur demande, avion arrêté au sol.

Demande : clic sur la prise de l'avion (comportements du fuselage) ou variable L:1:TBM960_GPU_DEMANDE mise à 1 (tablette, touche, matériel).
Suite automatique : le chariot arrive de l'avant et s'arrête, la trappe de l'avion s'ouvre, le câble se déroule et la fiche entre dans la prise, le sélecteur passe sur 28 V, le bouton vert s'enfonce, l'avion est alimenté.
Nouveau clic : tout se fait dans l'autre sens. Dès que l'avion bouge ou quitte le sol, le chariot est retiré et l'alimentation coupée. Il s'efface aussi quand le groupe de parc habituel du simulateur se branche.

Sol en pente : souris sur une roue du chariot, la molette la monte ou la descend ; le chariot bascule autour de la roue opposée en diagonale, les deux autres suivent à moitié. Remis à plat dès que l'avion bouge.

Variables (portée L:1, propres à chaque avion) : SOL_H, SOL_R, SOL_T : hauteur du chariot, demi-écart gauche-droite et demi-écart avant-arrière, en pouces ; DEMANDE, BRANCHER (0/1, écrites par les clics) ; APPROCHE, CABLE (0 à 1) ; SORTIE, SELECTEUR, ARRET, SECTIONNEUR (0/1) ; HEURE, TRAPPE_T, BRANCHE_T, MARCHE_T, AUTO, ORDRE : mémoire de la suite.
Temps : (E:SIMULATION TIME, second), comme dans les gabarits du SDK ; codes écrits d'après la documentation, à essayer dans le simulateur."""
import re
import comportements as C

P = "TBM960_GPU_"
v = lambda n: "(L:1:%s%s, number)" % (P, n)
w = lambda n: "(&gt;L:1:%s%s, number)" % (P, n)
T_ARRIVEE, T_TRAPPE, T_CABLE = 5.0, 1.8, 4.3                                      # secondes : roulage sur 3 m, attente de la trappe, déroulement et branchement du câble
CRAN, SOL_MAX = .5, (("H", 5.0), ("R", 1.9), ("T", 2.4))                           # un cran de molette : 1,3 cm sous la roue ; bornes en pouces
ROUES = (("AVG", "ROUE_AV_G_MESH", 1, 1), ("AVD", "ROUE_AV_D_MESH", -1, 1), ("ARG", "ROUE_AR_G_MESH", 1, -1), ("ARD", "ROUE_AR_D_MESH", -1, -1))   # côté gauche +, avant +
PRESENT = "(A:SIM ON GROUND, Bool) (A:GROUND VELOCITY, knots) 0.5 &lt; and (A:INTERACTIVE POINT OPEN:'PriseParc'_n, Percent) 1 &lt; and"
TRAPPE, OUVRE = "(L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool)", "(&gt;L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool)"


def avance(n, si, duree):
    """la variable n va vers 1 en « duree » secondes si la condition est vraie, vers 0 sinon (s1 : temps écoulé)"""
    return "%s if{ %s l1 %g / + 1 min %s } els{ %s l1 %g / - 0 max %s }" % (si, v(n), duree, w(n), v(n), duree, w(n))


def leve(cote, bout, c):
    """la roue monte de c, ses deux voisines de c/2, la roue opposée ne bouge pas"""
    return " ".join("%s %g + %g max %g min %s" % (v("SOL_" + q), k, -m, m, w("SOL_" + q)) for (q, m), k in zip(SOL_MAX, (c / 2, cote * c / 4, bout * c / 4)))


def part(code, borne): return "%s %g + %g / 100 * 0 max 100 min" % (code, borne, 2 * borne)


# roues à 18,15 pouces de l'axe et 27,55 du milieu, sortie du câble 40,8 pouces devant le milieu et à 60,75 de la jonction (avion/src/cable_suspendu.py)
# 0,24 pouce de moins au repos : l'avion posé est 7 mm plus haut que le calcul (mesure sur les captures du 23/12/2026)
SOL = {"GPU_SOL_HAUTEUR": part("%s 0.24 -" % v("SOL_H"), 5.25), "GPU_SOL_ROULIS": part("%s %g *" % (v("SOL_R"), 57.2958 / 18.15), 6), "GPU_SOL_TANGAGE": part("%s %g *" % (v("SOL_T"), 57.2958 / 27.55), 5),
       "GPU_SOL_CABLE": part("%s 0.24 - %s %g * + %g *" % (v("SOL_H"), v("SOL_T"), 40.79 / 27.55, 57.2958 / 60.75), 8)}
SUITE = "\n\t\t\t\t\t".join((
    "(E:SIMULATION TIME, second) sp0 l0 %s - 0 max 0.25 min sp1 l0 %s" % (v("HEURE"), w("HEURE")),
    "%s sp2" % PRESENT,
    "l2 ! if{ 0 %s 0 %s 0 %s 0 %s %s }" % (w("DEMANDE"), w("BRANCHER"), w("CABLE"), w("APPROCHE"), " ".join("0 " + w("SOL_" + q) for q, _ in SOL_MAX)),
    avance("APPROCHE", "%s %s 0 &gt; or l2 and" % (v("DEMANDE"), v("CABLE")), T_ARRIVEE),
    "%s %s and %s 1 &gt;= and %s ! and if{ 1 %s }" % (v("DEMANDE"), v("BRANCHER"), v("APPROCHE"), TRAPPE, OUVRE),
    "%s if{ %s l1 + 9 min %s } els{ 0 %s }" % (TRAPPE, v("TRAPPE_T"), w("TRAPPE_T"), w("TRAPPE_T")),
    avance("CABLE", "%s %s and %s 1 &gt;= and %s %g &gt;= and" % (v("DEMANDE"), v("BRANCHER"), v("APPROCHE"), v("TRAPPE_T"), T_TRAPPE), T_CABLE),
    "%s 1 &gt;= if{ %s l1 + 9 min %s } els{ 0 %s 0 %s 0 %s }" % (v("CABLE"), v("BRANCHE_T"), w("BRANCHE_T"), w("BRANCHE_T"), w("AUTO"), w("SORTIE")),
    "%s 0.4 &gt; %s 0 == and if{ 1 %s 1 %s }" % (v("BRANCHE_T"), v("AUTO"), w("AUTO"), w("SELECTEUR")),
    "%s 1.2 &gt; %s 1 == and if{ 2 %s l0 %s 1 %s }" % (v("BRANCHE_T"), v("AUTO"), w("AUTO"), w("MARCHE_T"), w("SORTIE")),
    "%s %s or %s ! or if{ 0 %s }" % (v("ARRET"), v("SECTIONNEUR"), v("SELECTEUR"), w("SORTIE")),
    "%s %s != if{ %s %s %s 'GroupeParc'_n (&gt;K:2:SET_EXTERNAL_POWER) }" % (v("SORTIE"), v("ORDRE"), v("SORTIE"), w("ORDRE"), v("SORTIE")),
))


def bloc(ident, note, gabarits): return "\t\t<!-- %s -->\n\t\t<Component ID=\"%s\">\n%s\t\t</Component>\n" % (note, ident, gabarits)


# titre d'infobulle en texte libre : ecriture donnee par Asobo, devsupport 14125 ; TOOLTIPS_TITLE_ID n'accepte qu'un identifiant de traduction
INFOBULLE = "\t\t\t\t<SaveParameters ID=\"Interaction_Parameters\">\n\t\t\t\t\t<TOOLTIPS_TITLE>'%s'</TOOLTIPS_TITLE>\n\t\t\t\t\t<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>\n\t\t\t\t</SaveParameters>\n"


def gabarit(nom, **q): return "\t\t\t<UseTemplate Name=\"%s\">\n%s\t\t\t</UseTemplate>\n" % (nom, "".join(INFOBULLE % x.replace("'", "’") if k == "TITRE" else "\t\t\t\t<%s>%s</%s>\n" % (k, x, k) if x is not None else "\t\t\t\t<%s/>\n" % k for k, x in q.items()))


def visible(noeud, code): return gabarit("ASOBO_GT_Component_Visibility_Template", NODE_ID=noeud, COMPONENT_ID="VISIBILITE_" + noeud, VISIBILITY_CODE=code)


def anime(nom, code, **q): return gabarit("ASOBO_GT_Anim_Template", ANIM_NAME=nom, ANIM_CODE=code, **q)


def lueur(noeud, code): return gabarit("ASOBO_GT_Component_Emissive_Template", NODE_ID=noeud, EMISSIVE_CODE=code)


def clic(zone, ie, code, titre): return gabarit("ASOBO_CT_Simple_Interaction_Template", IN_BASE_NAME=zone, IE_NAME=ie, ON_EVENT=code, TITRE=titre, IE_TOOLTIP_DESCRIPTION_ID="@TT_Package.ACTION.TOGGLE", NO_TOOLTIP_VALUE=None)


NUIT, ROULE = "(E:TIME OF DAY, enum) 1 !=", "%s 0 &gt; %s 1 &lt; and" % (v("APPROCHE"), v("APPROCHE"))
SOUS_TENSION = "%s !" % v("SECTIONNEUR")                                          # arrivée secteur présente
ECRANS = (("ECRAN_ATTENTE", "%s %s 1 &lt; and" % (SOUS_TENSION, v("CABLE"))), ("ECRAN_BRANCHE", "%s %s 1 &gt;= and %s ! and" % (SOUS_TENSION, v("CABLE"), v("SORTIE"))), ("ECRAN_SERVICE", "%s %s and" % (SOUS_TENSION, v("SORTIE"))))
CLIGNOTE = "(E:SIMULATION TIME, second) 1.1 % 0.55 &lt;"


def texte(modele, noeuds, anims):
    """comportements complets, ou limités aux nœuds et animations qui existent (essais partiels)"""
    N, T = lambda z: z in noeuds, C.REGLAGES; premier = lambda *z: next((x for x in z if N(x)), None)
    T += bloc("GPU_SUITE", "Suite complète : arrivée, trappe, câble, mise sous tension, et retour. Voir l'en-tête de comportements_gpu.py", gabarit("ASOBO_Update_Template", UPDATE_FREQUENCY=30, UPDATE_CODE="\n\t\t\t\t\t" + SUITE + "\n\t\t\t\t"))
    la, sorti, pages, S = "%s 0 &gt;" % v("APPROCHE"), "%s 0 &gt;" % v("CABLE"), dict(ECRANS), {}; q = premier("CHARIOT__APPROCHE", "CHARIOT")
    if q: S[q] = la
    for n in sorted(noeuds):                                                       # chaque maillage porte aussi sa condition : la documentation ne dit pas si un nœud caché cache ses enfants
        b = re.sub("_(MESH|VITRES)$", "", n); mesh = n != b
        if b == "CABLE_RANGE" and mesh: S[n] = "%s %s 0 &lt;= and" % (la, v("CABLE"))
        elif b in ("CHAINE_CABLE", "CABLE_FIXE", "FICHE") and mesh: S[n] = sorti
        elif b in pages and mesh: S[n] = "%s %s and" % (la, pages[b])
        elif mesh or n.startswith(("CAISSE_", "CHASSIS_", "INT_", "PUPITRE_")): S[n] = la
    g = "".join(visible(n, code) for n, code in S.items())
    T += bloc("GPU_VISIBILITE", "Rien n'est affiché tant que le chariot n'est pas demandé ; câble rangé ou déroulé ; page de l'écran", g)
    A = {"GPU_APPROCHE": anime("GPU_APPROCHE", "%s sp0 1 3 l0 2 * - l0 * l0 * - 100 *" % v("APPROCHE")),                       # départ et arrêt doux
         "GPU_CABLE": anime("GPU_CABLE", "%s 100 *" % v("CABLE")),
         "GPU_SELECTEUR": anime("GPU_SELECTEUR", "%s 100 *" % v("SELECTEUR"), ANIM_LAG=60), "GPU_SECTIONNEUR": anime("GPU_SECTIONNEUR", "%s 100 *" % v("SECTIONNEUR"), ANIM_LAG=90),
         "GPU_ARRET_URGENCE": anime("GPU_ARRET_URGENCE", "%s 100 *" % v("ARRET"), ANIM_LAG=60), "GPU_BOUTON_MARCHE": anime("GPU_BOUTON_MARCHE", "(E:SIMULATION TIME, second) %s - sp0 l0 0 &gt;= l0 0.35 &lt; and 100 *" % v("MARCHE_T"), ANIM_LAG=60),
         "GPU_VENTILATEUR": anime("GPU_VENTILATEUR", "%s if{ (E:SIMULATION TIME, second) 400 * 100 %% } els{ 0 }" % v("SORTIE"), ANIM_WRAP="True")}
    A.update({n: anime(n, code, ANIM_LAG=60) for n, code in SOL.items()})
    T += bloc("GPU_MOUVEMENTS", "Mouvements : une animation par commande", "".join(t for n, t in A.items() if n in anims))
    if "GPU_PORTE" in anims and N("PORTE_MESH"):
        T += bloc("GPU_PORTE_FLANC", "Porte du flanc gauche : clic, le verrou puis la porte", gabarit("ASOBO_CT_Toggle_Interaction_Template", IN_BASE_NAME="PORTE_MESH", IE_NAME="GPU_PORTE", ANIM_NAME="GPU_PORTE", VAR_NAME=P + "PORTE", VAR_SCOPE="L:1", LERP_MANUALLY="True",
                                                                                             PROGRESS_VAR_NAME=P + "PORTE_POSITION", PROGRESS_PER_SECOND=.65, TITRE="Groupe de parc : porte", IE_TOOLTIP_DESCRIPTION_ID="@TT_Package.ACTION.OPEN_CLOSE", NO_TOOLTIP_VALUE=None))
    inverse = lambda n: "%s ! %s" % (v(n), w(n)); pret = "%s 1 &gt;= %s and %s ! and %s ! and" % (v("CABLE"), v("SELECTEUR"), v("ARRET"), v("SECTIONNEUR"))
    ZONES = (("CABLE_RANGE_MESH", "GPU_CLIC_CABLE", "1 %s" % w("BRANCHER"), "Groupe de parc : brancher le câble"), ("FICHE_MESH", "GPU_CLIC_FICHE", "0 %s 0 %s" % (w("BRANCHER"), w("DEMANDE")), "Groupe de parc : débrancher et renvoyer"),
             ("PUPITRE_MARCHE_LENTILLE", "GPU_CLIC_MARCHE", "(E:SIMULATION TIME, second) %s %s if{ 1 %s }" % (w("MARCHE_T"), pret, w("SORTIE")), "Groupe de parc : marche"), ("BOUTON_ARRET_MESH", "GPU_CLIC_ARRET", "0 %s" % w("SORTIE"), "Groupe de parc : arrêt"),
             ("ARRET_URGENCE_MESH", "GPU_CLIC_URGENCE", inverse("ARRET"), "Groupe de parc : arrêt d'urgence"), ("SELECTEUR_MESH", "GPU_CLIC_SELECTEUR", inverse("SELECTEUR"), "Groupe de parc : tension de sortie"), ("SECTIONNEUR_MESH", "GPU_CLIC_SECTIONNEUR", inverse("SECTIONNEUR"), "Groupe de parc : sectionneur général"))
    T += "".join(bloc(ie, titre, clic(z, ie, code, titre)) for z, ie, code, titre in ZONES if N(z))
    if "GPU_SOL_HAUTEUR" in anims:
        for q, z, cote, bout in ROUES:
            if N(z): T += bloc("GPU_SOL_" + q, "Sol en pente : molette sur la roue", gabarit("ASOBO_CT_Simple_Interaction_Template", IN_BASE_NAME=z, IE_NAME="GPU_SOL_" + q, ON_EVENT_INC=leve(cote, bout, CRAN), ON_EVENT_DEC=leve(cote, bout, -CRAN), TITRE="Groupe de parc : hauteur de la roue (molette)", NO_TOOLTIP_VALUE=None))
    eclairs = {"CHASSIS_DIODES_AV_G": "%s %s or" % (NUIT, ROULE), "CHASSIS_DIODES_AV_D": "%s %s or" % (NUIT, ROULE), "CHASSIS_DIODES_AR_G": "%s %s or" % (NUIT, ROULE), "CHASSIS_DIODES_AR_D": "%s %s or" % (NUIT, ROULE), "CAISSE_FEU_COTE_DIODE": "%s %s or" % (NUIT, ROULE),
               "CAISSE_DOMES_DIODES": "%s %s and" % (ROULE, CLIGNOTE), "PUPITRE_ECRAN": SOUS_TENSION, "PUPITRE_MARCHE_LENTILLE": v("SORTIE"), "PUPITRE_VOYANT_AR": SOUS_TENSION, "INT_CARTE_VOYANTS": SOUS_TENSION, "INT_CARTE_VOYANTS_AMBRE": "%s %s ! and" % (SOUS_TENSION, v("SORTIE")), "INT_REGLETTE_DIODES": "%s 0.05 &gt;" % ("(L:1:%sPORTE_POSITION, number)" % P)}
    T += bloc("GPU_LUMIERES", "Feux la nuit et pendant le roulage, gyrophares pendant le roulage, écran et voyants sous tension, éclairage intérieur porte ouverte", "".join(lueur(n, code) for n, code in eclairs.items() if N(n)))
    return T


if __name__ == "__main__":
    import xml.dom.minidom as X
    t = texte("TBM960_GROUPE_PARC", {"CHARIOT", "CHARIOT__APPROCHE", "CABLE_RANGE", "CABLE", "CABLE_FIXE", "FICHE", "ECRAN_ATTENTE_MESH", "ECRAN_BRANCHE_MESH", "ECRAN_SERVICE_MESH", "PORTE_MESH", "CABLE_RANGE_MESH", "FICHE_MESH", "PUPITRE_MARCHE_LENTILLE", "BOUTON_ARRET_MESH", "ARRET_URGENCE_MESH", "SELECTEUR_MESH", "SECTIONNEUR_MESH", "PUPITRE_ECRAN", "CHASSIS_DIODES_AV_G", "CAISSE_DOMES_DIODES", "ROUE_AV_G_MESH", "ROUE_AV_D_MESH", "ROUE_AR_G_MESH", "ROUE_AR_D_MESH"},
              {"GPU_APPROCHE", "GPU_CABLE", "GPU_SELECTEUR", "GPU_SECTIONNEUR", "GPU_ARRET_URGENCE", "GPU_BOUTON_MARCHE", "GPU_VENTILATEUR", "GPU_PORTE", "GPU_SOL_HAUTEUR", "GPU_SOL_ROULIS", "GPU_SOL_TANGAGE", "GPU_SOL_CABLE"})
    X.parseString("<a>%s</a>" % t); print("texte XML correct,", len(t), "caractères,", t.count("<Component "), "composants")
    for code in re.findall(r"<(?:UPDATE_CODE|ANIM_CODE|ON_EVENT|ON_EVENT_INC|ON_EVENT_DEC|VISIBILITY_CODE|EMISSIVE_CODE)>(.*?)</", t, re.S): assert code.count("{") == code.count("}") and code.count("(") == code.count(")"), code
