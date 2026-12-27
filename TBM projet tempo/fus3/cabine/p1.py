# -*- coding: utf-8 -*-
import sys
A="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/pieces_fus_cabine.py"
t=open(A,encoding="utf-8",newline="").read(); n0=len(t)
def r(a,b,k=1):
    global t
    c=t.count(a)
    if c!=k: print("ECHEC",c,repr(a[:90])); sys.exit(1)
    t=t.replace(a,b)
# nez du coussin et dessous
r("(9.3, -.62, 0, .27, .99), (9.6, -1.5, 0, .23, .983), (9.65, -2.5, 0, .20, .97), (9.5, -3.55, 0, .16, .94), (9.05, -4.5, 0, .10, .885), (8.3, -5.05, 0, .04, .80)]\nAV_ASSISE",
  "(9.3, -.62, 0, .27, .99), (9.62, -1.5, 0, .23, .983), (9.80, -2.7, 0, .20, .975), (9.80, -4.1, 0, .16, .965), (9.52, -5.4, 0, .10, .95), (8.85, -6.45, 0, .05, .93), (7.85, -7.10, 0, .02, .90)]          # nez descendu a 7,1 in sous le panneau, levre basse derriere laquelle passe la flasque (N330KT calee, D-FFUN) [M]\nDESSOUS_P = [(-11.4, -5.6), (-9.4, -6.05), (-8.4, -6.66), (-7.4, -7.0), (-6.3, -7.03), (-3.85, -6.66), (-.2, -6.10), (2.2, -5.68), (4.5, -5.32), (5.4, -5.30)]          # dessous du coussin passager, a ras de la flasque du pietement (N330KT calee) [M]\nAV_ASSISE")
