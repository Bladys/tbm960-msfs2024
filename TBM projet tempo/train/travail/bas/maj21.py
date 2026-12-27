p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:130]); s = s.replace(a, b)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
r("E_BAS = ([.40, .395, .385, .38, .38, .38], [.32, .315, .295, .28, .275, .275])", "E_BAS = ([.42, .42, .415, .415, .42, .44], [.32, .315, .295, .28, .275, .275])")
r("E_HAUT = ([.30, .30, .29, .285, .28, .28], [.39, .385, .38, .375, .375, .375])", "E_HAUT = ([.30, .30, .29, .285, .28, .28], [.33, .35, .435, .445, .445, .445])")
coupe("def forge(", "    ox = (oeil[0] + oeil[1]) / 2;", '''PASTILLE = (.25, .56, .312)                       # grandes pastilles du compas inferieur : s et w du dessus, rayon [P]


def forge(L, oeil, col, gauche, ep, em, wc, plaque, pied=(.51, .585, 0, -.12), ra=R_AXE_B, trou=False, pave_=False, haut=False):
    """Forgeage commun aux deux branches, decrit pour l'inferieure (la superieure est la meme piece retournee d'un demi-tour autour de s) : plaque en A a bords releves en boudin des deux cotes, section en I. Rend le champ du corps et le contour de la ceinture de bavure.
    L : entraxe ; oeil : bouts de l'oeil du genou ; col : bord vertical du col ; gauche : x du bord oblique a s = 4,42 ; ep, em : hauteur des bords du cote w > 0 et du cote w < 0 ; wc : plan de la ceinture ; plaque : dessus des deux plaques sous l'oeil (w < 0, w > 0) ;
    pied : rayon du bossage du cote w > 0, puis rayon et centre (s, w) du cote oppose ; ra : rayon de l'axe."""
    k = (gauche + 1.885) / 2.95; g = lambda s: gauche + k * (s - 4.42); D = 3.49                                                      # bord gauche presque droit ; diagonale x + s = 3,49
    arche = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]
    E = [(X_PIED[1], -.30), (1.94, 1.55), (col, D - col), (col, 5.2), (g(5.2), 5.2), (-1.885, 1.47), (-X_PIED[1], -.30), (-X_PIED[0], -.30)] + arche + [(X_PIED[0], -.30)]
    RE = [0, 1.3, .40, 0, 0, .7, 0, 0] + [.12] * len(arche) + [0]; ext = fd._polygone(adouci(E, RE, 7))
    bout = [(col, 4.785), (-.20, 4.785), (-.20, 4.60), (-.44, 4.60), (-.44, 4.785), (g(4.785), 4.785)] if haut else [(col, 4.785), (g(4.785), 4.785)]                       # encoche devant la rainure de la tresse
    C = [(1.905, .38), (1.94, 1.55), (col, D - col)] + bout + [(-1.885, 1.47), (-1.86, .38), (-1.26, .38)] + arche[1:-1] + [(1.26, .38)]; ceinture = adouci(C, [0, 1.3, .40] + [0] * len(bout) + [.7, 0, 0] + [.12] * (len(arche) - 2) + [0], 9)
    d = .325; xp = col - .21; t = L - .95; fond = [(1.02, 1.205), (.70, 1.368), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.756, 1.396), (-1.06, 1.19)]                 # poche : contour releve face depliee ; angles du bas arrondis au-dessus des pieds [P]
    haut_g = (-1.55 + .302 * (t - 1.75), t); Q = [(xp, t), (xp, D - d - xp), (1.505, D - d - 1.505), (1.50, 1.12)] + fond + [(-1.53, 1.09), (-1.55, 1.75), haut_g]; poche = devant = fd._polygone(adouci(Q, [.10, .30, .14, .24] + [.30] * 7 + [.24, .14, .10], 8))
    if haut:                                                                                                                           # dessus du compas superieur : la levre file jusqu'au flanc et l'avant du pied descend dans la poche [P]
        Q = [(xp, t), (xp, D - d - xp), (1.97, D - d - 1.97), (1.97, .45), (1.24, .45), (1.24, 1.13)] + fond + [(-1.24, 1.13), (-1.24, .45), (-1.97, .45), (-1.97, 1.16), (-1.55, 1.78), haut_g]; devant = fd._polygone(adouci(Q, [.10, .30, 0, 0, 0, .14] + [.30] * 7 + [.14, 0, 0, 0, .20, .10], 8))
    tan = math.tan(math.radians(14.0))

    def corps(P):
        x, s, w = P.T; a = np.abs(w - wc); G = np.stack([x, s], 1); q = np.clip((s - .9) / 1.0, 0, 1); q = q * q * (3 - 2 * q)                # au droit des pieds, le flanc est droit et la ceinture s'efface [P]
        lat = (ext(G) - .004 + .036 * q + tan * q * np.maximum(a - EP, 0)) / np.hypot(1, tan * q); dalle = fd._i2(lat, np.maximum(w - np.interp(s, S_E, ep), -w - np.interp(s, S_E, em)), .14)      # flancs en depouille, en retrait de la ceinture de bavure ; bords en boudin
        return fd._i2(dalle, -fd._i2(np.where(w > wc, devant(G), poche(G)), AME - a, .21), .09)                                         # la poche existe des deux cotes de l'ame
    f = corps; x0, x1 = X_PIED; xm = (x0 + x1) / 2; r1, rp, sp, wp = pied; plaques = []
    for c in (1, -1):                                                                                                                  # pieds : bossage rond autour de l'axe, une grande pastille ronde usinee du cote w > 0 [P]
        bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), r1, .06), cylindre((c * x0, sp, wp), (c * x1, sp, wp), rp, .06), r=.05)
        if haut:
            bos = inter(bos, plan((0, -.692 * .60, -.722 * .60), (0, -.692, -.722)), r=.03); a, b = sorted((c * (x0 + .03), c * (x1 + .02)))                              # arriere dans le prolongement de l'oreille
            f = union(f, prisme([(0, 0), (1.62, 0), (1.62, .03), (.42, .56), (0, .56)], PYZ, a, b, .08), r=.10); f = union(f, bos, r=.14); s0, w0, n = .13, .568, 18; q = .265
        else:
            a, b = sorted((c * (x0 + .02), c * (x1 - .02))); f = union(f, prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .46)], PYZ, a, b, .08), r=.10); f = union(f, bos, r=.14); s0, w0, q = PASTILLE; n = 22
            f = (lambda A, B: lambda P: (lambda u, v, k: np.maximum(k, np.minimum(u, v)) - np.hypot(np.maximum(k - u, 0), np.maximum(k - v, 0)))(A(P), B(P), np.interp(P[:, 1], [s0 - .05, s0 + .15], [.02, .38])))(f, cylindre((c * xm, s0, .1), (c * xm, s0, w0 - .012), q - .004, 0))       # gorge douce au-dessus de la pastille, arete nette dessous
        z = w0 - .05; plaques.append((revolution([(z, 0), (z, q), (w0 - .012, q), (w0, q - .012), (w0, 0)], n, "train_blanc", seuil=30).T(repere((c * xm, s0, 0), UZ, UX)), cylindre((c * xm, s0, z), (c * xm, s0, w0), q, .0)))
''')
r("(a + b) / 2, L - .98 + .36, 15), np.eye(4), plaque[0], plaque[1], .035), r=.025)", "(a + b) / 2, L - .98 + .36, 15), np.eye(4), plaque[0], plaque[1], .04), r=.025)")
r("f = moins(union(f, cylindre((TROU[0], TROU[1], 0), (TROU[0], TROU[1], wc + AME + .015), .225, .01), r=.02), cylindre((TROU[0], TROU[1], -1), (TROU[0], TROU[1], 1), .098, 0), r=.01)", "f = moins(f, cylindre((TROU[0], TROU[1], -1), (TROU[0], TROU[1], 1), .098, 0), r=.01)")
r("    return f, ceinture\n", "    return f, ceinture, plaques\n")
r("f, C = forge(LB, OEIL_B, -.035, -.93, *E_BAS, WC, (-.345, .425), trou=True, pave_=True); return dresse(f), ceinture(C)", "f, C, q = forge(LB, OEIL_B, -.035, -.93, *E_BAS, WC, (-.345, .47), trou=True, pave_=True); return dresse(f), [ceinture(C)] + q")
r("m, C = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, *E_HAUT, -WC, (-.425, .36), .56, (.552, .64, -.045, -.07, .275, .54), R_AXE, trou=True, haut=True)", "m, C, q = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, *E_HAUT, -WC, (-.475, .36), (.552, .64, -.045, -.07), R_AXE, trou=True, haut=True); S = np.diag([-1.0, 1, -1, 1])")
r("return dresse(moins(f, rainure, r=.012)), ceinture(C, True)", "return dresse(moins(f, rainure, r=.012)), [ceinture(C, True)] + [(a.T(S), place(b, S)) for a, b in q]")
r("f, q = champ_haut() if haut else champ_bas(); L, w = (LH, -1) if haut else (LB, 1); xm = sum(X_PIED) / 2; soin = [((c * xm, .11, w * .45), .36) for c in (1, -1)] + [((-w * abs(TROU[0]), TROU[1], 0), .16)] + ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22)] if haut else [])",
  "f, q = champ_haut() if haut else champ_bas(); L, w = (LH, -1) if haut else (LB, 1); soin = [((-w * abs(TROU[0]), TROU[1], 0), .16)] + ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22)] if haut else [((1.27, 1.41, .36), .26), ((-1.30, 1.38, .36), .26)])")
