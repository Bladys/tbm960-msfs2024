# -*- coding: utf-8 -*-
"""Coin avant des deux portes relu en grand (09_70ynwe, 10_abylut) : latte plus haute, joint en D, boulons de lame plus bas, equerre et sa fente ouverte, goujon des deux cotes, lame fixe."""
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:150]); s=s.replace(a,b)
# plateau gauche
ech("np.interp(-a, [47.22, 49.45, 51.40, 60.70, 61.70], [.64, .625, .40, .40, .62])","np.interp(-a, [47.22, 48.85, 51.40, 60.70, 61.70], [.64, .61, .40, .40, .62])")
ech("((-49.45, -51.40, -60.70, -61.70) if c > 0 else (-51.0, -57.0))","((-48.85, -51.40, -60.70, -61.70) if c > 0 else (-51.0, -57.0))")
# boulons dores de la lame avant : tetes basses
ech("for x in (.50, 1.38, 2.25): A(revolution([(-.02, 0), (-.02, .112), (.11, .112), (.135, .088), (.135, .055), (.07, 0)], 10, \"cadmium_jaune\"), A0, at=(.61, -x, .172))",
    "for x in (.50, 1.38, 2.25): A(revolution([(-.02, 0), (-.02, .106), (.050, .106), (.073, .084), (.073, .052), (.015, 0)], 12, \"cadmium_jaune\"), A0, at=(.63, -x, .172))")
# lattes
ech("LATTES = [(-47.70, -62.65),","LATTES = [(-47.47, -62.65),")
ech("VIS_LATTE = [np.linspace(-48.00, -62.36, 15)","VIS_LATTE = [np.linspace(-47.93, -62.36, 15)")
a=s.index("    P = []; S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.285, .170)"); b=s.index("    return somme(P)",a)
s=s[:a]+'''    P = []; S_ = lambda um, vm, z, d=0.0: [(x, y, z - d * q) for x, y, q in ((.285, .190, 1), (um, .190, 1), (um, .220, 1), (um - .015, .235, 1), (.42, .235, 1), (.365, .246, 1), (.330, .278, .5), (.314, .32, 0), (.262 + (.505 - vm) * .35, vm - .014, 0), (.248 + (.505 - vm) * .35, vm, 0), (.222 + (.505 - vm) * .35, vm, 0), (.208 + (.505 - vm) * .35, vm - .014, 0), (.256, .29, 0), (.262, .22, .5))]          # aile penchee sur le joint, conge entre les deux ailes ; d : recul de l'ame au bout [P]
    for i, (a0, a1) in enumerate(LATTES):
        z0, z1 = le_long(c, a0), le_long(c, a1); av = [(.90, .505, 0, 0)] if i == 2 else [(.74, .488, 0, .08), (.85, .500, .04, .17), (.90, .505, .16, .32)]; ar = [(.90, .505, .25), (.84, .498, .06), (.70, .48, 0)]; n = max(1, math.ceil((z0 - z1) / 9.0))          # grand arrondi au coin bas de l'avant [P]
        P.append(pose(voile([S_(u, v, z0 - e, d) for u, v, e, d in av] + [S_(.90, .505, z0 + (z1 - z0) * t / n) for t in range(1, n)] + [S_(u, v, z1 + e) for u, v, e in ar], BLANC), c, A0, "UVD"))
        for a in VIS_LATTE[i]: P.append(pose(vis(.082, .052, 7, BRUNI), c, float(a), at=(.50, 0, .235)))          # petites, brunes et ternes, pas dorees comme celles de la lame avant [P]
'''+s[b:]
# joint : section en D, base plate contre l'aile de la latte
a=s.index("    P = []; n = 10; R_ = lambda r, z:"); b=s.index("    for i, (a0, a1) in enumerate(((-47.56, -62.65),)",a)
s=s[:a]+'''    P = []; ang = (62, 95, 130, 165, 200, 235, 268, 300, 330, 0, 30); R_ = lambda r, z: [(.115 + r * math.cos(math.radians(t)), .385 + r * math.sin(math.radians(t)), z) for t in ang]; D_ = lambda z: R_(.155, z)[:7] + [(.215, .245, z), (.252, .282, z), (.232, .40, z), (.212, .519, z)]          # D : rond cote charniere, base plate contre l'aile de la latte [P]
    for a0, a1 in ((-47.33, -62.68), (-66.69, -81.29)):
        z0, z1 = le_long(c, a0), le_long(c, a1); q = voile([R_(.112, z0 - .6), R_(.112, z0)] + [D_(z0 + (z1 - z0) * t / 2) for t in range(3)], ROUGE)
        P.append(pose(peint(q, lambda x, y, z: z0 - .61 < z < z0 - .05 and math.hypot(x - .115, y - .385) < .105, "caoutchouc_noir"), c, A0, "UVD"))
'''+s[b:]
ech("[(0.03, .12, z), (um, .12, z), (um, .163, z), (.25, .163, z), (.10, .27, z)]","[(0.03, .12, z), (um, .12, z), (um, .184, z), (.24, .184, z), (.10, .27, z)]")
ech("[S_(.70, z0), S_(.82, z0 - .08), S_(.85, z0 - .22), S_(.85, (z0 + z1) / 2), S_(.85, z1 + .22), S_(.80, z1 + .08), S_(.68, z1)]","[S_(.80, z0), S_(.86, z0 - .05), S_(.875, z0 - .16), S_(.875, (z0 + z1) / 2), S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)]")
# lame fixe avant
ech("q = [(-.34, .205), (-.34, ht - .15), (-.49, ht)] + ([(-2.62, ht), (-2.16, .50), (-2.24, .205)] if c > 0 else [(-2.24, ht), (-2.36, .52), (-2.40, .205)])          # bord arriere en biais a gauche, presque droit a droite ; pied plus long [P]",
    "q = [(-.34, .205), (-.34, ht - .15), (-.49, ht)] + ([(-2.98, ht), (-2.30, .60), (-2.18, .50), (-2.18, .205)] if c > 0 else [(-1.86, ht), (-1.97, ht - .15), (-1.97, .205)])          # bord arriere en grand biais a gauche, droit a droite [P]")
