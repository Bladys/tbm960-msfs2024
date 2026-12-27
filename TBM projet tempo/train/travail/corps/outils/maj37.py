# -*- coding: utf-8 -*-
"""maj37 : part de pieces_v32.py. Bride : plus de gorge le long de l'anneau, fond arriere en S jusqu'au col ; marche gauche cachee sous la bride, marche droite qui meurt le long du col ; filet blanc ; mastic lisse."""
import io, sys
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/"; s = io.open(D + "pieces_v32.py", encoding="utf-8").read(); S = sys.argv[1]
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
r("c = [(1.75, .60)] + _courbe([(2.40, .60), (2.53, .78), (2.69, 1.02), (2.84, 1.16), (3.06, 1.27)], 3)", "c = [(1.45, -.10)] + _courbe([(1.97, .0), (2.16, .13), (2.29, .33), (2.40, .55), (2.53, .78), (2.69, 1.02), (2.84, 1.16), (3.06, 1.27)], 3)")
r("(1.86, 3.6), (.84, 2.07), (1.12, 1.75), (1.6, 1.2)]", "(1.86, 3.6), (.84, 2.07), (1.2, 1.0)]")
r("(.8, 26.9, .55), (3.6, K.Y_SOMMET + .1, 2.95)", "(.8, 26.9, -.15), (3.6, K.Y_SOMMET + .1, 2.95)")
r("flanc droit en S ; la face avant", "flanc droit en S, bords gauche et arriere qui rentrent dans l'anneau ; la face avant")
r("1: (.94, (.810, .586), .81, 27.96, ((1.98, -.12), (2.20, .31), (2.41, .66), (2.69, .97), (2.95, 1.14), (3.32, 1.24), (3.7, 1.32), (4.2, 1.48), (5.1, 1.55)))}",
  "1: (.94, (.810, .586), .81, 27.96, ((1.80, .10), (2.35, .80), (2.69, 1.25), (2.95, 1.42), (3.32, 1.46), (3.7, 1.44), (4.2, 1.49), (5.1, 1.55)))}      # a gauche elle ne sort que du flanc droit de la bride")
r("-1: (1.07, (.724, .690), 1.0, 27.80, ((2.03, .16),", "-1: (1.07, (.724, .690), 1.0, 27.80, ((1.90, -.25), (2.03, .16),")
r('''def _arete(f, g, r):''', '''def _meurt(P):
    """La ou la marche droite s'efface dans le plateau : derriere, le long du col [C]."""
    return (1 - _s((np.hypot(P[:, 0], P[:, 2]) - 2.1) / .6)[0]) * (1 - _s((P[:, 2] - .9) / .5)[0]) * (P[:, 0] < 0)


def _dessus(f):
    """Pose les deux tablettes sur les bras."""
    d, g = _tablette(-1), _tablette(1); f = union(f, g, r=.12); h = Y0 + TABLETTE[-1][0]

    def t(P): k = _meurt(P); return _u2v(f(P), np.maximum(d(P), P[:, 1] - h + .11 * k), .12 - .09 * k)
    return t


def _arete(f, g, r):''')
r("f = _bride(union(f, _tablette(-1), _tablette(1), r=.12)); f = _au_fut", "f = _bride(_dessus(f)); f = _au_fut")
r("plan((0, 27.95, 1.05), (0, -1, -.8)), r=.05)", "union(plan((0, 28.02, 0), (0, -1, 0)), plan((0, 27.95, 1.05), (0, -1, -.8))), r=.05)")
# filet blanc entre l'anneau usine et la bride
r('''    f = champ_corps(); return fondues(''', '''    f = champ_corps(); T = np.radians(np.linspace(26.5, 90.5, 15)); V = [(q * math.sin(t), K.Y_SOMMET + y, q * math.cos(t)) for t in T for q, y in ((1.922, -.02), (1.945, .011), (1.968, -.02))]; n = len(T) - 1; a = 1.95 * T; H = (0, .04, .08, .13)
    F = [(3 * i + k, 3 * i + 3 + k, 3 * i + 3 + (k + 1) % 3, 3 * i + (k + 1) % 3) for i in range(n) for k in range(3)]; UV = [[(a[i], H[k]), (a[i + 1], H[k]), (a[i + 1], H[k + 1]), (a[i], H[k + 1])] for i in range(n) for k in range(3)]
    F += [(0, 1, 2), (3 * n + 2, 3 * n + 1, 3 * n)]; UV += [[(9, 0), (9.02, .03), (9.04, 0)], [(9.1, 0), (9.12, .03), (9.14, 0)]]; filet = Piece().ajoute(V, F, UV, "train_blanc")      # peinture restee entre l'anneau usine et la bride [C]
    return reunit("CORPS_FUT", fondues(''')
r("plat=(K.Y_SOMMET, 2.02), plats=240), f=f)", "plat=(K.Y_SOMMET, 2.02), plats=200), f=f), filet)")
r('"CORPS_FUT", 10700, zones', '"CORPS_FUT", 10570, zones')
# mastic : normales fondues d'une facette a l'autre
r('o = fonderie(f, (-1.75, YA - 1.0, ZA - .95), (-.55, YA + .95, ZA + .95), "mastic_axe", 560, "mastic_noir", .04, vif=.006)', 'o = fondues(fonderie(f, (-1.75, YA - 1.0, ZA - .95), (-.55, YA + .95, ZA + .95), "mastic_axe", 560, "mastic_noir", .04, vif=.006), 70)')
io.open(S, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