r("M=K.T2H @ (MH if haut else MB), plaques=[q], soin=soin)", "M=K.T2H @ (MH if haut else MB), plaques=q, soin=soin)")
r("3520 if haut else 3460)", "3440 if haut else 3340)")
r("union(champ_haut()[0], champ_haut()[1][1])", "union(champ_haut()[0], champ_haut()[1][0][1])")
r("(X1M + .02, Y1F + .05, 3.18), 6060)]", "(X1M + .02, Y1F + .05, 3.18), 5860)]")
# ---- bande : la levre avant est a 0,42
coupe("    L = [((-.56, 2.93, .0), (1, 0, 0)),", "    q = bande(", """    L = [((-.56, 2.93, .0), (1, 0, 0)), ((-.585, 2.935, .125), (.8, 0, .6)), ((-.69, 2.96, .20), (.35, 0, 1)), ((-.87, 3.04, .30), (.5, 0, 1)), ((-1.03, 3.13, .405), (.45, 0, 1)), ((-1.16, 3.20, .455), (-.05, 0, 1)), ((g(3.275) + .045, 3.275, .385), (-.7, 0, .7)),
         ((g(3.33) - .025, 3.33, .235), (-.96, 0, .25)), ((g(3.375) - .055, 3.375, .11), (-1, 0, .05)), ((g(3.415) - .06, 3.415, .02), (-1, 0, 0)), ((g(3.45) - .055, 3.45, -.08), (-1, 0, -.05)), ((g(3.48) - .02, 3.48, -.18), (-.95, 0, -.3)), ((g(3.495) + .04, 3.495, -.29), (-.6, 0, -.8)), ((g(3.50) + .16, 3.50, -.34), (0, 0, -1)),
         ((-.93, 3.48, -.355), (0, 0, -1)), ((-.79, 3.42, -.365), (0, 0, -1)), ((-.675, 3.305, -.355), (0, 0, -1)), ((-.60, 3.155, -.30), (0, 0, -1)), ((-.565, 3.02, -.19), (0, -.45, -.9)), ((-.56, 2.935, -.05), (0, -1, -.1))]
""")
r("ph(.72, 3.56, .215), ph(.56, 3.84, .235), ph(.44, 4.06, .34), ph(.36, 4.25, .45), ph(X_TRESSE, 4.52, .466)] + [_oeil(LH, X_TRESSE, f, .565) for f in (56, 65, 74)]", "ph(.72, 3.56, .22), ph(.56, 3.83, .26), ph(.44, 4.04, .38), ph(.36, 4.24, .51), ph(X_TRESSE, 4.50, .522), ph(X_TRESSE, 4.76, .522)] + [_oeil(LH, X_TRESSE, f, .565) for f in (60, 67, 74)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
