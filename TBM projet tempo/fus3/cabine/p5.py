# -*- coding: utf-8 -*-
import sys
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/"
A=S_+"pieces_fus_cabine.py"
t=open(A,encoding="utf-8",newline="").read(); n0=len(t)
def r(a,b,k=1):
    global t
    c=t.count(a)
    if c!=k: print("ECHEC",c,repr(a[:110])); sys.exit(1)
    t=t.replace(a,b)
r("(-11.4, -4.35, 0, 1.5, .90), (-11.0, -4.2, 0, 1.75, .955), (-10.1,","(-11.4, -4.35, 0, 1.5, .90), (-10.1,")
r("(9.62, -1.5, 0, .23, .986), (9.80, -2.7, 0, .20, .982), (9.84, -3.9, 0, .17, .978), (9.70, -5.0, 0, .12, .974), (9.30, -5.95, 0, .08, .97), (8.68, -6.68, 0, .05, .965), (7.92, -7.14, 0, .03, .958), (7.10, -7.16, 0, .01, .945)]",
  "(9.62, -1.5, 0, .23, .986), (9.84, -3.2, 0, .19, .98), (9.72, -4.8, 0, .13, .975), (9.26, -6.0, 0, .08, .97), (8.35, -6.92, 0, .04, .96), (7.10, -7.16, 0, .01, .945)]")