ech("A(bloc([(-2.10, .205), (-2.10, .36), (-2.95, .36), (-2.95, .205)], -.06, -.012, c=.012, fin=BLANC), a)","A(bloc([(-1.90, .205), (-1.90, .36), (-2.95, .36), (-2.95, .205)], -.06, -.012, c=.012, fin=BLANC), a)")
ech("for x in ((-.62, -1.55), (-.42, .42 - l), (-.24, -3.16))[k]:","for x in ((-.52, -1.20) if c > 0 else (-.62, -1.60), (-.42, .42 - l), (-.24, -3.16))[k]:")
ech("A(vis(.15, .07, 8, \"cadmium_jaune\" if k == 0 else \"acier_phosphate\"), a, at=(x, .66 if k == 0 else .62 if ht > .9 else .50, .03))","A(vis(.16, .075, 8, \"cadmium_jaune\" if k == 0 else \"acier_phosphate\"), a, at=(x, .45 if k == 0 else .62 if ht > .9 else .50, .03))")
# equerre droite et goujons
a=s.index("def equerre():"); b=s.index("# ------------------------------------------------------------------ ferrure de porte et bielles")
s=s[:a]+'''def goujon(c):
    """Goujon qui pend a une patte de la lame fixe avant, juste devant le bout du joint : tete six pans doree a droite, brunie a gauche [P]."""
    A = lambda p, at=(0, 0, 0): pose(p, c, A0, "UDV", at, False); T = (.12, -2.0, 0); f = ("cadmium_jaune", BRUNI) if c < 0 else (BRUNI, "acier_phosphate")
    return A(bloc([(.01, -1.72), (.01, -1.94), (.06, -2.11), (.15, -2.13), (.205, -2.06), (.205, -1.90)], 1.0, 1.05, c=.015, fin=BLANC)) + A(hexa(.17, .23, 0, f[0]).T(rot("X", 180)), (*T[:2], .56)) + A(revolution([(.55, 0), (.55, .088), (.77, .088), (.77, .05), (1.06, .05), (1.06, 0)], 9, f[1]), T)


def equerre():
    """Equerre blanche du coin avant droit : plaque en travers, fendue depuis son bord exterieur, la fente cernee de jaune ; retour le long de l'avion avec son gros boulon dore [P]. Rien de semblable a gauche sur la photo."""
    P = []; A = lambda p, ordre="UVD", at=(0, 0, 0): P.append(pose(p, -1, A0, ordre, at, False)); f = lambda e, u: [(u, 1.547 + e), (.2785 + .37 * e, 1.3264 + .93 * e)] + [(.26 + (.05 + e) * math.cos(math.radians(t)), 1.28 + (.05 + e) * math.sin(math.radians(t))) for t in (32, -22, -76)] + [(.2415 - .37 * e, 1.2336 - .93 * e), (u, 1.363 - e)]          # fente ouverte
    A(bloc([(-.17, 1.10), (-.12, .93), (.03, .67), (.24, .595), (.34, .42), (.455, .42), (.455, 1.80), (.36, 1.90), (-.17, 1.90)] + f(0, -.17), -3.44, -3.36, c=.018, fin=BLANC)); A(bloc([(-.165, 1.31), (.22, 1.165), (.43, 1.14), (.43, 1.86), (-.165, 1.86)] + f(.004, -.165), -3.37, -3.337, c=.008, fin="cadmium_jaune"))
    A(bloc([(-3.385, .42), (-3.90, .42), (-4.06, .58), (-4.06, 1.32), (-3.90, 1.54), (-3.385, 1.84)], .39, .455, c=.02, fin=BLANC), "DVU"); A(boulon(.33, .17, .085, .16, "cadmium_jaune", .195, "visserie"), "DVU", (-3.74, .75, .455))
    return somme(P)


'''+s[b:]
ech("    return somme(P)\n\n\n# ------------------------------------------------------------------ lattes vissees et joints","    return somme(P) + goujon(c)\n\n\n# ------------------------------------------------------------------ lattes vissees et joints")
ech("\"Équerre avant droite, avec sa lumière, son boulon et son goujon dorés\"","\"Équerre avant droite, avec sa fente cernée de jaune et son boulon doré\"")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
