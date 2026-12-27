# compas refaits d'apres leurs contours releves (photo b), deport de .26 in, sommet, blocs dores, flexible plus mince, bouchons
import numpy as np, re
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
def ouvre(f):
    global s,F; F=R+'aile/'+f; s=open(F,encoding='utf-8').read()
def ferme(): open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok',F[-24:])
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
def bloc_(debut,fin,neuf):
    global s
    assert s.count(debut)==1,(s.count(debut),debut); i=s.index(debut); j=s.index(fin,i); s=s[:i]+neuf+s[j:]
# ---- mouvement
ouvre('mouv_aile_jambe.py'); T=np.load(R+'travail/aile/jambe/boucle5.npy'); v,Q=T[:,0],T[:,1:]; w=np.where(np.isin(v.round(1),(.6,.7)),3.0,1.0); L=np.stack([np.polyval(np.polyfit(v,Q[:,k],3,w=w),v) for k in range(8)],1)
r("ANNEAU, T_ANNEAU = np.array([2.194, 3.002, 1.235])","ANNEAU, T_ANNEAU = np.array([2.195, 3.002, 1.240])")
bloc_("PINCE, T_PINCE =","LONGUEUR =","PINCE, T_PINCE = np.array([3.45, G.COMPAS_B0[1] - G.Y_BAS_FUT + .12, 3.67]), np.array([.08, -.968, -.239])      # collier P du bas, amortisseur detendu [M] photo Daher b\n"); r("LONGUEUR = 13.0","LONGUEUR = 13.1")
l=['['+', '.join('%.3f'%x for x in q)+']' for q in L]; bloc_('TABLE = np.array([','_t = np.linspace(0, 1, 91)','TABLE = np.array([\n    '+', '.join(l[:3])+',\n    '+', '.join(l[3:6])+',\n    '+', '.join(l[6:9])+',\n    '+', '.join(l[9:])+'])\n'); ferme()
# ---- pieces
ouvre('pieces_aile_jambe.py')
r("AXE = (AV - AR) / np.linalg.norm(AV - AR) ","DU, DS = -.26, -.16                                # les compas, leurs axes et leurs pattes sont deportes vers le fuselage ; milieu de l'empilage du sommet [M] photo Daher b : joints noirs, bouts des pieds, graisseur\nAXE = (AV - AR) / np.linalg.norm(AV - AR) ")
r("union(cylindre(P(-1.2, H0[1], H0[2]), P(1.2, H0[1], H0[2]), .60, .05), pave(repere((0, H0[1], 2.45), UX, UZ)","union(cylindre(P(DU - 1.2, H0[1], H0[2]), P(DU + 1.2, H0[1], H0[2]), .60, .05), pave(repere((DU, H0[1], 2.45), UX, UZ)")
r("f = moins(f, cylindre(P(-2, H0[1], H0[2]), P(2, H0[1], H0[2]), .40, .01), r=.03)","f = moins(f, cylindre(P(-2.4, H0[1], H0[2]), P(2, H0[1], H0[2]), .40, .01), r=.03)")
r("union(cylindre(P(-1.2, EB, DB), P(1.2, EB, DB), .60, .05), pave(repere((0, EB, 2.35), UX, UZ)","union(cylindre(P(DU - 1.2, EB, DB), P(DU + 1.2, EB, DB), .60, .05), pave(repere((DU, EB, 2.35), UX, UZ)")
r("f = moins(f, cylindre(P(-2, EB, DB), P(2, EB, DB), .40, .01), r=.03)","f = moins(f, cylindre(P(-2.4, EB, DB), P(2, EB, DB), .40, .01), r=.03)")
r("cylindre(P(.05, 11.0, 1.4), P(.05, 10.66, 2.72), .58, .12), r=.22)","cylindre(P(-.30, 10.9, 1.4), P(-.30, 10.44, 2.66), .60, .16), r=.30)")
bloc_("# repere : X lateral, s le long du bras","UC, ZC, H_DOIGT =",'''# repere : X lateral, s le long du bras depuis l'axe du pied, w vers l'avant ; en haut X = -u, en bas X = +u ; contours decrits autour du milieu des pieds, puis deportes de DU
LC = G.L_COMPAS; R_PIED, X_PIED = .62, (1.25, 1.94); OREILLE = {k: (.155 + (DU - DS) * (-1 if k else 1), .615 + (DU - DS) * (-1 if k else 1)) for k in (True, False)}      # pieds et oreille du sommet (cote X < 0) [M] photo Daher b
VIS_TOILE = (-.86, 2.50)                          # vis laiton creuse au bas de la poche [M] photo Daher b


''')
r("LEVIER = [(-2.08, .26, -.40), (-2.10, .32, -.95), (-2.42, .10, -1.62), _sw(","LEVIER = [(-1.72, .42, -.36), (-1.76, .42, -.95), (-2.25, .14, -1.62), _sw(")
bloc_("def _compas(haut):","def champ_compas_h():",'''def _compas(haut):
    """piece forgee : corps plein a deux bras, evide de deux poches, pieds, oreille ; contours [M] photo Daher b, ramenes dans le plan de la piece"""
    PUS = np.eye(4); a, b = OREILLE[haut]
    corps = prisme([(-1.94, -.2), (-1.94, 1.5), (-1.90, 2.1), (-1.72, 2.6), (-1.44, 3.15), (-1.27, 3.6), (-1.10, 4.1), (-.93, 4.5), (-b - .03, 4.95), (-a, 5.05), (-a + .04, 4.4), (-a * .6 + .03, 3.85), (.06, 3.42), (.28, 3.03), (.58, 2.71), (.93, 2.42), (1.30, 2.15), (1.60, 1.85), (1.94, 1.25), (1.94, -.2)], PUS, -.30, .30, .12)
    entre = prisme(adouci([(-1.25, -3), (-1.25, .82), (-.85, 1.10), (0, 1.26), (.85, 1.10), (1.25, .82), (1.25, -3)], [0, .12, .4, .8, .4, .12, 0], 20), PUS, -3, 3, .02); f = moins(corps, entre, r=.14)
    poche = prisme(adouci([(1.12, 1.76), (.40, 2.38), (-.12, 2.93), (-.50, 3.16), (-.98, 2.96), (-1.26, 2.35), (-1.26, 1.76)], [.22, .5, .4, .25, .3, .4, .22], 20), PUS, -3, 3, .02); f = moins(f, inter(poche, plan(P(0, 0, .09), (0, 0, -1)), r=.18), inter(poche, plan(P(0, 0, -.12), UZ), r=.18), r=.07)
    f = union(f, union(cylindre(P(-X_PIED[1], 0, 0), P(-X_PIED[0], 0, 0), R_PIED, .05), cylindre(P(X_PIED[0], 0, 0), P(X_PIED[1], 0, 0), R_PIED, .05)), r=.16)
    f = moins(f, cylindre(P(-X_PIED[0], 0, 0), P(X_PIED[0], 0, 0), .72, .02), r=.04)                                            # place de la patte du fut
    f = moins(f, cylindre(P(-a + .01, LC, 0), P(1.6, LC, 0), .70, .02), cylindre(P(-b - .01, LC, 0), P(-2.4, LC, 0), .62, .02), r=.05)      # places de l'oreille de l'autre compas et du chapeau
    f = union(f, cylindre(P(-b, LC, 0), P(-a, LC, 0), .585, .05), r=.12); f = moins(f, cylindre(P(-3, LC, 0), P(3, LC, 0), .36, .01), cylindre(P(-3, 0, 0), P(3, 0, 0), .475, .01), r=.03)
    f = moins(f, cylindre(P(*VIS_TOILE, -.06), P(*VIS_TOILE, 1), .18, .01), r=.02); cx = P(-DU if haut else DU, 0, 0); f0 = f; f = lambda Q: f0(Q - cx)
    if haut:                                                                                                                    # anneau guide du flexible, venu de forge avec le bras exterieur ; platine et levier du contacteur (X = -u)
        A, t = MV.GUIDE * P(-1, 1, 1), norme(MV.AXE_GUIDE * P(-1, 1, 1)); (ri, re), l = MV.R_GUIDE, MV.L_GUIDE / 2
        for q in (2.76, 2.98, 3.20): f = union(f, capsule(P(-1.40 + .55 * (q - 2.6), q, .04), P(-1.64, q, .42), .21, .15), r=.10)
        f = union(moins(f, cylindre(A - t, A + t, ri, .01)), moins(cylindre(A - t * l, A + t * l, re, .04), cylindre(A - t, A + t, ri, .01), r=.03), r=.07)
        L_ = coude(LEVIER, .5, 20); k = longueur(L_) / longueur(L_)[-1]; f = union(f, union(cylindre(P(-1.80, 0, 0), P(-1.62, 0, 0), .70, .03), cylindre(P(-1.80, .44, -.06), P(-1.62, .44, -.06), .50, .03), r=.25), r=.04); f = moins(f, cylindre(P(-3, 0, 0), P(-1.5, 0, 0), .475, .01), r=.02)
        f = union(f, boudin(L_, .22 - .08 * k, ((0, 1, 0), 1.3)), r=.14); E = P(*LEVIER[3]); f = union(f, cylindre(E + P(0, .20, 0), E - P(0, .235, 0), .235, .05), r=.06)
    return f, []


''')
r("MV.GUIDE, MV.AXE_GUIDE, MV.R_GUIDE, MV.L_GUIDE)], FRONT(0), FRONT(9), OUV))","MV.GUIDE, MV.AXE_GUIDE, MV.R_GUIDE, MV.L_GUIDE, OREILLE[True], OREILLE[False], X_PIED, VIS_TOILE)], FRONT(0), FRONT(9), OUV, DU))")
r('"JAMBE_COMPAS_BAS", 2000','"JAMBE_COMPAS_BAS", 2100')
# graisseur, bouchons
r("M = repere(P(-.24, H0[1] - .12, H0[2] + .583), norme(P(0, -.2, 1)), UX)","M = repere(P(-.29, H0[1] - .05, H0[2] + .592), norme(P(0, -.085, 1)), UX)")
r("M = repere(P(-.28, H0[1] + .56, H0[2] - .30), norme(P(0, .96, .28)), UX); return bloc(ovale(.45, .27)","M = repere(P(-.20, H0[1] + .56, 2.45), UY, UX); return bloc(ovale(.43, .27, 14)")
r("M = repere(P(.05, 10.66, 2.72), norme(P(0, -.27, .96)), UX); C = ovale(.36, .30); q = bloc(C, -.06, .10, .05, \"caoutchouc_noir\").T(M) + bloc([(x * .55 - .14, y * .62) for x, y in C], .08, .24, .06, \"caoutchouc_noir\").T(M) + bloc([(x * .40 + .20, y * .5) for x, y in C], .08, .19, .05, \"caoutchouc_noir\").T(M)",
  "M = repere(P(-.30, 10.44, 2.66), norme(P(0, -.34, .94)), UX); C = ovale(.36, .30, 14); q = bloc([(x * 1.45, y * 1.3) for x, y in C], -.06, .10, .05, \"caoutchouc_noir\").T(M) + bloc([(x * .85 - .16, y * 1.0) for x, y in C], .08, .28, .07, \"caoutchouc_noir\").T(M) + bloc([(x * .55 + .28, y * .75) for x, y in C], .08, .20, .05, \"caoutchouc_noir\").T(M)")
