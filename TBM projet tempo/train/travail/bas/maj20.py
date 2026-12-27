p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:130]); s = s.replace(a, b)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
# ---- cotes de la section, relevees flanc et face deplies
r("OEIL_B, OEIL_H = (-.64, -.12), (.05, .585)", '''S_E = [.7, 1.1, 1.9, 2.6, 3.2, 6]                 # abscisses ou sont donnees les demi-epaisseurs des bords, comptees depuis le plan des axes [P] flancs deplies sur trois photos nettes
E_BAS = ([.40, .395, .385, .38, .38, .38], [.32, .315, .295, .28, .275, .275])          # compas inferieur : devant, derriere
E_HAUT = ([.30, .30, .29, .285, .28, .28], [.39, .385, .38, .375, .375, .375])          # compas superieur : dessus, dessous
EP, WC, AME = .10, .015, .10                      # ceinture de bavure : demi-largeur ; decalage de la ceinture et de l'ame vers l'avant ou le dessous [P] ; demi-epaisseur de l'ame [E]
OEIL_B, OEIL_H = (-.64, -.12), (.05, .585)''')
coupe("def forge(", "    f = corps; x0, x1 = X_PIED", '''def forge(L, oeil, col, gauche, ep, em, wc, plaque, av=.437, pied=(.51, .585, 0, -.12, .312, .55), ra=R_AXE_B, trou=False, pave_=False, haut=False):
    """Forgeage commun aux deux branches, decrit pour l'inferieure (la superieure est la meme piece retournee d'un demi-tour autour de s) : plaque en A a bords releves en boudin des deux cotes, section en I. Rend le champ du corps et le contour de la ceinture de bavure.
    L : entraxe ; oeil : bouts de l'oeil du genou ; col : bord vertical du col ; gauche : x du bord oblique a s = 4,42 ; ep, em : hauteur des bords du cote w > 0 et du cote w < 0 ; wc : plan de la ceinture ; plaque : dessus des deux plaques sous l'oeil (w < 0, w > 0) ; av : plan des grandes pastilles ;
    pied : rayon du bossage du cote des pastilles, puis rayon et centre (s, w) du cote oppose, rayon des pastilles et hauteur du bras au droit de l'axe ; ra : rayon de l'axe."""
    k = (gauche + 1.885) / 2.95; g = lambda s: gauche + k * (s - 4.42); D = 3.49                                                      # bord gauche presque droit ; diagonale x + s = 3,49
    arche = [(-1.21, .50), (-1.17, .76), (-1.05, .93), (-.85, 1.00), (-.50, 1.13), (-.20, 1.235), (.04, 1.26), (.28, 1.24), (.60, 1.16), (.88, 1.05), (1.08, .91), (1.17, .77), (1.21, .50)]
    E = [(X_PIED[1], -.30), (1.94, 1.55), (col, D - col), (col, 5.2), (g(5.2), 5.2), (-1.885, 1.47), (-X_PIED[1], -.30), (-X_PIED[0], -.30)] + arche + [(X_PIED[0], -.30)]
    RE = [0, 1.3, .40, 0, 0, .7, 0, 0] + [.12] * len(arche) + [0]; ext = fd._polygone(adouci(E, RE, 7))
    bout = [(col, 4.785), (-.20, 4.785), (-.20, 4.60), (-.44, 4.60), (-.44, 4.785), (g(4.785), 4.785)] if haut else [(col, 4.785), (g(4.785), 4.785)]                       # encoche devant la rainure de la tresse
    C = [(1.905, .38), (1.94, 1.55), (col, D - col)] + bout + [(-1.885, 1.47), (-1.86, .38), (-1.26, .38)] + arche[1:-1] + [(1.26, .38)]; ceinture = adouci(C, [0, 1.3, .40] + [0] * len(bout) + [.7, 0, 0] + [.12] * (len(arche) - 2) + [0], 9)
    d = .325; xp = col - .21; t = L - .95                                                                                             # poche : contour releve face depliee, angles du bas arrondis au-dessus des pieds [P]
    Q = [(xp, t), (xp, D - d - xp), (1.505, D - d - 1.505), (1.50, 1.12), (1.02, 1.205), (.70, 1.368), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.756, 1.396), (-1.06, 1.19), (-1.545, 1.09), (-1.57, 1.75), (-1.57 + .302 * (t - 1.75), t)]
    poche = fd._polygone(adouci(Q, [.10, .30, .14, .24, .30, .30, .30, .30, .30, .30, .30, .24, .14, .10], 8)); tan = math.tan(math.radians(14.0))

    def corps(P):
        x, s, w = P.T; a = np.abs(w - wc); G = np.stack([x, s], 1)
        lat = (ext(G) + .032 + tan * np.maximum(a - EP, 0)) / math.hypot(1, tan); dalle = fd._i2(lat, np.maximum(w - np.interp(s, S_E, ep), -w - np.interp(s, S_E, em)), .12)                 # flancs en depouille, en retrait de la ceinture de bavure ; bords en boudin
        return fd._i2(dalle, -fd._i2(poche(G), AME - a, .21), .08)                                                                      # la poche existe des deux cotes de l'ame
''')
r("coin = prisme([(0, 0), (1.03, 0), (1.03, e + .07), (0, hc)], PYZ, a, b, .08)", "coin = prisme([(0, 0), (1.03, 0), (1.03, float(np.interp(1.03, S_E, ep))), (0, hc)], PYZ, a, b, .08)")
r("f = union(f, prisme(rect(oeil[1] - oeil[0] + .02, 1.0, .16, ox, 4.86, 15), np.eye(4), -.365, .365, .025), r=.05)                   # languette plate sous l'oeil, sur les deux faces",
  "a, b = oeil[0], oeil[1] - .06; f = union(f, prisme(rect(b - a, .72, .12, (a + b) / 2, L - .98 + .36, 15), np.eye(4), plaque[0], plaque[1], .035), r=.025)                   # plaque plate sous l'oeil, en relief sur les deux faces [P]")
