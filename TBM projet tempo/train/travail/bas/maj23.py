p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:130]); s = s.replace(a, b)
r("EP, WC, AME = .10, .015, .10                      #", "EP, WC, AME = .095, .015, .105                    #")
# ---- poche : le bord gauche file droit jusqu'au coin de la plaque
r("haut_g = [(-1.55 + .302 * (L - 1.28 - 1.75), L - 1.28), (-.60, t)];", "haut_g = [(-.655, t)];")
r("[.24, .14, .25, .05], 8))", "[.24, .14, .12], 8))"); r("[.14, 0, 0, 0, .20, .25, .05], 8))", "[.14, 0, 0, 0, .20, .12], 8))")
# ---- ceinture : bouts suivant l'entraxe
r("bout = [(col, 4.785), (-.20, 4.785), (-.20, 4.60), (-.44, 4.60), (-.44, 4.785), (g(4.785), 4.785)] if haut else [(col, 4.785), (g(4.785), 4.785)]                       # encoche devant la rainure de la tresse",
  "u0, u1, v = L - .615, L - .53, X_TRESSE; bout = [(col, u0), (.12 - v, u0), (.12 - v, L - .69), (-.12 - v, L - .69), (-.12 - v, u1), (g(u1), u1)] if haut else [(col, u0), (g(u1) + .2, u0), (g(u1) + .2, u1), (g(u1), u1)]                       # encoche devant la rainure de la tresse")