# axes et blocs dores
r('rx([(-1.62, 0), (-1.62, .275), (-2.30, .275), (-2.30, .37), (-2.28, .39), (2.31, .39), (2.31, 0)][::-1], y, z, 24, "acier_usine")','rx([(-1.62, 0), (-1.62, .275), (-2.31, .275), (-2.31, .37), (-2.29, .39), (1.90, .39), (1.90, 0)][::-1], y, z, 24, "acier_usine")')
r('q = q + rx([(s * 1.215, .42), (s * 1.215, .665), (s * 1.24, .665), (s * 1.24, .42)][::s], y, z, 16, "noir_satin", ferme=True)','q = q + rx([(DU + s * 1.205, .42), (DU + s * 1.205, .655), (DU + s * 1.245, .655), (DU + s * 1.245, .42)][::s], y, z, 18, "noir_satin", ferme=True)')
r('rx([(2.268, 0), (2.268, .45), (2.285, .47), (u0 + .03, .47), (u0 + .03, 0)], y, z, 24, "inox")','rx([(u0 - .10, 0), (u0 - .10, .52), (u0 - .08, .54), (u0 + .03, .54), (u0 + .03, 0)], y, z, 24, "noir_satin")')
r("bloc_dore(P(0, BF[1], BF[2]), 2.32, BF[0] + .40, .34, .29, (BF[0], 0, D[\"bielle\"] / 2 + .005))","bloc_dore(P(0, BF[1], BF[2]), 1.90, BF[0] + .43, .37, .30, (BF[0], 0, D[\"bielle\"] / 2 + .005))")
bloc_("def p_bloc_bas():","def p_pince():",'''def p_bloc_bas():
    """bloc du bas, vis et ecrou du collier P, bouchon noir sur le dessus [M] photo Daher b"""
    c = B0 + P(2.85, .14, 0); q = bloc_dore(B0, 1.86, 3.06, .37, .30) + vis6(.24, "cadmium_jaune").T(repere(c + P(0, 0, .385), UZ, UX)) + creneaux(.44, .22, .10, "cadmium_jaune").T(repere(c + P(0, 0, -.28), (0, 0, -1), UX))
    return q + revolution([(-.05, 0), (-.05, .115), (.27, .115), (.30, .08), (.30, 0)], 10, "acier_usine").T(repere(c + P(0, 0, -.28), (0, 0, -1), UX)) + bloc(ovale(.32, .24, 12), -.03, .11, .06, "caoutchouc_noir").T(repere(B0 + P(2.36, .37, 0), UY, UX))


''')
bloc_("def p_pince():","def _chemin_fourche():",'''def p_pince():
    """collier P : bande de caoutchouc, feuillard, patte serree par la vis du bloc dore"""
    A, t = MV.PINCE, norme(MV.T_PINCE); q = bague(A, t, R_FLEX[1], .72, "caoutchouc_noir", 18, .19, .04) + bague(A, t, R_FLEX[1] + .16, .28, "inox", 18, .055)
    z = B0[2] + .305; c = adouci([(2.62, B0[1] - .08), (3.02, B0[1] - .08), (3.24, A[1] - .14), (3.24, A[1] + .14), (3.02, B0[1] + .36), (2.62, B0[1] + .36)], [.2, .2, .05, .05, .2, .2], 30); q = q + bloc(c, z, z + .075, .015, "inox").T(PUH)
    return q + boite((-.09, .09), (-.12, .12), (-.12, .12), "inox", .02).T(repere(A + P(.42, .04, .06), t, UX)) + vis6(.15, "visserie").T(repere(A + P(.42, .13, .11), norme(P(0, .8, .6)), UX))


''')
# flexibles : rayon 0,205 in avant l'anneau, 0,185 apres, 0,18 le long de la fourche [M] photo b
r("def p_flexible():\n    Q = MV.courbe(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1);","R_FLEX = (.205, .185)                                                                     # rayons du flexible avant et apres l'anneau [M] photo Daher b\n\n\ndef p_flexible():\n    Q = MV.courbe(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1); r = np.interp(s, [4.0, 4.9], R_FLEX);")
r('for i in range(3)], 1), .245, 10, "flexible_noir", bouts=True, lg=8.0)','for i in range(3)], 1), r, 10, "flexible_noir", bouts=True, lg=8.0)')
r('6, 3.0), .225, 10, "flexible_noir", lg=8.0)','6, 3.0), R_FLEX[1], 10, "flexible_noir", lg=8.0)'); r('norme(Q[i + 1] - Q[i - 1]), .225, l, fin, 14, ep, .006)','norme(Q[i + 1] - Q[i - 1]), R_FLEX[1], l, fin, 14, ep, .006)')
r('q = q + bague(A, t, .25, .24, "noir_satin", 12, .06, .02)','q = q + bague(A, t, .205, .26, "noir_satin", 12, .08, .02)')
r('-.27, .24, .03, "nylon_bleu").T(repere(P(.84, 2.36, 3.62), UZ, UX)) + vis6(.17, "visserie").T(repere(P(.84, 2.36, 3.86), UZ, UX))','-.27, .24, .03, "bord_lavande").T(repere(P(.84, 2.36, 3.62), UZ, UX))')
# conduit annele : rayon .30, droit dans la fenetre
bloc_("C1 = [","C2 = [","C1 = [(-.62, 16.05, 3.25), (-.60, 15.2, 3.28), (-.30, 14.0, 3.18), (.12, 12.6, 3.12), (.42, 11.5, 3.12), (.48, 10.7, 3.15), (.52, 9.7, 3.15), (.57, 8.75, 3.17), (.70, 8.12, 3.30), (1.16, 7.72, 3.48), (1.48, 7.1, 3.44), (1.56, 6.2, 3.26), (1.57, 5.2, 3.16), (1.54, 3.7, 3.35), tuple(MV.DEPART + norme(MV.T_DEPART) * .06)]      # [M] photo Daher b : droit dans la fenetre, puis par-dessus l'ame du bras, vers l'exterieur\n")
r('.235, 7, "tuyau_annele") + balaye(R, .262 - .042 * (np.arange(k + 1) % 2), 7, "tuyau_annele", lg=9.0)','.26, 7, "tuyau_annele") + balaye(R, np.interp(R[:, 1], [2.6, 3.6, 7.0, 8.2], [.22, .27, .27, .30]) - .04 * (np.arange(k + 1) % 2), 8, "tuyau_annele", lg=9.0)')
r('((8.32, "plastique_blanc", .29, .24), (6.75, "noir_satin", .285, .16), (4.75, "noir_satin", .285, .16))','((8.02, "plastique_blanc", .315, .22), (6.75, "noir_satin", .285, .16), (4.75, "noir_satin", .285, .16))')
r('q = q + bague(a, b, .285, .20, "inox", 12, .035)','q = q + bague(a, b, .305, .20, "inox", 12, .035)')
# compas : bagues, vis, fil de masse, sommet
bloc_("def bagues_pied(M):","def p_sommet():",'''def bagues_pied(M, cx, cotes=(-1, 1)):
    """bagues a collerette des bouts des pieds, repere du compas"""
    q = Piece()
    for s in cotes: q = q + revolution([(1.88, .41), (1.88, .565), (1.95, .58), (1.995, .58), (2.005, .565), (2.005, .41)], 28, "acier_sombre", ferme=True).T(repere((cx, 0, 0), (s, 0, 0), UY))
    return q.T(M)


def vis_levier():
    """cordon noir autour de la platine du levier et sa vis de fixation [P] photo Daher e"""
    c = [(.705 * math.sin(t), -.705 * math.cos(t)) for t in np.linspace(-1.75, 1.75, 15)] + [(.505 * math.sin(t) - .06, .44 - .505 * math.cos(t)) for t in np.linspace(1.75, 2 * math.pi - 1.75, 11)]
    return bloc([(x, y) for x, y in c], 1.70, 1.765, 0, "noir_satin").T(MCH @ repere(O, (-1, 0, 0), UZ)) + revolution([(0, 0), (0, .17), (.40, .17), (.44, .13), (.44, 0)], 10, "anodise_noir").T(MCH @ repere((-1.80, .50, -.38), (-1, 0, 0), UX if False else UY))


def vis_toile(M, cx): return revolution([(0, 0), (0, .165), (.12, .165), (.12, .09), (.05, .09), (.05, 0)], 10, "bronze").T(M @ repere((VIS_TOILE[0] + cx, VIS_TOILE[1], -.05), UZ, UY))


def p_bagues_h():
    """bagues des pieds, vis laiton de la toile, fil de masse du compas superieur (vers le bout fuselage du sommet)"""
    f = [(1.80, .95, -.34), (1.36, 1.95, -.44), (1.06, 2.85, -.52), (.84, 3.7, -.52), (.78, 4.4, -.46), (.86, 4.86, -.44)]; return bagues_pied(MCH, -DU, (1,)) + vis_toile(MCH, -DU) + vis_levier() + balaye(souple(f, .7), .03, 4, "gaine_noire").T(MCH) + bloc(rect(.24, .20), -.05, .03, 0, "inox").T(MCH @ repere((1.80, .90, -.30), (0, 0, -1), UX))


def p_bagues_b(): return bagues_pied(MCB, DU) + vis_toile(MCB, DU)


''')
bloc_("def p_sommet():","# ================================================================== 7. verin",'''def p_sommet():
    """empilage du sommet, le long de u : bague acier percee, collier sombre entre les oreilles, chapeau ; boulon [M] photo Daher b"""
    M = MJ @ repere(S0 + P(DS, 0, 0), UX, UY); q = revolution([(-.86, 0), (-.86, .20), (-.84, .20), (-.84, .44), (-.82, .53), (-.78, .565), (-.66, .565), (-.62, .53), (-.62, 0)], 28, "acier_usine", seuil=25).T(M) + revolution([(-.875, 0), (-.875, .15), (-.855, .15), (-.855, 0)], 10, "acier_sombre").T(M)
    q = q + revolution([(-.155, .37), (-.155, .61), (-.12, .645), (-.05, .645), (-.035, .61), (.035, .61), (.05, .645), (.12, .645), (.155, .61), (.155, .37)], 32, "acier_sombre", ferme=True, seuil=25).T(M)
    q = q + revolution([(.62, 0), (.62, .55), (.65, .565), (.72, .565), (.74, .50), (.90, .495), (1.12, .45), (1.32, .36), (1.48, .24), (1.60, .10), (1.63, 0)], 26, "acier_usine", seuil=30).T(M)
    return q + revolution([(-.63, 0), (-.63, .30), (.63, .30), (.63, 0)], 12, "acier_usine").T(M)


''')
r("BASE + P(0, .80, 0) + _np * 2.24","BASE + P(0, .72, 0) + _np * 2.24")
s=s.replace("(-1, 0, 0), UX if False else UY))","(-1, 0, 0), UY))"); ferme()