r("f = union(f, prisme(rect(1.02, .66, .06, -.485, 2.26, 15), np.eye(4), .04, .152, .015, .55), r=.02)", "f = union(f, prisme(rect(1.10, .74, .06, -.485, 2.235, 15), np.eye(4), wc + AME - .02, PAVE, .008, 2.0), r=.015)                                          # pave de la marque de forge, bords en pente douce [P]")
r("f = moins(union(f, cylindre((TROU[0], TROU[1], 0), (TROU[0], TROU[1], .115), .225, .01), r=.02)", "f = moins(union(f, cylindre((TROU[0], TROU[1], 0), (TROU[0], TROU[1], wc + AME + .015), .225, .01), r=.02)")
coupe("EP = .08 ", "def ceinture(C", "PAVE = WC + AME + .05                             # dessus du pave qui porte la marque de forge\n\n\n")
r('S = np.diag([-1.0, 1, -1, 1]) if haut else np.eye(4); return extrusion(C, -EP, EP, [cercle(*TROU, .115, 12)], "train_blanc").T(S), prisme(C, S, -EP, EP, 0)',
  'S = np.diag([-1.0, 1, -1, 1]) if haut else np.eye(4); c = -WC if haut else WC; return extrusion(C, c - EP, c + EP, [cercle(*TROU, .115, 12)], "train_blanc").T(S), prisme(C, S, c - EP, c + EP, 0)')
r("f, C = forge(LB, OEIL_B, -.035, -.93, .265, trou=True, pave_=True)", "f, C = forge(LB, OEIL_B, -.035, -.93, *E_BAS, WC, (-.345, .425), trou=True, pave_=True)")
r("m, C = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, .29, .56, (.552, .59, -.045, -.05, .275, .54), R_AXE, trou=True, haut=True)", "m, C = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, *E_HAUT, -WC, (-.425, .36), .56, (.552, .64, -.045, -.07, .275, .54), R_AXE, trou=True, haut=True)")
r("return p.T(MB @ repere((-.485, 2.26, .152), UZ, (-1.0, 0, 0)))", "return p.T(MB @ repere((-.475, 2.31, PAVE), UZ, (-1.0, 0, 0)))")
# ---- bande du compas inferieur : la levre avant est plus haute
coupe("    L = [((-.56, 2.93, .0), (1, 0, 0)),", "    q = bande(", """    L = [((-.56, 2.93, .0), (1, 0, 0)), ((-.585, 2.935, .12), (.8, 0, .6)), ((-.69, 2.95, .185), (.25, 0, 1)), ((-.87, 2.995, .265), (.4, 0, 1)), ((-1.03, 3.05, .355), (.4, 0, 1)), ((-1.17, 3.12, .395), (-.1, 0, 1)), ((g(3.20) + .035, 3.20, .335), (-.7, 0, .7)),
         ((g(3.26) - .03, 3.26, .20), (-.96, 0, .25)), ((g(3.32) - .055, 3.32, .10), (-1, 0, .05)), ((g(3.37) - .06, 3.37, .01), (-1, 0, 0)), ((g(3.42) - .055, 3.42, -.08), (-1, 0, -.05)), ((g(3.455) - .02, 3.455, -.18), (-.95, 0, -.3)), ((g(3.475) + .04, 3.475, -.29), (-.6, 0, -.8)), ((g(3.485) + .16, 3.485, -.34), (0, 0, -1)),
         ((-.93, 3.47, -.355), (0, 0, -1)), ((-.79, 3.415, -.365), (0, 0, -1)), ((-.675, 3.30, -.355), (0, 0, -1)), ((-.60, 3.155, -.30), (0, 0, -1)), ((-.565, 3.02, -.19), (0, -.45, -.9)), ((-.56, 2.935, -.05), (0, -1, -.1))]
""")
# ---- tresse sous le compas superieur : elle passe sous la plaque de l'oeil
r("ph(.72, 3.56, .21), ph(.56, 3.85, .20), ph(.42, 4.12, .26), ph(.34, 4.36, .40), ph(X_TRESSE, 4.66, .425)]", "ph(.72, 3.56, .215), ph(.56, 3.84, .235), ph(.44, 4.06, .34), ph(.36, 4.25, .45), ph(X_TRESSE, 4.52, .466)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
