# deuxieme passe : compas (anneau, levier), contacteur, conduits, colliers, valve et bouchons du collier
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def coupe(debut,fin,neuf):
    global s
    assert s.count(debut)==1,(s.count(debut),debut); i=s.index(debut); j=s.index(fin,i); s=s[:i]+neuf+s[j:]
r("AV.tolist(), AR.tolist()))","AV.tolist(), AR.tolist(), [np.round(np.asarray(q, float), 4).tolist() for q in (FEN, CONT, CRETE, D_TETE, PATTE, LEVIER, MV.ANNEAU, MV.T_ANNEAU)], FRONT(0), FRONT(9), OUV))")
# ---- levier du contacteur
coupe("def _levier(r):","def _compas(haut):",'''UC, ZC, H_DOIGT = 3.05, 1.00, 1.80                                                      # axe vertical du contacteur (u, d) et hauteur du bas de son poussoir [M] AVEX arriere, AOPA de face, photos Daher b et e
_s0 = norme(S0 - H0); _w0 = np.cross(np.array([-1.0, 0, 0]), _s0); _sw = lambda u, h, d: (-u, float((P(0, h, d) - P(0, H0[1], H0[2])) @ _s0), float((P(0, h, d) - P(0, H0[1], H0[2])) @ _w0))      # point du repere jambe (au repos) -> repere du compas superieur
LEVIER = [(-1.80, .50, -.10), (-1.98, .42, -.80), (-2.38, .10, -1.58), _sw(UC - .05, H_DOIGT - .25, ZC + .05)]      # levier : du pied exterieur vers l'arriere et l'exterieur [M] photo Daher e


''')
r("    PUS = np.eye(4); LV = lambda u, r: P(-u, *_levier(r))\n","    PUS = np.eye(4)\n")
coupe("        A, t = MV.ANNEAU * P(-1, 1, 1)","    return f, []\n\n\ndef champ_compas_h",'''        A, t = MV.ANNEAU * P(-1, 1, 1), norme(MV.T_ANNEAU * P(-1, 1, 1)); f = union(f, capsule(P(-1.42, 2.22, .08), P(-1.83, 2.42, .52), .20, .16), r=.10)
        f = union(moins(f, cylindre(A - t, A + t, .46, .01)), moins(cylindre(A - t * .25, A + t * .25, .60, .05), cylindre(A - t, A + t, .46, .01), r=.04), r=.08)
        L_ = coude(LEVIER, .5, 20); k = longueur(L_) / longueur(L_)[-1]; f = union(f, boudin(L_, .25 - .10 * k, ((0, 1, 0), 1.25)), r=.12); E = P(*LEVIER[3]); f = union(f, cylindre(E + P(0, .20, 0), E - P(0, .235, 0), .235, .05), r=.06)
''')
r('dep=(_compas, _levier)','dep=(_compas,)')
# ---- contacteur
coupe("ZC, YC = H0[2]","C1 = [",'''CT = repere((2.04 - .5 * .46, 0, -.65 + .866 * .46), (0, 1.0, 0), (.866, 0, .5))          # equerre du contacteur, contour vu de dessus : x le long de la patte, y vers l'arriere, z = hauteur
VIS_PATTE = [(.476, 3.81), (.909, 3.64), (.348, 2.83)]                                      # trois vis a tete noire [M] AVEX arriere : (le long de la patte, hauteur)


def p_contacteur():
    """equerre du contacteur : plaque arriere cernee de mastic noir, semelle, tablette et gousset"""
    c = rect(1.24, 1.92, .16, .60, -3.33); q = bloc(c, .0, .10, .025, "train_blanc").T(PATTE) + bloc(rentre(c, -.045), -.02, .035, .012, "joint_noir").T(PATTE)
    for x, h in VIS_PATTE: q = q + revolution([(.08, 0), (.08, .25), (.12, .25), (.14, .215), (.22, .19), (.27, .11), (.28, 0)], 12, "anodise_noir", seuil=50).T(PATTE @ tra(x, -h, 0)) + six_pans(.32, .13, fin="visserie").T(PATTE @ tra(x, -h, -.58) @ rot("X", 180))
    q = q + bloc(adouci([(.10, 2.50), (1.22, 2.50), (1.22, 3.25), (1.08, 4.20), (.10, 4.20)], [.05, .05, .3, .2, .1], 30), 0, .12, .02, "train_blanc").T(CT @ repere((0, 0, 0), (0, -1, 0), (1, 0, 0)) @ np.diag([1, -1, -1, 1.0]) @ np.diag([1.0, -1, -1, 1]) if False else CT @ np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]))
    q = q + bloc(adouci([(.10, .0), (.10, -.42), (1.05, -.98), (2.16, -.98), (2.16, .0)], [0, .2, .5, .36, .36], 24), 2.50, 2.64, .03, "train_blanc", bas=.02).T(CT)
    return q + bloc([(-.10, 2.62), (-.86, 2.62), (-.10, 3.95)], -.07, .07, .015, "train_blanc", bas=.015).T(CT @ np.array([[0, 0, 1.0, .98], [1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]))


def p_poussoir():
    """contacteur : corps et connecteur au-dessus de la tablette, soufflet et poussoir au-dessous"""
    M = repere((UC, 0, ZC), UY, UX); q = six_pans(.80, .17, fin="inox", z0=2.64).T(M) + revolution([(2.78, 0), (2.78, .33), (3.30, .33), (3.33, .30), (3.38, .30), (3.41, .36), (3.78, .36), (3.81, .33), (3.84, .285), (4.02, .285), (4.14, .23), (4.16, .20), (4.16, 0)], 18, "inox").T(M)
    return q + six_pans(.74, .16, fin="inox", z0=2.33).T(M) + revolution([(2.35, 0), (2.35, .26), (2.27, .27), (2.22, .20), (2.16, .23), (2.11, .15), (2.05, .17), (1.99, .09), (1.86, .085), (H_DOIGT + .01, .05), (H_DOIGT + .01, 0)][::-1], 14, "caoutchouc_noir").T(M)


''')
coupe("C1 = [","def p_conduit():",'''C1 = [(-.62, 16.05, 3.25), (-.60, 15.2, 3.28), (-.35, 14.0, 3.20), (.15, 12.4, 3.10), (.36, 10.9, 3.05), (.46, 9.3, 3.15), (.56, 8.72, 3.22), (.92, 8.16, 3.38), (1.33, 7.55, 3.42), (1.50, 6.6, 3.28), (1.57, 5.2, 3.14), (1.54, 3.7, 3.35), tuple(MV.DEPART + norme(MV.T_DEPART) * .06)]      # [M] photo Daher b : dans la fenetre, puis par-dessus l'ame du bras, vers l'exterieur
C2 = [(1.40, 7.72, 3.40), (1.66, 7.40, 3.10), (2.16, 6.98, 2.45), (2.70, 6.45, 1.75), (3.00, 5.75, 1.18), (3.06, 5.0, 1.0), (UC, 4.08, ZC)]                       # conduit du contacteur [M] AOPA de face, AVEX arriere


''')
coupe("def p_conduit():","def p_colliers():",'''def p_conduit():
    """conduit annele du frein : devant le fut, dans la fenetre des bras, puis par-dessus l'ame du bras diagonal vers l'exterieur"""
    q = annelee(C1, .245, .34, .045, 8, "tuyau_annele", .45); A, t = np.array(C1[0]), norme(np.array(C1[0]) - np.array(C1[1]))
    return q + revolution([(-.35, 0), (-.35, .30), (-.02, .30), (0, .22), (.20, .22), (.20, .30), (.46, .30), (.48, .15), (.72, .15), (.72, 0)], 10, "inox").T(repere(A, t))


def p_conduit_elec():
    a = np.array(C2[0]); t = norme(np.array(C2[1]) - a); return balaye(souple(C2, .55), .175, 8, "gaine_noire") + revolution([(-.22, 0), (-.22, .20), (-.16, .24), (.30, .24), (.36, .20), (.36, 0)], 10, "gaine_noire", seuil=60).T(repere(a, t))


''')
coupe("def p_colliers():","def p_flexible():",'''def p_colliers():
    """cale bleu clair et collier noir au pied du conduit ; colliers du conduit"""
    A = MV.DEPART - norme(MV.T_DEPART) * .10; t = norme(MV.T_DEPART); q = bloc(rect(.72, .74, .07), -.27, .24, .03, "nylon_bleu", bas=.03).T(repere(P(.84, 2.36, 3.62), UZ, UX)) + vis6(.17, "visserie").T(repere(P(.84, 2.36, 3.86), UZ, UX))
    q = q + bague(A, t, .25, .24, "noir_satin", 12, .06, .02) + bloc(adouci([(-.10, -.12), (.46, -.12), (.46, .12), (-.10, .12)], .05, 45), -.05, .05, .015, "noir_satin", bas=.015).T(repere(P(1.10, 2.44, 3.86), UZ, UX))
    P1 = souple(C1, .3)
    for h, fin, r, l in ((8.32, "plastique_blanc", .29, .24), (6.75, "noir_satin", .285, .16), (4.75, "noir_satin", .285, .16)): i = int(np.argmin(np.abs(P1[:, 1] - h))); q = q + bague(P1[i], norme(P1[i + 1] - P1[i - 1]), r, l, fin, 12, .03)
    i = int(np.argmin(np.abs(P1[:, 1] - 10.2))); a, b = P1[i], norme(P1[i + 1] - P1[i - 1]); q = q + bague(a, b, .285, .20, "inox", 12, .035)
    return q + boite((-.05, .05), (-.10, .10), (-.62, .02), "inox", .02).T(repere(a + P(-.20, 0, -.20), UZ, UX))


''')
# ---- collier du bas : valve, bouchon, plaque, petit bossage
r("math.radians(222)), 0, math.sin(math.radians(222))","math.radians(AZ_VALVE)), 0, math.sin(math.radians(AZ_VALVE))")
r("def champ_fourche():","AZ_VALVE, AZ_BOUCHON, AZ_PLAQUE, AZ_BOSSE = 252, 252, 275, 208                            # valve, bouchon ovale et plaque a l'arriere du collier [M] AVEX arriere ; petit bossage [P] photo Daher b\n\n\ndef champ_fourche():")
r("def p_valve_bas(): n = _az(222)","def p_valve_bas(): n = _az(AZ_VALVE)")
r("    n = _az(238); M = repere(P(0, 10.52, 0)","    n = _az(AZ_BOUCHON); M = repere(P(0, 10.42, 0)")
r("_nc = P(-.9994, 0, .035), _az(257)","_nc = P(-.9994, 0, .035), _az(AZ_PLAQUE)")
r("BASE + P(mil(13.02) + .347, 12.98, 13.02)","BASE + P(*PLAQUE) + P(.047, 0, 0)")
# ---- plaque rivetee, vis de l'ame, graisseur
r("    M = repere(P(mil(13.02) + .305, 12.98, 13.02), UX, UZ); q = bloc(","    M = repere(PLAQUE, UX, UZ); q = bloc(")
r("def p_plaque_rivets():","PLAQUE = P(mil(13.0) + .70, 13.30, 13.0)                                                  # [M] C-GOWX : entre la pointe de la fenetre et la gorge\n\n\ndef p_plaque_rivets():")
r("    M = repere(P(mil(3.72) - .09, 3.48, 3.72), (-1, 0, 0), UY);","    M = repere(P(-.12, 3.30, 2.78), (-1, 0, 0), UY);")
r("    M = repere(P(0, H0[1], H0[2] + .595), UZ, UY); return","    M = repere(P(-.24, H0[1] - .12, H0[2] + .583), norme(P(0, -.2, 1)), UX); return")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
