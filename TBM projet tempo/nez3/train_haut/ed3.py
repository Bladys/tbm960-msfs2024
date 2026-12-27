# Constat 10 : pied de l'oeil arriere, durites
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def lit(f): return open(S + f, encoding="utf-8", newline="").read()
def ecrit(f, t): open(S + f, "w", encoding="utf-8", newline="").write(t)
def bloc_(f, debut, fin, neuf):
    t = lit(f); assert t.count(debut) == 1, debut; a = t.index(debut); b = t.index(fin, a); ecrit(f, t[:a] + neuf + t[b:]); print(f, debut[:50])
def rempl(f, L):
    t = lit(f)
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:100]); t = t.replace(a, b)
    ecrit(f, t); print(f, len(L))
V = "pieces_train_verin.py"
bloc_(V, "def support_ar():", "def _bout(p, d, r=.27, l=.80):", '''def support_ar():
    """Pied forge fixe a la paroi droite, qui porte en porte-a-faux l'axe de l'oeil arriere. Cote roue on ne voit que l'oeil rond et sombre du verin, une rondelle et l'ecrou a creneaux au milieu, devant la
    paroi nue : image 6:50 de la video d'un TBM 900 [V]. Le pied, cache derriere l'oeil, est estime ; il est serre par l'exterieur de la paroi [E]. Le bout de l'axe reste a plus de 8 mm du pneu rentre."""
    yp = -PAROI; Mx = repere((0, 0, 0), (0, 1, 0), (0, 0, 1))
    p = revolution([(1.235, 0), (1.235, .76), (1.275, .80), (1.80, .80), (2.10, .83), (2.36, .91), (2.56, 1.04), (2.68, 1.20), (2.73, 1.36), (2.765, 1.42), (2.81, 1.45), (yp - .012, 1.45), (yp - .012, 0)], 30, CORPS, seuil=38).T(Mx)
    p = p + rond(-1.225, 1.40, .50, 18, ACIER).T(Mx) + revolution([(1.205, 0), (1.205, .70), (1.225, .72), (1.262, .72), (1.275, .705), (1.275, 0)], 24, SOMBRE, seuil=40).T(repere((0, 0, 0), (0, -1, 0), (0, 0, 1)))
    return (p + ecrou_goupille(.95, .20, .36, ACIER, .12, n=14).T(repere((0, -1.265, 0), (0, -1, 0), norme((1, 0, .4))))).T(ME)


''')
bloc_(V, "    # deux gaines anti-feu : de la paroi droite", "# ================================================================== ATTACHES", '''    # deux grosses durites anti-feu lisses, d'un raccord a l'autre [V] (image 6:50 d'un TBM 900) ; la place du verin impose leur passage au ras de la decoupe de la cloison [E]
    for k, P in enumerate((DURITE_A, DURITE_B)):
        c, b = _coude((P[0][1], -86.6), av); P = souple([v_(q_) for q_ in P], 1.0); l = longueur(P)[-1]; d = norme(P[-1] - P[-2]); p = p + c + _embout_durite(b, av) + balaye(P, .37, 12, "flexible_rouge")
        if k == 0:                                                              # A : longe la paroi, puis un raccord coude dans le cadre de la cloison ; bandes de reperage bleue, jaune et blanche pres de ce bout [V]
            c, b = _coude_tole((-6.93, -21.15, A_CADRE), (0, 0, -1), (0, 1, 0)); p = p + c + _embout_durite(b, (0, 1, 0))
            for s, fin in ((l - 1.98, "silicone_bleu"), (l - 1.67, "jaune_vif"), (l - 1.36, "cable_blanc")): a, t = au_long(P, s); p = p + rond(-.155, .155, .400, 14, fin).T(repere(a, t))
            a, t = au_long(P, 4.3); x = -K.DEMI_SOUTE + .012; M = repere(a, t, (-1, 0, 0)); d = a[0] - x                                # collier coussine sur la paroi
            p = p + rond(-.20, .20, .42, 14, "caoutchouc_noir").T(M) + rond(-.15, .15, .445, 14, "inox").T(M) + boite((.40, d - .01), (-.09, .11), (-.13, .13), fin="inox").T(M) + boite((d - .07, d), (-.12, .62), (-.15, .15), fin="inox").T(M) + vis6(.28, .13, "visserie", 0).T(M @ repere((d - .07, .42, 0), (-1, 0, 0)))
        else:                                                                   # B : manchon serti apres le premier coude, ligature blanche au passage de la cloison [V], puis raccord coude sur un petit bloc boulonne au rebord fixe du puits [E]
            a, t = au_long(P, 2.7); p = p + revolution([(-.46, 0), (-.46, .385), (-.42, .412), (-.12, .412), (-.09, .435), (.09, .435), (.12, .412), (.42, .412), (.46, .385), (.46, 0)], 14, ALU, seuil=40).T(repere(a, t))
            i = int(np.abs(P[:, 2] + 73.4).argmin()); M = repere(P[i], norme(P[i + 1] - P[i - 1]), (1, 0, 0)); p = p + rond(-.07, .07, .392, 14, "cable_blanc").T(M) + boite((.34, .50), (-.10, .10), (-.11, .11), fin="cable_blanc", chanfrein=.02).T(M)
            c, b = _coude_tole((-6.44, -22.95, -58.88), (0, 1, 0), (0, .12, -1)); p = p + c + _embout_durite(b, (0, .12, -1))
            p = p + bloc([(-6.76, -23.98), (-6.17, -23.98), (-6.17, -22.94), (-6.76, -22.94)], 0, .84, .05, CORPS, bas=.05).T(tra(0, 0, -59.30)) + somme([vis6(.25, .11, "visserie", 0).T(repere((-6.17, -23.46, a_), (1, 0, 0))) for a_ in (-59.10, -58.66)])
    return p


# Trajets des deux durites, du premier raccord (paroi droite) au dernier. A passe devant le pied du verin ; B passe derriere, puis sous le verin et au-dessus de la bielle de direction.
DURITE_A = [(-6.928, -14.0, -85.18), (-6.92, -14.02, -83.5), (-6.90, -14.15, -82.0), (-6.86, -14.9, -80.0), (-6.84, -16.2, -78.15), (-6.86, -17.7, -76.75), (-6.91, -18.85, -75.95), (-6.93, -19.73, -75.80)]
DURITE_B = [(-6.928, -15.15, -85.18), (-6.92, -15.25, -84.2), (-6.82, -16.2, -82.8), (-6.68, -17.8, -81.5), (-6.62, -19.3, -81.05), (-6.60, -20.6, -80.55), (-6.48, -21.4, -79.0), (-6.20, -21.95, -77.0), (-5.95, -22.14, -75.0), (-6.05, -22.12, -73.0), (-6.30, -22.08, -70.2), (-6.46, -22.05, -67.0),
            (-6.46, -22.10, -63.5), (-6.44, -22.32, -60.29)]
A_CADRE = -75.32                                    # face arriere du cadre de la decoupe de la cloison


def _embout_durite(b, d):
    """Embout lisse d'une grosse durite, son ecrou et sa bague sertie, visses sur le raccord qui finit en b ; d : du raccord vers la durite."""
    return (six_pans(.60, .36, fin=ALU) + rond(.34, 1.02, .235, 10, ALU) + rond(.90, 1.55, .412, 14, ALU)).T(repere(b, d))


def _coude_tole(p, n, vers, h=.46, l=.42):
    """Comme _coude, mais sur une tole quelconque : p, point de la tole ; n, sa normale."""
    a = v_(p); n = norme(n); b = a + n * h; c = b + norme(vers) * l; return balaye(coude([a - n * .02, b, c], .24, 45), .185, 9, ALU) + six_pans(.66, .24, fin=ALU).T(repere(a, n)), c


''')
t = lit(V); i = t.index("VERIN_SUPPORT_AR", t.index("def pieces")); print(t[i - 200:i + 400]); i = t.index("VERIN_FLEXIBLES", t.index("def pieces")); print(t[i - 100:i + 400])
