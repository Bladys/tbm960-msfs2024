p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("COINS = ((OEIL_B[0] - .015, OEIL_B[0] - .006, -.17), (OEIL_B[1] + .010, OEIL_B[1] + .002, .50))", "COINS = ((OEIL_B[0] - .028, OEIL_B[0] - .006, -.30), (OEIL_B[1] + .010, OEIL_B[1] + .002, .50))")
r("[([(x, LB - .50), (e, LB - .50), (e, LB + .7), (x + 1.2 * k, LB + .7)], .12, .95) for x, e, k in COINS]", "[([(x, LB - .525), (e, LB - .525), (e, LB + .7), (x + 1.225 * k, LB + .7)], .12, .95) for x, e, k in COINS]")
i = s.index("def coins_genou():"); j = s.index("_A = [((0, 0), (.022, 0)")
s = s[:i] + '''def coins_genou():
    """Mastic qui comble les deux coins ouverts du compas inferieur, de part et d'autre de l'oeil : bourrelets lisses au doigt, qui couvrent l'arrondi de la plaque et rejoignent le cordon [P].
    Sections successives (s - LB ; x et w au bord cote fourche ; x et w au bord cote oeil ; bombe), de la pointe vers le cordon ; le dessous est noye dans le metal."""
    T = []
    for A in ([(-.530, -.670, .385, -.645, .385, .002), (-.495, -.687, .395, -.619, .516, .020), (-.440, -.695, .395, -.615, .522, .022), (-.360, -.712, .390, -.606, .516, .022), (-.250, -.705, .420, -.612, .460, .010)],
              [(-.530, -.108, .385, -.122, .385, .001), (-.495, -.094, .412, -.133, .432, .008), (-.460, -.080, .420, -.143, .442, .012), (-.410, -.055, .410, -.160, .450, .018), (-.330, -.062, .400, -.158, .445, .015), (-.250, -.088, .410, -.150, .460, .008)]):
        V = []
        for s, xf, wf, xo, wo, b in A:
            z = math.sqrt(max(.25 - s * s, .0225)); V += [(xf, LB + s, z)] + [(xf + (xo - xf) * t, LB + s, wf + (wo - wf) * t + 4 * b * t * (1 - t)) for t in (0, .25, .5, .75, 1)] + [(xo, LB + s, z)]
        m, n = 7, len(A); F = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(n - 1) for i in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + i for i in range(m))]; V = np.array(V); q = Piece().ajoute(V, F, [[(0.0, 0.0)] * len(f) for f in F], "mastic_noir"); v, t = _triangles(q)
        T.append(q if (np.cross(v[t[:, 0]], v[t[:, 1]]) * v[t[:, 2]]).sum() > 0 else Piece().ajoute(V, [f[::-1] for f in F], [[(0.0, 0.0)] * len(f) for f in F], "mastic_noir"))
    return (T[0] + T[1]).T(MB)


''' + s[j:]
r("(.868, 0), (.868, .372), (.90, .372), (.962, .345)", "(.880, 0), (.880, .352), (.905, .357), (.962, .345)")
r("[.88, 1.0, 1.15, 1.36], [.022, .018, 0, -.045]", "[.88, .97, 1.15, 1.36], [.010, .022, 0, -.045]")
r("3220 if haut else 3190)]", "3220 if haut else 3110)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
