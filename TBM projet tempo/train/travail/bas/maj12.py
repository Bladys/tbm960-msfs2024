p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:110]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]

# grandes pastilles : centre et rayon relus de face ; chambrage inferieur qui ne perce plus le dessous du pied
r("rc=.435, trou=False", "rc=.42, trou=False"); r("av - .012, .045), cylindre((c * x0, sp, wp)", "av - .008, .045), cylindre((c * x0, sp, wp)")
r("cylindre((c * xm, .07, .05), (c * xm, .07, av), .305, .014), r=.025)", "cylindre((c * xm, .115, .05), (c * xm, .115, av), .312, .014), r=.025)")
r("soin = [((c * xm, .07, w * .45), .36)", "soin = [((c * xm, .11, w * .45), .36)")
# oreille : seulement du cote du dessous, grand conge vers le bras
r("    o = prisme(enveloppe([(0, 0, .595), (.44, .83, .30)], 40), PYZ, 1.47, X_PIED[1], .035)                                             # oreille percee, dans le prolongement du pied gauche seulement [P]\n    f = union(f, o, r=.12);",
  "    o = inter(prisme(enveloppe([(0, 0, .595), (.44, .83, .30)], 40), PYZ, 1.47, X_PIED[1], .035), plan((0, 0, 0), (0, 0, -1)))              # oreille percee, dans le prolongement du pied gauche seulement [P]\n    f = union(f, o, r=.20);")
# gorge : dans la languette seulement, l'oeil reste entier
r("np.abs(np.hypot(u, w) - .55) - .072)", "np.abs(np.hypot(u, w) - .577) - .053)")
# mastic de l'axe inferieur : il recouvre le bord de l'axe
r("def axe_pivot(y, z, x0, x1, xi, rj, off, rc, pas):", "def axe_pivot(y, z, x0, x1, xi, rj, off, rc, pas, bord):")
r("rc : rayon du chambrage ; pas : profondeur du premier diametre.", "rc : rayon du chambrage ; pas : profondeur du premier diametre ; bord : (retrait, rayon) de l'arete du mastic au bout de l'axe.")
r("u1 = (x1 if c > 0 else -x0) - .03; k = revx([(c * u, q) for u, q in ((1.86, R_AXE - .01), (1.86, rc - .004), (1.892, rc - .004), (u1, R_AXE + .004), (u1, R_AXE - .01))][::c]", "u1 = (x1 if c > 0 else -x0) + bord[0]; k = revx([(c * u, q) for u, q in ((1.86, R_AXE - .01), (1.86, rc - .004), (1.892, rc - .004), (u1, bord[1]), (u1, bord[1] - .02))][::c]")
r("1.05, .67, (0, 0), .50, .10)", "1.05, .67, (0, 0), .50, .10, (-.03, R_AXE + .004))"); r("1.10, .60, (.078, -.045), .435, .04)", "1.10, .60, (.078, -.045), .42, .04, (.006, .39))")
r("lambda v: abs(abs(v[:, 0]) - 1.86) < 1e-6)", "lambda v: abs(np.abs(v[:, 0]) - 1.86) < 1e-6)")
# tresse : elle court dans les poches des deux compas, invisible de cote comme sur la photo ; le brin visible de face est remonte
r("ph(.60, 2.40, .48), ph(.93, 2.95, .36), ph(.98, 3.50, .36), ph(.72, 4.15, .39), ph(.40, 4.68, .42)]", "ph(.62, 2.42, .43), ph(.80, 2.75, .31), ph(.92, 3.03, .265), ph(.86, 3.30, .24), ph(.72, 3.56, .21), ph(.56, 3.85, .20), ph(.42, 4.12, .26), ph(.34, 4.36, .40), ph(X_TRESSE, 4.66, .425)]")
r("pb(x, 4.88, .245), pb(x, 4.80, .27), pb(x - .005, 4.70, .19), pb(.27, 4.44, -.05), pb(.13, 4.15, -.19), pb(-.02, 3.86, -.312), pb(-.42, 3.40, -.355), pb(-.95, 3.08, -.385), pb(-1.32, 2.92, -.33)]", "pb(x, 4.88, .245), pb(x, 4.80, .27), pb(x - .01, 4.69, .18), pb(.22, 4.50, 0), pb(.09, 4.31, -.13), pb(-.04, 4.13, -.262), pb(-.17, 3.96, -.32), pb(-.42, 3.64, -.22), pb(-.68, 3.36, -.21), pb(-.90, 3.15, -.26), pb(-1.08, 3.03, -.35), pb(-1.32, 2.92, -.33)]")
r('.105, 8, "caoutchouc_noir")', '.092, 8, "caoutchouc_noir")')
r("[(.95, 3.06, .36, .05)]", "[(.92, 3.03, .265, .05)]"); r("[(-.95, 3.08, -.385, .05), (-1.25, 3.0, -.35, .07)]", "[(-.92, 3.13, -.27, .05), (-1.25, 3.0, -.35, .07)]")
# economies : bride cachee du collier sans gorges, tube a 20 pans
r("tourne([(13.98, 0), (13.98, 1.90), (14.02, 1.94), (14.10, 1.94), (14.13, 1.87), (14.27, 1.87), (14.30, 1.94), (14.38, 1.94), (14.42, 1.90), (14.42, 0)], AXEY)", "tourne([(13.98, 0), (13.98, 1.90), (14.02, 1.94), (14.38, 1.94), (14.42, 1.90), (14.42, 0)], AXEY)")
r("(1.98, 14.45, 3.08), 3450)", "(1.98, 14.45, 3.08), 3260)"); r("revy(P, 22, \"alu_brut\", ferme=True, fins=fins)", "revy(P, 20, \"alu_brut\", ferme=True, fins=fins)"); r("3.18), 6100)]", "3.18), 6060)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