# ---- plaque sous l'oeil : face visible exacte ; bout de la nervure
i = s.index("    a, b = oeil[0], oeil[1] - .06; f = moins(f, prisme([(-1.3, L - .64)"); j = s.index("    if pave_:", i)
s = s[:i] + """    a, b = oeil[0] - .005, oeil[1] - .05; f = moins(f, prisme([(-1.3, L - .84), (a - .06, L - .84), (a - .06, 7), (-1.3, 7)], np.eye(4), .33, 1.6, .08), r=.03)                       # bout de la nervure abattu a plat devant la rondelle [P]
    c = rect(b - a, .68, .18, (a + b) / 2, L - .61, 18); f = union(f, prisme(c, np.eye(4), plaque[0], 0, .04), r=.03); z, z1 = wc + AME - .02, plaque[1]                      # plaque plate a coins tres ronds sous l'oeil, en relief sur les deux faces [P]
    plaques.append((colonne(c, [(z, 0), (z1 - .034, 0), (z1 - .010, .010), (z1, .034)], ["train_blanc"] * 3), prisme(c, np.eye(4), z, z1, .034)))
""" + s[j:]
r("""    for a, b in ((-3.0, oeil[0]), (oeil[1], 3.0)):                                                                                     # degagement autour du boulon du genou et de l'oeil de l'autre branche
        f = moins(f, cylindre((a, L, 0), (b, L, 0), .60, 0), r=.02)
""", """    for a, b, q in ((-3.0, oeil[0] - .07, .505), (oeil[0] - .07, oeil[0], .60), (oeil[1], 3.0, .60)):                                  # degagement autour des rondelles, des joints du genou et de l'oeil de l'autre branche
        f = moins(f, cylindre((a, L, 0), (b, L, 0), q, 0), r=.015)
""")
# ---- tresse au genou
r("X_TRESSE = .32                                    # la tresse passe le genou au milieu de l'oeil du compas superieur [P] [E]\n", "")
r("PASTILLE = (.25, .56, .312) ", "X_TRESSE = .38                                    # la tresse passe le genou sous l'oeil du compas superieur [P] [E]\nPASTILLE = (.25, .56, .312) ")
r("-(w * .857 + u * .515))", "-(w * .809 + u * .588))")
r("[_oeil(LH, X_TRESSE, f, .565) for f in (60, 67, 74)]", "[_oeil(LH, X_TRESSE, f, .565) for f in (60, 67)]")
i = s.index("    x = X_TRESSE; A = [_oeil(LB, x, f, .55, True) for f in (50, 36, 22, 8, -6, -20)]"); j = s.index("    G = [pb(*q) for q in", i)
s = s[:i] + """    x = X_TRESSE; a = np.radians([56, 42, 28, 14, 2]); A = [((x, LB - .5525 * math.cos(t), -.5525 * math.sin(t)), (0, -math.cos(t), -math.sin(t))) for t in a]                       # arc autour du genou
    A += [((x, LB - u, w), n) if x is None else ((x, LB - u, w), n) for x, u, w, n in ((.375, .597, .14, (0, -1, 0)), (.30, .655, .222, (0, -.93, -.35)), (.17, .715, .238, (0, -.72, -.69)), (.07, .85, .185, (0, -.67, -.74)), (.025, 1.0, .108, (-.1, -.67, -.74)),
        (-.002, 1.12, .015, (-.7, -.4, -.6)), (-.032, 1.25, -.115, (-1, 0, -.1)), (-.062, 1.42, -.215, (-1, 0, 0)), (-.112, 1.55, -.258, (-.7, 0, .7)), (-.22, 1.64, -.303, (0, 0, 1)), (-.30, 1.68, -.30, (0, 0, 1)), (-.38, 1.70, -.262, (0, 0, 1)))]      # visible entre l'oeil et le col [P], puis glissee le long du col, passe derriere lui
    R = MB[:3, :3]
""" + s[j:]
r("    return tresse(A) + tresse(F) + balaye(allege(souple(G, .10), 9, .5), .092, 8, \"caoutchouc_noir\")", "    return bande([pb(*q) for q, _ in A], [R @ np.array(n, float) for _, n in A], .14, .045, TRESSE, .14) + tresse(F) + balaye(allege(souple(G, .10), 9, .5), .092, 8, \"caoutchouc_noir\")")
s = s.replace("((x, LB - u, w), n) if x is None else ((x, LB - u, w), n) for x, u, w, n in", "((x, LB - u, w), n) for x, u, w, n in")
# ---- bande du compas inferieur : plus mince, posee sur l'enveloppe de la nervure
i = s.index("    L = [((-.56, 2.93, .0), (1, 0, 0)),"); j = s.index("    q = bande(", i)
s = s[:i] + """    L = [((-.56, 2.93, .0), (1, 0, 0)), ((-.585, 2.935, .125), (.8, 0, .6)), ((-.69, 2.96, .195), (.35, 0, 1)), ((-.87, 3.04, .30), (.5, 0, 1)), ((-1.03, 3.13, .408), (.40, 0, 1)), ((-1.16, 3.20, .456), (-.05, 0, 1)), ((g(3.275) + .087, 3.275, .405), (-.66, .21, .72)),
         ((g(3.33) + .016, 3.33, .243), (-.93, .30, .22)), ((g(3.375) - .036, 3.375, .108), (-.951, .308, .05)), ((g(3.415) - .036, 3.415, .02), (-.951, .308, 0)), ((g(3.45) - .035, 3.45, -.075), (-.951, .308, -.05)), ((g(3.48) + .012, 3.48, -.18), (-.91, .295, -.28)), ((g(3.495) + .046, 3.495, -.26), (-.67, .22, -.71)), ((g(3.50) + .16, 3.50, -.312), (0, 0, -1)),
         ((-.93, 3.48, -.342), (0, 0, -1)), ((-.79, 3.42, -.352), (0, 0, -1)), ((-.675, 3.305, -.342), (0, 0, -1)), ((-.60, 3.155, -.29), (0, 0, -1)), ((-.565, 3.02, -.18), (0, -.45, -.9)), ((-.56, 2.935, -.05), (0, -1, -.1))]
""" + s[j:]
r("[b for _, b in L], .20, .085, \"teflon\")", "[b for _, b in L], .165, .055, \"teflon\", .15)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
