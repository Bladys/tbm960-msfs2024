# -*- coding: utf-8 -*-
"""deuxieme passe sur le coffre : normales soudees des pieces coulees, trous de la tablette en decalcomanie, densites, allegements."""
import sys
F, G_ = sys.argv[1:3]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:140]); t = t.replace(a, b)


rem("""def oriente(p):
""", '''def soude(o, angle=30.0):
    """piece coulee : les coins d'un meme sommet dont les normales s'ecartent de moins de `angle` degres partagent leur moyenne ; meme aspect, deux fois moins de sommets dans le jeu."""
    me = o.data; n = len(me.loops); N = np.zeros(3 * n, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); s = np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", s); o_ = np.argsort(s, kind="stable"); R = N.copy(); c = math.cos(math.radians(angle))
    for g in np.split(o_, np.nonzero(np.diff(s[o_]))[0] + 1):
        reste = list(g)
        while reste:
            m = N[reste].sum(0); m = N[reste[int(np.argmax(N[reste] @ m))]]; k = [i for i in reste if N[i] @ m > c]; v = N[k].sum(0); R[k] = v / np.linalg.norm(v); reste = [i for i in reste if i not in set(k)]
    me.normals_split_custom_set(R.tolist()); me.update(); return o


def oriente(p):
''')
rem('d_(c.coule(f, (-.32, -.26, -.60), (1.06, .37, .04), "SOUTE_LOQUET_%s_LEVIER" % k, 880, "alu_brut", R, .028, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)])', 'd_(soude(c.coule(f, (-.32, -.26, -.60), (1.06, .37, .04), "SOUTE_LOQUET_%s_LEVIER" % k, 880, "alu_brut", R, .028, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]))')
rem('d_(c.coule(f, (X(18.8), y - 2.5, a - 1.0), (X(25.05), y + 2.5, a + 1.0), "SOUTE_BARRE_FOURCHE", 1430, "rouge_peint", pas=.065, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)])', 'd_(soude(c.coule(f, (X(18.8), y - 2.5, a - 1.0), (X(25.05), y + 2.5, a + 1.0), "SOUTE_BARRE_FOURCHE", 1430, "rouge_peint", pas=.065, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]))')
rem('d_(c.coule(c.union(h, g2, r=.12), (-9.23, yb - .37, -87.04), (1.0, 3.4, -75.9), "SOUTE_HOUSSES", 2020, "rouge_vif", pas=.15, directions=[(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])', 'd_(soude(c.coule(c.union(h, g2, r=.12), (-9.23, yb - .37, -87.04), (1.0, 3.4, -75.9), "SOUTE_HOUSSES", 2020, "rouge_vif", pas=.15, directions=[(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]), 45.0)')
rem('d_(c.coule(f, (-.30, -.26, -.40), (1.55, .26, .04), "GPU_LOQUET_LEVIER", 900, "nickel", R, .03, directions=V)', 'd_(soude(c.coule(f, (-.30, -.26, -.40), (1.55, .26, .04), "GPU_LOQUET_LEVIER", 900, "nickel", R, .03, directions=V))')
# trous de la tablette : l'oeil les voit d'en dessous, tout est noir derriere : decalcomanie
i = t.index("def perforations("); j = t.index("def tablette():", i); t = t[:i] + t[j:]
rem('''PERFORE = [(12.82, -.39, -78.32, -81.44), (12.82, -.39, -84.70, -88.95)]        # zones perforees (x, x, a, a) [M]
''', '''PERFORE = [("coffre_trous_av", (12.82, -.39, -78.32, -81.44)), ("coffre_trous_ar", (12.82, -.39, -84.70, -88.95))]        # zones perforees (x, x, a, a) [M] : tout est noir au-dessus et l'oeil d'un homme debout est plus haut que la tablette, les trous sont donc dessines
''')
rem('''    pose("calculateur", "SOUTE_CALCULATEUR",''', '''    for n, (x0, x1, a0, a1) in PERFORE: xm, am = (x0 + x1) / 2, (a0 + a1) / 2; o = INCL @ np.array([xm, Y_TAB, am, 1.0]); pose(n, "SOUTE_TABLETTE", o[:3], INCL[:3, :3] @ np.array([0, -1.0, 0]), (1.0, 0, 0), "Trous de la tablette du coffre : rangs en quinconce", "[M] pas des trous mesuré par autocorrélation sur LVYd")
    pose("calculateur", "SOUTE_CALCULATEUR",''')
open(F, "w", encoding="utf-8", newline="\n").write(t)
d = open(G_, encoding="utf-8").read()


def rd(a, b):
    global d
    assert d.count(a) == 1, (d.count(a), a[:120]); d = d.replace(a, b)


rd('''calculateur=(3.20, 1.10))
''', '''calculateur=(3.20, 1.10), coffre_trous_av=(13.60, 3.50), coffre_trous_ar=(13.60, 4.63))
TROUS = dict(coffre_trous_av=(13.21, 3.12), coffre_trous_ar=(13.21, 4.25)); PPT = 90      # zones perforees de la tablette : etendue des centres des trous, finesse de l'image
''')
rd('''    # ---- plaque du calculateur''', '''    # ---- trous de la tablette : quinconce mesure par autocorrelation sur LVYd (pas .49 in, rangs a .39 in, diametre .224 in) ; fond noir, tranche de la tole a peine plus claire d'un cote, crasse legere autour
    for nom, (lx, la) in TROUS.items():
        k = 4 * PPT; l, h = TAILLES[nom]; im = Image.new("RGBA", (round(l * k), round(h * k)), (9, 9, 10, 0)); D = ImageDraw.Draw(im); nr, nx = round(la / .39), round(lx / .245); r = .112

        def rond(x, y, r_, c): D.ellipse(((x + l / 2 - r_) * k, (y + h / 2 - r_) * k, (x + l / 2 + r_) * k, (y + h / 2 + r_) * k), fill=c)
        for c_, dr in (((9, 9, 10, 46), .022), ((9, 9, 10, 110), .010)):
            for j in range(nr + 1):
                for i in range(j % 2, nx + 1, 2): rond(-lx / 2 + lx * i / nx, -la / 2 + la * j / nr, r + dr, c_)
        for j in range(nr + 1):
            for i in range(j % 2, nx + 1, 2): x, y = -lx / 2 + lx * i / nx, -la / 2 + la * j / nr; rond(x, y, r, (62, 60, 54, 255)); rond(x + .010, y + .006, r - .012, (10, 10, 11, 255))
        im.resize((round(l * PPT), round(h * PPT)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))

    # ---- plaque du calculateur''')
open(G_, "w", encoding="utf-8", newline="\n").write(d); print("ok")