r("s = _devant(.45 * A[18] + .55 * A[19])","s = _devant(.2 * A[16] + .8 * A[17])")
r("[(-15, -237.8), (-11, -238.2),","[(-15.6, -238.0), (-13, -238.0), (-11, -238.2),")
a=t.index("def pied_siege("); b=t.index("A_AR, X_AR = -223.3, 9.25")
t=t[:a]+'''def pied_siege(jambes=(-4.2, 5.9), dy=0.0, dh=0.0, yf=-10.37, lg=0.0, xe=8.32, xi=-7.5, vu=1):
    """pietement d'un siege passager, profil releve sur N330KT calee et recoupe avec D-FFUN : flasque de tole sous le flanc du coussin, relevee en corne jusqu'a l'axe du dossier ; poutre noire ; jambes noires en coin, posees devant sur les rails ; cuir clair sur la seule face avant (p17).
    jambes : axes des jambes, sur les rails ; dy, dh : niveaux du coussin et de l'axe du dossier ; yf : bas des flasques ; lg : siege allonge vers l'arriere ; xe, xi : flasques exterieure et interieure ; vu : cote de la flasque a corne, celui qui se voit"""
    k = lambda q, l=.8 * lg: q - l * min(1.0, max(0.0, (-5.0 - q) / 4.0)); y0, yr, yp = YP + .02, YP + .12, yf - 1.47; qa = 6.72 + .632 * (yf - dy + 6.35); p = Piece()
    c = X.adouci([(7.15, dy - 5.45), (4.5, dy - 5.42), (k(-8.71), dy - 7.61), (k(-11.88, lg), dh - 1.3), (k(-12.95, lg), dh - 1.3), (k(-14.03, lg), dh - 6.85), (k(-14.03, lg) + .56 * (dh - 6.85 - yf), yf), (qa, yf)], [.9, 0, 3.4, .45, .45, .6, .6, 0], 18)
    s = [(6.9, dy - 5.75), (6.2, dy - 5.45), (4.5, dy - 5.42), (k(-7.4), dy - 7.38), (k(-10.6), dy - 7.2), (k(-12.0), yf), (qa, yf)]; f, x = vu, (xe + .15 if vu > 0 else xi - .15); T_ = lambda c_, x0, x1, fin: extrusion(c_, x0, x1, fin=fin).T(MQ); R = lambda q, y: X.repere((x, y, q), (f, 0, 0), (0, 0, 1))
    p += (X.bloc(c, xe, xe + .15, .045, "plaque_grise").T(MQ) + T_(s, xi - .15, xi, "plaque_grise")) if f > 0 else (X.bloc(c, xi - .15, xi, .02, "plaque_grise", bas=.045).T(MQ) + T_(s, xe, xe + .15, "plaque_grise"))
    m = R(k(-11.2, lg), dh - 5.6); p += revolution([(-.02, 0), (-.02, 1.10), (.06, 1.10), (.10, 1.04), (.10, .60), (.17, .55), (.17, 0)], 20 if f > 0 else 14, "alu_brut").T(m) + revolution([(-.02, 0), (-.02, .44), (.08, .44), (.14, .34), (.14, 0)], 14 if f > 0 else 10, "visserie").T(R(k(-12.38, lg), dh - 2.0))          # moyeu et axe du dossier (D-FFUN)
    if f > 0:                                                                                                            # ecrou et trois trous du moyeu, vis du flanc, ferrure arriere et sa broche, bouton chrome au pied de la jambe (N330KT, D-FFUN)
        p += X.bloc(cercle(0, 0, .30, 6), .15, .36, .03, "visserie").T(m) + somme([extrusion(cercle(.82 * math.cos(2.1 * i + .5), .82 * math.sin(2.1 * i + .5), .13, 6), .09, .104, fin="noir_mat").T(m) for i in range(3)]) + revolution([(-.02, 0), (-.02, .17), (.03, .17), (.08, .10), (.08, 0)], 9, "visserie").T(R(k(-6.7), dy - 8.15))
        q = k(-13.05, lg); p += X.bloc([(q + .1, yf - .72), (q + .1, yf - 1.22), (q - 1.25, yf - 1.22), (q - 1.25, yf - .72)], xe - 1.3, xe - .7, .05, "alu_brosse", bas=.05).T(MQ) + tige(0, 2.7, .13, 7, "inox", .04).T(X.repere((xe - 1.0, yf - 3.6, q - .8), (0, 1, 0), (1, 0, 0)))
        p += revolution([(-.05, 0), (-.05, .16), (.10, .16), (.14, .27), (.26, .27), (.36, .15), (.36, 0)], 10, "inox_poli").T(X.repere((jambes[1] + .58, yr + .42, 3.25), (1, 0, 0), (0, 0, 1)))
    p += X.bloc([(qa + .05, yf - .03), (qa - .80, yp), (k(-13.05, lg), yp), (k(-13.4, lg), yf - .03)], xi + .10, xe - .35, .06, "noir_satin", bas=.06).T(MQ) + T_([(2.75, dy - 5.72), (2.6, dy - 5.72), (2.6, yf - .1), (2.75, yf - .1)], xi + .02, xe - .02, "interieur_noir")          # poutre sous les flasques, fond noir derriere le nez
    for u in (jambes[1] - .45, xi + 1.3): p += X.bloc([(6.0, dy - 7.0), (4.85, dy - 8.85), (3.6, dy - 8.85), (3.6, dy - 7.0)], u - 1.15, u + 1.15, .10, "cuir_clair", bas=.10).T(MQ)                    # pattes sous le nez (p17)
    for u in jambes:
        p += X.bloc([(5.46, yp - .30), (5.46, yp - .98), (4.12, yr), (2.25, yr), (k(-12.5, lg), yp - .75), (k(-12.85, lg), yp - .30)], u - .58, u + .58, .07, "noir_satin", bas=.07).T(MQ) + T_([(5.2, yp + .02), (5.2, yp - .32), (k(-12.6, lg), yp - .32), (k(-12.6, lg), yp + .02)], u - .40, u + .40, "interieur_noir")
        p += X.bloc([(3.7, yp - .02), (5.22, yp - .02), (5.60, yp - .42), (5.60, yp - .94), (3.7, yp - .94)], u - .65, u + .65, .05, "cuir_clair", bas=.05).T(MQ) + T_([(5.45, yp - .92), (5.60, yp - .92), (4.26, yr), (4.11, yr)], u - .65, u + .65, "cuir_clair")          # coiffe et devant des jambes
        for e in (-.26, .26): p += extrusion(rc(.10, 1.36), -.01, .008, fin="garniture_noire").T(X.repere((u + e, yp - .02, 4.48), (0, 1, 0), (1, 0, 0)))
    h = yp - .55 - y0; p += X.bloc(rc(jambes[1] - jambes[0] - 1.30, h), 0, 2.0, .22, "cuir_clair").T(X.repere((sum(jambes) / 2, y0 + h / 2, 1.7), (0, 0, 1), (1, 0, 0)))                    # panneau garni entre les jambes
    return p


'''+t[b:]
open(A,"w",encoding="utf-8",newline="").write(t); print("ok",n0,len(t))
