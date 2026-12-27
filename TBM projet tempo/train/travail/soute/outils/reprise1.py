p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def bloc_(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i+1); s=s[:i]+neuf+s[j:]
bloc_("def panneau_avant():","# centre (y, a) et rayon du bourrelet",'''OUV_G = [(4.52, -14.30), (4.52, -22.58), (6.64, -22.58), (6.64, None)]                                    # bord de l'ouverture, a gauche puis a droite, en suivant K.DECOUPE_CLOISON ;
OUV_D = [(-6.64, None), (-6.64, -22.58), (-6.24, -22.58), (-6.24, -17.02), (-4.52, -17.02), (-4.52, -14.30)]      # le cran de droite est releve de 0,28 : le corps du verin rentre y passe


def _sol_av(L): return [(x, sol(x, -75.05) if y is None else y) for x, y in L]


def panneau_avant():
    """Tole kaki derriere la cloison, en U renverse : elle suit la decoupe de la cloison, sauf en haut ou le bord de la vraie ouverture descend a y -14,3 [V]."""
    s = lambda x: sol(x, -75.05); c = [(7.52, -8.80), (-7.52, -8.80), (-7.52, s(7.52))] + _sol_av(OUV_D) + _sol_av(OUV_G) + [(7.52, s(7.52))]
    return extrusion(c, A_PAN, A_PAN + .08, fin=KAKI)


def cadre():
    """Encadrement de l'ouverture : corniere rivee, aile tournee vers l'arriere [E], et lisere clair pince sur le bord superieur [V].
    La fiche demandait deux montants blancs a rangee de trous : sur l'image a 410 s cette bande blanche est la corniere de charniere de la trappe gauche (ses cinq trous sont au pas regulier le long de l'avion, 1,2 px d'ecart, contre 9 px pour un montant)."""
    L = [(-.012, -.02), (-.012, .30), (.010, .33), (.045, .33), (.065, .30), (.065, .085), (.095, .055), (.47, .055), (.50, .03), (.50, -.02)]; p = Piece(); r = rivet()
    for T in (_sol_av(OUV_G), _sol_av(OUV_D)):
        p = p + cordon(T, L, KAKI); T = np.array(T); D = np.diff(T, axis=0)
        for k, d in enumerate(D):
            l = np.linalg.norm(d); d = d / l; n = v_(-d[1], d[0]); m = max(1, round(l / 1.45))
            if l < 1.0: continue
            for i in range(m): x, y = T[k] + d * l * (i + .5) / m + n * .285; p = p + r.T(repere((x, y, A_PAN - .052), (0, 0, -1)))
    S = [[(x, y, a) for y, a in [(-14.34, -74.985), (-14.365, -75.01), (-14.365, -75.235), (-14.33, -75.27), (-14.11, -75.27), (-14.08, -75.235), (-14.08, -75.05), (-14.10, -74.985)]] for x in (-4.44, -2.2, 0, 1.9, 3.62)]
    return p + anneaux(S, "mastic_creme")


''')
bloc_("def feston(","def mastic():",'''def feston(r=.055):
    """Une maille du lacage : boucle en V arrondi, pointe vers -v ; les deux brins passent sous la maille suivante. Peinte comme les matelas [V]."""
    return balaye([(-.255, .22, -.03), (-.215, -.10, .062), (0, -.43, .112), (.215, -.10, .062), (.255, .22, -.03)], r, 5, KAKI, aplat=(1.25, .8, (0, 0, 1)))


def joint_lace():
    """Lacage du joint transversal entre les deux matelas : mesure sur la paroi droite [V], prolonge au plafond et a gauche [E]."""
    m = feston(); P = []; pas = .64; n = int((25.0 - 10.05) / pas)
    for k in range(n):
        y = -10.15 - pas * k
        if not -15.75 < y < -13.35: P.append(m.T(MPD @ tra(-A_LACE, y, .045)))                                   # interrompu sous la platine des deux raccords du module verin
        P.append(m.T(SYM @ MPD @ tra(-A_LACE, y, .045) @ rot("Z", 180) @ rot("X", 0)))
    for k in range(int(12.3 / pas)): P.append(m.T(MPL @ tra(-A_LACE, 6.05 - pas * k, .045)))
    return somme(P)


''')
bloc_("# ================================================================== gaine orange","# ================================================================== paroi arriere : passe-cloison",'''# ================================================================== gaine orange
G_X, G_A, G_R, G_C, G_RC, G_ANG, G_BOUT = 2.70, -71.80, 1.93, -13.42, 2.05, 70.0, .15      # x et a de l'axe vertical, rayon, hauteur du debut du coude, rayon du coude, angle, bout droit
G_L = G_RC * math.radians(G_ANG) + G_BOUT


def _axe_gaine(s):
    """Point et tangente de l'axe a la distance s du debut du coude (s < 0 : partie droite verticale)."""
    L = G_L - G_BOUT; f = math.radians(G_ANG) * min(max(s / L, 0), 1); c = v_(G_X, G_C - G_RC * math.sin(f), G_A - G_RC * (1 - math.cos(f))); t = v_(0, -math.cos(f), -math.sin(f))
    return c + t * (s if s < 0 else max(s - L, 0)), t


def gaine_orange():
    """Grosse gaine en silicone, bouche presque verticale ouverte vers l'arriere : on voit d'en bas l'interieur noir et le dessous orange de la levre [V]."""
    n = 36; L = G_L; ri = G_R - .20; S, F = [], []
    for s in (-.95, -.05, .5, 1.0, 1.5, 2.0, L - .10): c, t = _axe_gaine(s); S.append(rond(c, t, G_R, n)); F.append("silicone_orange")
    for s, r in ((L - .02, G_R - .03), (L, G_R - .10), (L - .02, ri + .03), (L - .12, ri), (L - .60, ri - .02)): c, t = _axe_gaine(s); S.append(rond(c, t, r, n)); F.append("silicone_orange")
    for s in (1.25, .5, -.25): c, t = _axe_gaine(s); S.append(rond(c, t, ri - .02, n)); F.append(NOIR)
    p = anneaux(S, F[1:-3] + [NOIR] * 3, lg=11.0); c, t = _axe_gaine(-.42); M = repere(c, t, (0, 0, -1))
    # collier sombre et ses trois fixations
    p = p + revolution([(-.24, G_R - .04), (-.24, G_R + .05), (-.20, G_R + .08), (.20, G_R + .08), (.24, G_R + .05), (.24, G_R - .04)], 32, "composite_noir", ferme=True).T(M)
    for th in (-52, 8, 68): p = p + (tige(-.32, .32, .085, 8, CADM).T(rot("X", 90)) + boite((-.12, .02), (-.16, .16), (-.12, .12), CADM) + six_pans(.25, .13, fin=CADM).T(rot("X", 90) @ tra(0, 0, .28))).T(M @ rot("Z", th) @ tra(G_R + .13, 0, 0))
    # embout metallique conique, coude et bride sur le panneau avant [E]
    S = [rond((G_X, y, G_A), (0, 1, 0), r, 24) for y, r in ((-12.95, 1.70), (-12.30, 1.70), (-12.02, 1.29), (-11.86, 1.15))]; r = -G_A + A_PAN + 3.28 - 1.8 + 1.8; r = 1.45
    for f in (22.5, 45, 67.5, 90): f = math.radians(f); S.append(rond((G_X, -11.86 + r * math.sin(f), G_A - r * (1 - math.cos(f))), (0, math.cos(f), -math.sin(f)), 1.15, 24))
    S.append(rond((G_X, -11.86 + r, -75.03), (0, 0, -1), 1.15, 24)); p = p + anneaux(S, "alu_brut"); B = repere((G_X, -11.86 + r, A_PAN + .08), (0, 0, 1))
    p = p + revolution([(-.02, 1.10), (-.02, 1.60), (.07, 1.60), (.09, 1.58), (.09, 1.10)], 24, "alu_brut", ferme=True).T(B)
    for k in range(6): p = p + six_pans(.25, .15, fin=VISS).T(B @ rot("Z", 60 * k + 30) @ tra(1.40, 0, .08))
    return p


def cable_gaine():
    """Petit cable clair qui passe sous la gaine et finit par une bille et un embout [V] ; sa profondeur, ses attaches [E]."""
    a = -71.95; P = souple([(6.72, -16.55, -73.55), (6.50, -17.28, -72.6), (5.80, -17.66, a), (5.02, -17.74, a), (4.0, -17.72, a), (3.2, -17.69, a), (2.55, -17.68, a)], .8); p = balaye(P, .055, 6, "cable_blanc"); M = repere((2.52, -17.68, a), (-1, 0, 0))
    p = p + revolution([(-.17, 0), (-.12, .12), (0, .17), (.12, .12), (.17, 0)], 10, VISS, seuil=60).T(M) + revolution([(.10, 0), (.10, .065), (.44, .065), (.44, .15), (.48, .19), (.98, .19), (1.02, .16), (1.02, 0)], 12, "acier_nu", seuil=40).T(M)
    # patte pliee qui tient l'embout, pendue sous la gaine
    q = [(1.84, -17.45, a), (1.84, -17.20, a - .02), (1.95, -16.62, a - .16), (2.02, -16.45, a - .20)]; return p + anneaux([[(x + u, y, z + w) for u, w in ((-.17, -.025), (.17, -.025), (.17, .025), (-.17, .025))] for x, y, z in q], "alu_brut") + rivet(.09, .05, VISS).T(repere((1.90, -16.90, a - .12), (0, .25, -1)))


''')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
