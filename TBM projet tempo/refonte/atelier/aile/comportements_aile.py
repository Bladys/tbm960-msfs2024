# -*- coding: utf-8 -*-
"""Comportements MSFS 2024 des ailes et du train principal du TBM 960 : volets et tout leur mécanisme, ailerons avec leurs spoilers, compensateur, train, amortisseurs, roues.

Sens des variables, relevé dans les gabarits du SDK (Generic/Shared/Helpers/Helpers.xml) et leur page d'animation : AILERON LEFT / RIGHT DEFLECTION PCT sont positives pour un virage à DROITE
(bord de fuite gauche vers le bas, droit vers le haut) ; GEAR ANIMATION POSITION va de 0 à 50 % du train rentré au train sorti, puis de 50 à 100 % quand l'amortisseur s'enfonce.
Nos animations : VOLET 0 = rentré, 100 = 34 degrés ; AILERON 0 = 20 degrés vers le bas, 50 = neutre, 100 = 15 degrés vers le haut (le spoiler et sa commande suivent) ; COMPENSATEUR_AILERON 0 = 14 degrés vers le bas, 100 = vers le haut ;
TRAIN_PRINCIPAL 0 = sorti et verrouillé, 100 = rentré ; AMORTISSEUR_PRINCIPAL 0 = détendu, 100 = enfoncé ; ROUE_PRINCIPALE un tour. Le même code vaut à droite : la pose y est symétrique, image par image."""
import comportements as C

VOLET_MAX = 34.0                                                                  # degrés [O]
# le train principal rentre et sort une jambe après l'autre : une seule pompe les alimente [films d'un TBM 850 sur vérins]. Fractions du temps total (10 s) : début et fin du mouvement de chaque jambe
LOI = {"D": (1.0, 0.0), "G": (1.131, .126)}       # l'animation de la jambe a deja son depart et son arrivee en douceur : la course est donc lineaire dans le temps ; la gauche part 0,8 s apres la droite (durees dans flight_model.cfg)


RECONNAISSANCE = "(A:SIM ON GROUND, Bool) sp0 l0 (L:1:TBM960_FEU_SOL, Bool) != (L:1:TBM960_FEU_SOL_PRET, Bool) ! or if{ 1 (&gt;L:1:TBM960_FEU_SOL_PRET, Bool) l0 (&gt;L:1:TBM960_FEU_SOL, Bool) 'CircuitReconnaissance'_n l0 (&gt;K:2:RECOGNITION_LIGHTS_SET) }"


def bloc(ident, note, corps): return "\t\t<!-- %s -->\n\t\t<Component ID=\"%s\">\n%s\t\t</Component>\n" % (note, ident, corps)


def gabarit(nom, **q): return "\t\t\t<UseTemplate Name=\"%s\">\n%s\t\t\t</UseTemplate>\n" % (nom, "".join("\t\t\t\t<%s>%s</%s>\n" % (k, x, k) for k, x in q.items()))


def anime(nom, code, **q): return gabarit("ASOBO_GT_Anim_Template", ANIM_NAME=nom, ANIM_CODE=code, **q)


def relevage(c, i):
    """0 = sorti, 100 = rentré ; ne dépend que de la position : aucun saut si la manette change de sens en plein mouvement."""
    a, b = LOI[c]
    return "(A:GEAR ANIMATION POSITION:%d, percent) 50 / %s0 max 1 min 1 r - 100 *" % (i, "" if a == 1 and not b else "%.3f * %.3f - " % (a, b))