r("I = np.array([min(q, 5.4 * long) - .04 * j_, yb + .03 * j_])","I = np.array([min(q, 5.4 * long) - .04 * j_, (yb if np.isscalar(yb) else float(ipl(min(q, 5.4 * long), yb))) + .03 * j_])")
# largeur du coussin derriere, entre les flasques
r("PLEIN = [(-11, 9.7), (0, 10.0), (6, 10.1), (9, 9.8)] ","PLEIN = [(-11, 8.0), (-9.5, 8.2), (-7.6, 9.6), (0, 10.0), (6, 10.1), (9, 9.8)] ")
r("ESCALIER = [(-11, 9.3), (-2, 9.5), (1.5, 9.25), (5.4, 8.5), (9, 8.3)] ","ESCALIER = [(-11, 8.0), (-9.5, 8.2), (-7.6, 9.3), (-2, 9.5), (1.5, 9.25), (5.4, 8.5), (9, 8.3)] ")
r("INT_M = [(-11, 7.8), (0, 8.15), (6, 8.05), (9, 7.7)], [(-11, 8.9), (0, 9.0), (9, 9.05)] ","INT_M = [(-11, 7.8), (0, 8.15), (6, 8.05), (9, 7.7)], [(-13.9, 7.2), (-12.2, 7.35), (-10.0, 8.8), (0, 9.0), (9, 9.05)] ")
# siege
r('bandeau="cuir_clair", yb=-5.2, ch=[(q_ - max(0.0, recul - 1.7)','bandeau="cuir_clair", yb=[(q_ - .8 * recul * min(1.0, max(0.0, (-5 - q_) / 4)), y_) for q_, y_ in DESSOUS_P], ch=[(q_ - max(0.0, recul - 1.7)')
r("s = _devant(A[16]); x = usb; M = X.repere((x, np.interp(x, s[:, 0], s[:, 1]) - .30, np.interp(x, s[:, 0], s[:, 2]) - .01), (0, -.05, 1), (1, 0, 0))","s = _devant(.45 * A[17] + .55 * A[18]); x = usb; M = X.repere((x, np.interp(x, s[:, 0], s[:, 1]), np.interp(x, s[:, 0], s[:, 2]) + .01), (0, -.20, 1), (1, 0, 0))")
# pietement
a=t.index("def pied_siege("); b=t.index("A_AR, X_AR = -223.3, 9.25")
t=t[:a]+'''MQ = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])                            # profil (q, y) d'un siege, tendu suivant x


def pied_siege(jambes=(-4.2, 5.9), dy=0.0, dh=0.0, yf=-10.37, lg=0.0, xe=8.32, xi=-7.5, vu=1):
    """pietement d'un siege passager, profil releve sur N330KT calee et recoupe avec D-FFUN : flasque d'aluminium sous le flanc du coussin, relevee en corne jusqu'a l'axe du dossier ; poutre noire ; jambes noires en coin, posees devant sur les rails ; cuir clair sur la seule face avant (p17).
    jambes : axes des jambes, sur les rails ; dy, dh : niveaux du coussin et de l'axe du dossier ; yf : bas des flasques ; lg : siege allonge vers l'arriere ; xe, xi : flasques exterieure et interieure ; vu : cote de la flasque a corne, celui qui se voit"""
    k = lambda q, l=.8 * lg: q - l * min(1.0, max(0.0, (-5.0 - q) / 4.0)); y0, yr, yp = YP + .02, YP + .12, yf - 1.47; qa = 6.72 + .632 * (yf - dy + 6.35); p = Piece()
    c = X.adouci([(7.15, dy - 5.45), (4.5, dy - 5.42), (k(-8.71), dy - 7.61), (k(-11.88, lg), dh - 1.3), (k(-12.95, lg), dh - 1.3), (k(-14.03, lg), dh - 6.85), (k(-14.03, lg) + .56 * (dh - 6.85 - yf), yf), (qa, yf)], [.9, 0, 2.6, .45, .45, .6, .6, .15], 16)
    s = [(6.9, dy - 5.75), (6.2, dy - 5.45), (4.5, dy - 5.42), (k(-7.4), dy - 7.38), (k(-10.6), dy - 7.2), (k(-12.0), yf), (qa, yf)]; f, x = vu, (xe + .15 if vu > 0 else xi - .15)
    p += X.bloc(c if f > 0 else s, xe, xe + .15, .045, "alu_brosse").T(MQ) + X.bloc(c if f < 0 else s, xi - .15, xi, .02, "alu_brosse", bas=.045).T(MQ); R = lambda q, y: X.repere((x, y, q), (f, 0, 0), (0, 0, 1))
    m = R(k(-11.2, lg), dh - 5.6); p += revolution([(-.02, 0), (-.02, 1.10), (.06, 1.10), (.10, 1.04), (.10, .60), (.17, .55), (.17, 0)], 22, "alu_brut").T(m) + X.ecrou(.31, rondelle=False).T(m @ tra(0, 0, .17)) + revolution([(-.02, 0), (-.02, .44), (.08, .44), (.14, .34), (.14, 0)], 16, "visserie").T(R(k(-12.38, lg), dh - 2.0)) + X.bombee(.19).T(R(k(-6.7), dy - 8.15))          # moyeu a trois trous, axe du dossier, vis (D-FFUN)
    for i in range(3): p += extrusion(cercle(.82 * math.cos(2.1 * i + .5), .82 * math.sin(2.1 * i + .5), .13, 8), .09, .104, fin="noir_mat").T(m)
    p += X.bloc([(qa + .05, yf - .03), (qa - .80, yp), (k(-13.05, lg), yp), (k(-13.4, lg), yf - .03)], xi + .10, xe - .35, .06, "noir_satin", bas=.06).T(MQ) + X.bloc([(2.75, dy - 5.72), (2.6, dy - 5.72), (2.6, yf - .1), (2.75, yf - .1)], xi + .02, xe - .02, .02, "interieur_noir").T(MQ)          # poutre sous les flasques, fond noir derriere le nez
    for u in (xe - 1.2, xi + 1.2): p += X.bloc([(6.25, dy - 6.5), (5.3, dy - 8.0), (3.9, dy - 8.0), (3.9, dy - 6.5)], u - 1.15, u + 1.15, .10, "cuir_clair", bas=.10).T(MQ)                    # retours des flasques sous le nez (p17)
    for u in jambes:
        p += X.bloc([(5.46, yp - .30), (5.46, yp - .98), (4.12, yr), (2.25, yr), (k(-12.5, lg), yp - .75), (k(-12.85, lg), yp - .30)], u - .58, u + .58, .07, "noir_satin", bas=.07).T(MQ) + X.bloc([(5.2, yp + .02), (5.2, yp - .32), (k(-12.6, lg), yp - .32), (k(-12.6, lg), yp + .02)], u - .40, u + .40, .02, "interieur_noir").T(MQ)
        p += X.bloc([(3.7, yp - .02), (5.22, yp - .02), (5.60, yp - .42), (5.60, yp - .94), (3.7, yp - .94)], u - .65, u + .65, .05, "cuir_clair", bas=.05).T(MQ) + X.bloc([(5.45, yp - .92), (5.60, yp - .92), (4.26, yr), (4.11, yr)], u - .65, u + .65, .03, "cuir_clair", bas=.03).T(MQ)          # coiffe et devant des jambes
        for e in (-.26, .26): p += extrusion(rc(.10, 1.36), -.01, .008, fin="garniture_noire").T(X.repere((u + e, yp - .02, 4.48), (0, 1, 0), (1, 0, 0)))
    h = yp - .55 - y0; p += X.bloc(rc(jambes[1] - jambes[0] - 1.30, h, .30), 0, 2.0, .18, "cuir_clair", bas=.05).T(X.repere((sum(jambes) / 2, y0 + h / 2, 1.7), (0, 0, 1), (1, 0, 0)))                    # panneau garni entre les jambes
    if f > 0:                                                                                                            # ferrure arriere et sa broche ; bouton chrome au pied de la jambe (N330KT, D-FFUN)
        q = k(-13.05, lg); p += X.bloc([(q + .1, yf - .72), (q + .1, yf - 1.22), (q - 1.25, yf - 1.22), (q - 1.25, yf - .72)], xe - 1.3, xe - .7, .05, "alu_brosse", bas=.05).T(MQ) + tige(0, 2.7, .13, 8, "inox", .04).T(X.repere((xe - 1.0, yf - 3.6, q - .8), (0, 1, 0), (1, 0, 0)))
        p += revolution([(-.05, 0), (-.05, .16), (.10, .16), (.14, .27), (.26, .27), (.36, .15), (.36, 0)], 12, "inox_poli").T(X.repere((jambes[1] + .58, yr + .42, 3.25), (1, 0, 0), (0, 0, 1)))
    return p


'''+t[b:]
r("p1, p1g, p2 = pied_siege(), pied_siege(x=(-3.72, 9.05), pattes=(-5.95, 5.6), qe=-2.7), pied_siege(x=(-7.0, 5.4), q=(-7.6, 2.4), rails=(-7.55, 2.55), pattes=(-5.4, 3.2), yc=-9.9, dy=DY_M)","p1, p2 = pied_siege(), pied_siege(jambes=(-7.55, 2.55), dy=DY_M + .55, dh=DY_M - 1.1, yf=-12.0, lg=RECUL, xe=7.0, vu=-1)")
r("pose(p1g, G_, X_AR, A_AR), pose(p1, D_, X_AR, A_AR)","pose(p1, G_, X_AR, A_AR), pose(p1, D_, X_AR, A_AR)")
r('libelle="Piètements des sièges passagers : caissons gainés posés au sol et fixations sur rails"','libelle="Piètements des sièges passagers : flasques d\'aluminium, poutres et jambes noires en coin, façades gainées, fixations sur rails"')
r("-243.6 if x < 10 else -217.0)]","-243.6 if x < 10 else -221.5)]")
open(A,"w",encoding="utf-8",newline="").write(t); print("ok",n0,len(t))
