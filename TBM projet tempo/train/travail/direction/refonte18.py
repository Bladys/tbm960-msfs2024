"""refonte18 : libelles qui disent ce que fait la piece, provenances completees, un plat de la vis arriere du socle tourne vers la bague de tete."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
i = t.index('    d(bague_tete, "DIR_BAGUE_TETE"'); j = t.index("    return T\n", i)
t = t[:i] + '''    d(bague_tete, "DIR_BAGUE_TETE", "TOURNANT", "Bague de tête, goupillée sur le tube tournant : elle porte la came de direction", "[C] T700A3250022600, [P]", (0, 7.5, 0))
    d(bouchon_tete, "DIR_BOUCHON_TETE", "TOURNANT", "Bouchon qui ferme le haut du tube tournant, tenu par un écrou goupillé", "[C], niveau [E]", (0, 9.0, 0))
    d(came, "DIR_CAME", "TOURNANT", "Came en fer à cheval : les deux galets poussent son bord arrière pour orienter la roue", "[C] T700A3250013900, place [P], oreille droite mise à fleur du bord arrière [E]", (0, 11.0, 0))
    d(butee, "DIR_BUTEE", "TOURNANT", "Butée réglable au bout du bras gauche de la came, bloquée par un contre-écrou", "[C]", (0, 11.0, -2.5))
    d(visserie_came, "DIR_VISSERIE_CAME", "TOURNANT", "Vis de la came et leurs traits de peinture rouge, qui montrent si une vis a tourné", "[C]", (0, 13.5, 0), 1)
    for s, c, l in ((1, "G", "gauche"), (-1, "D", "droit")):
        g = "LEVIER_GALET_" + c; x = s * 6.0
        d(lambda s=s: arbre(s), "DIR_ARBRE_" + c, g, "Arbre cannelé " + l + " : il relie le levier à galet, en haut, au levier du bas", "[C] T700A3250005100", (x, 0, -2.0))
        d(lambda s=s: levier_galet(s), "DIR_LEVIER_GALET_" + c, g, "Levier à galet " + l + " : il pousse la came pour tourner la roue", "[C] T700A32500091" + ("09" if s > 0 else "08"), (x, 4.0, -2.0))
        d(lambda s=s: galet(s), "DIR_GALET_" + c, g, "Galet d'acier du levier " + l + ", qui roule sur la came, et son manchon blanc", "[C]", (x, 6.5, -2.0))
        if s > 0:
            d(levier_bas_g, "DIR_LEVIER_BAS_G", g, "Levier bas gauche, entraîné par la bielle de liaison", "[C] T700A3250015000, bras aplati et hauteur des rebords au bout [E]", (x, -4.0, 0))
        else:
            d(levier_v, "DIR_LEVIER_V", g, "Levier en V, en bas de l'arbre droit : la bielle de direction le tourne, il entraîne la bielle de liaison", "[C] T700A3250012000, bras avant et extérieur aplatis [E]", (x, -4.0, 0))
        d(lambda s=s: boulon_galet(s) + boulons_bas(s), "DIR_VISSERIE_" + c, g, "Boulons qui serrent les deux leviers sur les cannelures de l'arbre " + l, "[C]", (x, 0, -5.0), 1)
    d(bielle_liaison, "DIR_BIELLE_LIAISON", "BIELLE_LIAISON", "Bielle de liaison : elle fait tourner ensemble les leviers gauche et droit", "[C] T700A3250011002, largeur hors tout et fente des chapes [E]", (0, -5.0, 5.0))
    d(bielle, "DIR_BIELLE", "BIELLE_DIRECTION", "Bielle de direction, du levier-relais au levier en V, réglable à ses deux bouts", "[C] T700A3250017000, hauteur des joues [E]", (-6.0, -4.0, 0))
    d(relais, "DIR_RELAIS", "LEVIER_RELAIS", "Levier-relais : il renvoie le mouvement des pédales vers la bielle de direction", "[C] T700A3250007000", (0, -6.0, 0))
    d(support_relais, "DIR_SUPPORT_RELAIS", "FIXE", "Ferrure qui tient le pivot du levier-relais sur la cloison", "forme [E]", (-5.0, 0, -3.0))
    d(visserie_support, "DIR_VISSERIE_SUPPORT", "FIXE", "Axe du levier-relais et vis de sa ferrure", "[E]", (-5.0, 3.0, -1.0), 1)
    d(tube_ressort, "DIR_TUBE_RESSORT", "BIELLE_RESSORT", "Tube à ressort : il transmet la poussée des pédales au levier-relais en l'adoucissant", "[C] T700A3250019000 ; longueur, place du graisseur, fente et bout biseauté de la chape avant [E]", (0, -5.0, -6.0))
    d(shimmy_socle, "DIR_SHIMMY_SOCLE", "JAMBE", "Socle fixe de l'amortisseur de battement de la roue (shimmy), vissé sur la jambe", "[C], têtes de vis [E]", (0, 13.0, 4.0))
    d(shimmy_doigt, "DIR_SHIMMY_DOIGT", "TOURNANT", "Plaque à doigt vissée sur la came : elle entraîne l'amortisseur de shimmy", "[C]", (0, 15.0, 0))
    d(shimmy_corps, "DIR_SHIMMY_CORPS", "AMORT_CORPS", "Corps de l'amortisseur de shimmy, qui freine les battements rapides de la roue", "[E]", (0, 17.0, 2.0))
    d(shimmy_tige, "DIR_SHIMMY_TIGE", "AMORT_TIGE", "Tige chromée de l'amortisseur de shimmy, poussée et tirée par le doigt de la came", "[E]", (0, 17.0, -2.0))
''' + t[j:]
r('rot("Z", 11 + 23 * i)) + rondelle(h + .002, .222, .034, 12)).T(vert(x + a, z + b))', 'rot("Z", (0, 34, 57)[i])) + rondelle(h + .002, .222, .034, 12)).T(vert(x + a, z + b))')
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
