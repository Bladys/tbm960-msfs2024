p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
r("avec son collier, son sa coupelle creme et son manchon","avec son collier, sa coupelle creme et son manchon")
# bas du tuyau jusqu'a sa platine ; patte du collier et tube de purge raccourcis pour ne plus percer les toles
r("(-7.19, -23.95, -91.665), (-7.19, -25.02, -91.665)], .8, 24), .235, 10, FLEX)","(-7.19, -23.95, -91.665), (-7.19, -25.49, -91.665)], .8, 24), .235, 10, FLEX)")
r('boite((.33, .86), (-.03, .03), (-.11, .11), "inox").T(M)','boite((.33, .77), (-.03, .03), (-.11, .11), "inox").T(M)')
r("M @ v_(.70, .01, 0, 1)","M @ v_(.62, .01, 0, 1)")
r('revolution([(-.10, .085), (-.10, .13), (.155, .13), (.17, .115), (.17, .095), (.155, .085)], 12, "acier_phosphate", ferme=True)','revolution([(-.045, .085), (-.045, .13), (.155, .13), (.17, .115), (.17, .095), (.155, .085)], 12, "acier_phosphate", ferme=True)')
# tuyau droit : passe-fil avant sous le bord du plafond
r("(xd, -10.62, -75.9), (xd, -10.62, -74.96)], [1.2, .7], 24), .30, 12, GRIS) + _passe_fil(xd, -10.62, .30)","(xd, -10.74, -75.9), (xd, -10.74, -74.96)], [1.2, .7], 24), .30, 12, GRIS) + _passe_fil(xd, -10.74, .30)")
# tuyau gauche : passe-fil avant plus bas ; a l'arriere il entre plus bas dans le pan coupe, l'ovale ne deborde plus de l'arete
r("u = norme((0, .10, -1)); o = v_(x, yh, -88.0)","u = norme((0, -.03, -1)); o = v_(x, yh, -88.0)")
r("rond(o, (0, .05, -1), r, 14), rond(c - m * .05, -m, (r, r * e), 14)], GRIS","rond(o, (0, -.015, -1), r, 14), rond(c - m * .05, -m, (r, r * e), 14)], GRIS")
r("for h, g in ((-.04, .17), (.03, .17), (.09, .11), (.10, .02))], CAOUT)","for h, g in ((-.04, .11), (.03, .11), (.08, .07), (.09, .02))], CAOUT)")
r("(x, -10.66, -75.75), (x, -10.66, -74.96)], [.8, .5], 24), .41, 14, GRIS) + _passe_fil(x, -10.66, .41)","(x, -10.84, -75.75), (x, -10.84, -74.96)], [.8, .5], 24), .41, 14, GRIS) + _passe_fil(x, -10.84, .41)")
r("(x, yh, -77.25), (x, -10.45, -75.95)], .8, 24)","(x, yh, -77.25), (x, -10.66, -75.95)], .8, 24)")
# mastic : borne a l'epaisseur de la tole laterale
r("    return somme(P) + balaye([(x, -9.00, -90.47) for x in (-7.36, 0, 7.36)]","    q = somme(P); q.v[:, 0] = np.clip(q.v[:, 0], -XI - .06, XI + .06)\n    return q + balaye([(x, -9.00, -90.47) for x in (-7.36, 0, 7.36)]")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
