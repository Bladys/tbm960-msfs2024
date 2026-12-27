p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:110]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]

r("av=.445, pied=(.585, 0, -.12), rc=.42,", "av=.435, pied=(.51, .585, 0, -.12), rc=.42,")
r("av : hauteur des grandes pastilles ; pied : rayon et centre (s, w) du bossage ; rc : rayon du chambrage.", "av : plan des grandes pastilles ; pied : rayon du bossage du cote des pastilles, puis rayon et centre (s, w) du cote oppose ; rc : rayon du chambrage.")
coupe("    rp, sp, wp = pied\n", "    ox = (oeil[0] + oeil[1]) / 2;", '''    r1, rp, sp, wp = pied
    for c in (1, -1):                                                                                                                  # pieds : bossage rond qui s'epanouit dans le bras, une grande pastille plate usinee du cote w > 0 [P]
        bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), r1, .06), cylindre((c * x0, sp, wp), (c * x1, sp, wp), rp, .06), r=.05)
        if haut: bos = inter(bos, plan((0, -.692 * .60, -.722 * .60), (0, -.692, -.722)), r=.03)                                       # arriere dans le prolongement de l'oreille
        a, b = sorted((c * (x0 + .05), c * (x1 - .05))); coin = prisme([(0, 0), (1.35, 0), (1.35, e + .06), (0, r1 + .01)], PYZ, a, b, .08)
        f = union(f, coin, r=.10); f = union(f, bos, r=.14); f = union(f, cylindre((c * xm, .12, .05), (c * xm, .12, av), .312, .012), r=.02); f = moins(f, cylindre((c * xm, .12, av), (c * xm, .12, av + .6), .312, 0), r=.010)
''')
r(".29, .56, (.59, -.045, -.05), .50,", ".29, .56, (.552, .59, -.045, -.05), .50,")
r("cylindre((c * (x1 - .055), 0, 0), (c * 3, 0, 0), rc, 0), r=.012)", "cylindre((c * (x1 - .055), 0, 0), (c * 3, 0, 0), rc, 0), r=.012)")
r("np.abs(np.hypot(u, w) - .577) - .053)", "np.abs(np.hypot(u, w) - .584) - .050)")
r("tol=.007, n=6", "tol=.010, n=6")
r("(1.97, L + .58, 1.22 if haut else .56), 3640 if haut else 3480)", "(1.97, L + .58, 1.22 if haut else .60), 3620 if haut else 3470)")
r("(b + .06, y + d, z + d), 170))", "(b + .06, y + d, z + d), 156))"); r("(1.1, Y0F + .25, 1.1), 580)", "(1.1, Y0F + .25, 1.1), 540)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