def texte(modele, noeuds, anims):
    c, i, cote, mot = ("D", 2, "RIGHT", "droite") if modele.endswith(("DROITE", "DROIT")) else ("G", 1, "LEFT", "gauche"); T = C.REGLAGES; an = lambda n: n + "_" + c in anims
    if "_AILE_" in modele:
        if an("VOLET"): T += bloc("VOLET_" + c, "Volet : une seule animation pour le volet, ses chariots, ses galets, ses deux vérins à vis et les bielles", anime("VOLET_" + c, "(A:TRAILING EDGE FLAPS %s ANGLE, degrees) %g / 100 * 0 max 100 min" % (cote, VOLET_MAX)))
        if an("AILERON"): T += bloc("AILERON_" + c, "Aileron, spoiler, tambours et bielles ; la variable est positive pour un virage à droite", anime("AILERON_" + c, "50 (A:AILERON %s DEFLECTION PCT, percent) 2 / %s 0 max 100 min" % (cote, "+" if c == "D" else "-")))
        if c == "G": T += bloc("FEUX_RECONNAISSANCE", "Feux de reconnaissance des deux bouts d'aile : le vrai avion les allume de lui-même au sol, manuel 7.9.18 ; un premier ordre met le circuit d'accord au chargement (variable _PRET)", gabarit("ASOBO_Update_Template", UPDATE_FREQUENCY=2, UPDATE_CODE=RECONNAISSANCE))
        if an("COMPENSATEUR_AILERON") and c == "G": T += bloc("COMPENSATEUR_AILERON", "Compensateur de l'aileron gauche : il va à l'opposé de l'aileron", anime("COMPENSATEUR_AILERON_G", "(A:AILERON TRIM PCT, percent) 2 / 50 + 0 max 100 min"))
    else:
        if an("TRAIN_PRINCIPAL"): T += bloc("TRAIN_PRINCIPAL_" + c, "Jambe %s : relevage, vérin, portes et bielles ; les deux jambes bougent l'une après l'autre" % mot, anime("TRAIN_PRINCIPAL_" + c, relevage(c, i), ANIM_LAG=150))
        if an("AMORTISSEUR_PRINCIPAL"): T += bloc("AMORTISSEUR_PRINCIPAL_" + c, "Amortisseur, compas, porte basse et flexible", anime("AMORTISSEUR_PRINCIPAL_" + c, "(A:GEAR ANIMATION POSITION:%d, percent) 50 - 2 * 0 max 100 min" % i))
        if an("ROUE_PRINCIPALE"): T += bloc("ROUE_PRINCIPALE_" + c, "Roue et disque de frein", gabarit("ASOBO_ET_LANDING_Gear_%s_Tire_Template" % ("Right" if c == "D" else "Left"), ANIM_NAME="ROUE_PRINCIPALE_" + c, SKIP_NODE_SWAP="True"))
    return T


if __name__ == "__main__":
    import re, xml.dom.minidom as X
    from rpn import Rpn
    A = {n + s for n in ("VOLET", "AILERON", "COMPENSATEUR_AILERON", "TRAIN_PRINCIPAL", "AMORTISSEUR_PRINCIPAL", "ROUE_PRINCIPALE") for s in ("_G", "_D")}; CODE = {}
    for m in ("TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE", "TBM960_TRAIN_GAUCHE", "TBM960_TRAIN_DROIT"):
        t = texte(m, set(), A); X.parseString("<a>%s</a>" % t); CODE.update(re.findall(r"<ANIM_NAME>(\w+)</ANIM_NAME>\s*<ANIM_CODE>(.*?)</ANIM_CODE>", t)); print(m, "xml correct,", t.count("<Component "), "composants")
    r = Rpn(); lit = lambda n: r.execute(CODE[n])[-1]
    for d in (0, 10, 34): r.v["A:TRAILING EDGE FLAPS LEFT ANGLE"] = r.v["A:TRAILING EDGE FLAPS RIGHT ANGLE"] = d; print("volets %2d : %.1f %.1f" % (d, lit("VOLET_G"), lit("VOLET_D")))
    for p in (-100, 0, 100): r.v["A:AILERON LEFT DEFLECTION PCT"] = r.v["A:AILERON RIGHT DEFLECTION PCT"] = r.v["A:AILERON TRIM PCT"] = p; print("virage %4d : aileron gauche %.0f, droit %.0f, compensateur %.0f" % (p, lit("AILERON_G"), lit("AILERON_D"), lit("COMPENSATEUR_AILERON_G")))
    for sens, s in (("sortie", 100), ("rentree", 0)):
        r.v["A:GEAR HANDLE POSITION"] = s
        for t in range(0, 11): p = t / 10 if s else 1 - t / 10; r.v["A:GEAR ANIMATION POSITION:1"] = r.v["A:GEAR ANIMATION POSITION:2"] = 50 * p; r.v["A:GEAR ANIMATION POSITION"] = 50 * p; print("%s %2d s : gauche %5.1f droite %5.1f amortisseur %.0f" % (sens, t, lit("TRAIN_PRINCIPAL_G"), lit("TRAIN_PRINCIPAL_D"), lit("AMORTISSEUR_PRINCIPAL_G")))
    c = re.search(r"<UPDATE_CODE>(.*?)</UPDATE_CODE>", texte("TBM960_AILE_GAUCHE", set(), A)).group(1)
    for sol in (1, 1, 0, 0, 1): r.v["A:SIM ON GROUND"] = sol; n = len(r.k); r.execute(c); print("au sol", sol, "ordres envoyés :", r.k[n:])
    print("lues :", sorted(r.lues))
