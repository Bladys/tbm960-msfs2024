# Constats 9 et 10
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def lit(f): return open(S + f, encoding="utf-8", newline="").read()
def ecrit(f, t): open(S + f, "w", encoding="utf-8", newline="").write(t)
def rempl(f, L):
    t = lit(f)
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:100]); t = t.replace(a, b)
    ecrit(f, t); print(f, len(L))
def bloc_(f, debut, fin, neuf):
    t = lit(f); a = t.index(debut); b = t.index(fin, a); ecrit(f, t[:a] + neuf + t[b:]); print(f, debut[:40])
V = "pieces_train_verin.py"
bloc_(V, "def support_ar():", "def _bout(p, d, r=.27, l=.80):", '''def support_ar():
    """Pied forge fixe a la paroi droite, qui porte en porte-a-faux l'axe de l'oeil arriere. Cote jambe on ne voit que le bout rond et sombre du verin, une rondelle et l'ecrou a creneaux au milieu, sur la paroi nue :
    video d'un TBM 900 [V]. Le pied, cache derriere l'oeil, et sa fixation par l'exterieur de la paroi sont estimes [E]. L'ecrou s'arrete a plus de 7 mm du pneu rentre."""
    yp = -PAROI; Mx = repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); T3 = [(1.62 * math.cos(math.radians(t)), 1.62 * math.sin(math.radians(t))) for t in (0, 125, 235)]
    f = union(cylindre((0, 1.235, 0), (0, yp - .15, 0), .82, .06, 1.02), prisme(enveloppe([(x, y, .46) for x, y in T3], 28), Mx, yp - .24, yp - .012, .06), r=.24)
    for z, x in T3:
        d = norme((x, 0, z)); f = union(f, prisme([(.3, 1.55), (.80, 1.55), (1.60, yp - .20), (1.60, yp - .10), (.3, yp - .10)], repere((0, 0, 0), np.cross(d, (0, 1, 0)), d), -.15, .15, .05), r=.16)
    o = usine(f, (-2.0, 1.20, -1.75), (2.0, yp, 2.2), "support", 520, CORPS, ME, .05, soin=[((0, 1.235, 0), (0, 1.8, 0), .82)], plan=40)
    p = rond(-1.225, 1.40, .50, 18, ACIER).T(Mx) + revolution([(1.205, 0), (1.205, .70), (1.225, .72), (1.27, .72), (1.27, 0)], 22, SOMBRE).T(repere((0, 0, 0), (0, -1, 0), (0, 0, 1)))
    p = p + ecrou_goupille(.95, .20, .36, ACIER, .12, n=0).T(repere((0, -1.265, 0), (0, -1, 0), norme((1, 0, .4)))); return reunit("VERIN_SUPPORT_AR", o, p.T(ME))


''')
bloc_(V, '''    # deux gaines anti-feu : de la paroi droite''', "# ================================================================== ATTACHES", '''    # deux grosses durites anti-feu lisses, d'un raccord a l'autre [V] (image 6:50 d'un TBM 900, camera calee) ; la place du verin impose leur passage dans la decoupe de la cloison [E]
    for k, P in enumerate((DURITE_A, DURITE_B)):
        c, b = _coude((P[0][1], -86.6), av); P = souple([v_(q_) for q_ in P], 1.25); d = norme(P[-1] - P[-2]); p = p + c + _embout_durite(b, av) + balaye(P, .37, 12, "flexible_rouge")
        if k == 0:                                                              # A : longe la paroi, puis un raccord coude dans le panneau de la cloison ; bandes de reperage bleue, jaune, blanche pres de ce bout [V]
            c, b = _coude_tole((-6.93, -21.15, -75.09), (0, 0, -1), (0, 1, 0)); p = p + c + _embout_durite(b, (0, 1, 0)); l = longueur(P)[-1]
            for s, fin in ((l - 2.02, "silicone_bleu"), (l - 1.70, "jaune_vif"), (l - 1.38, "cable_blanc")): a, t = au_long(P, s); p = p + rond(-.155, .155, .400, 14, fin).T(repere(a, t))
            a, t = au_long(P, 4.1); x = -K.DEMI_SOUTE + .012; M = repere(a, t, (-1, 0, 0)); d = a[0] - x                # collier coussine sur la paroi
            p = p + rond(-.20, .20, .42, 14, "caoutchouc_noir").T(M) + rond(-.15, .15, .445, 14, "inox").T(M) + boite((.38, d - .01), (-.09, .11), (-.13, .13), fin="inox").T(M) + boite((d - .07, d), (-.12, .62), (-.15, .15), fin="inox").T(M) + vis6(.28, .13, "visserie", 0).T(M @ repere((d - .07, .42, 0), (-1, 0, 0)))
        else:                                                                   # B : union au milieu, collier sur le bord de la decoupe, puis traversee portee par le moignon de l'attache droite [E]
            a, t = au_long(P, 6.9); p = p + (rond(-.95, .95, .30, 12, ALU) + rond(-1.05, -.34, .415, 14, ALU) + rond(.34, 1.05, .415, 14, ALU) + six_pans(.78, .30, fin=ALU, z0=-.15)).T(repere(a, t))
            i = int(np.abs(P[:, 2] + 74.72).argmin()); a, t = P[i], norme(P[i + 1] - P[i - 1]); p = p + rond(-.20, .20, .42, 14, "caoutchouc_noir").T(repere(a, t)) + rond(-.15, .15, .445, 14, "inox").T(repere(a, t))
            p = p + boite((-5.02, a[0] - .36), (a[1] - .15, a[1] + .15), (-74.845, -74.775), fin="inox", chanfrein=.02) + vis6(.28, .13, "visserie", 0).T(tra(-4.80, a[1], -74.775))
            e = P[-1]; z = A_TRAV - e[2]; p = p + (_embout_durite(e - d * 1.0, d) + rond(1.0, z + .55, .17, 10, ALU) + six_pans(.66, .22, fin=ALU, z0=z - .22) + six_pans(.60, .26, fin=ALU, z0=z + .11)).T(I4 if abs(d[2]) > 2 else I4)
    return p


DURITE_A = [(-6.93, -14.0, -85.18), (-6.92, -14.0, -84.2), (-6.90, -14.1, -82.3), (-6.88, -14.9, -80.1), (-6.88, -16.3, -78.1), (-6.90, -17.7, -76.55), (-6.93, -18.9, -75.75), (-6.93, -19.73, -75.55)]
DURITE_B = [(-6.93, -15.15, -85.18), (-6.90, -15.15, -84.2), (-6.45, -15.10, -82.2), (-5.75, -15.08, -80.0), (-4.90, -15.25, -77.6), (-4.02, -15.55, -75.2), (-4.55, -15.80, -73.0), (-5.80, -16.0, -70.7), (-6.42, -16.4, -68.2), (-6.50, -17.2, -65.4), (-6.52, -18.7, -63.2), (-6.62, -20.2, -61.6),
            (-6.85, -21.15, -60.0), (-6.95, -21.35, -58.5)]
A_TRAV = -56.35                                     # face arriere de la patte qui tient le bout avant de la durite B


def _embout_durite(b, d):
    """Embout lisse d'une grosse durite et son ecrou, visses sur le raccord qui finit en b ; d : du raccord vers la durite."""
    return (six_pans(.60, .36, fin=ALU) + rond(.34, 1.02, .235, 10, ALU) + rond(.92, 1.62, .415, 14, ALU)).T(repere(b, d))


def _coude_tole(p, n, vers, h=.46, l=.42):
    """Comme _coude, mais sur une tole quelconque : p, point de la tole ; n, sa normale."""
    a = v_(p); n = norme(n); b = a + n * h; c = b + norme(vers) * l; return balaye(coude([a - n * .02, b, c], .24, 45), .185, 9, ALU) + six_pans(.66, .24, fin=ALU).T(repere(a, n)), c


''')
print("a verifier a la main : fin de la durite B")
