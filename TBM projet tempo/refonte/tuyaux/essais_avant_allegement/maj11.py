p = "refonte/tuyaux/essais/neuf3.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
i = s.index("def _silicone("); j = s.index("def _annelee(")
s = s[:i] + '''def _silicone(pts, r, n=24, fin="silicone_gaine", plis=None, ang=9.0, lmax=3.0, gonfle=.03, coupe=None):
    """Gaine anti-feu en silicone, coque FERMEE : lisse, un peu gonflee par endroits, petits plis au creux des coudes entre les abscisses plis [V] (865).
    coupe : (point, cotes), la partie avant ce point, que personne ne voit de pres, a moins de cotes ; la jonction est sous un collier. Rend la piece et son axe."""
    P = souple(pts, .3); L = longueur(P); tot = float(L[-1]); T = np.gradient(P, L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; K = np.gradient(T, L, axis=0); c = np.linalg.norm(K, axis=1); e = .27; p = Piece()
    for k0, k1, n_ in ((0, len(P) - 1, n),) if coupe is None else (lambda k: ((0, k, coupe[1]), (k, len(P) - 1, n)))(int(np.argmin(np.linalg.norm(P - coupe[0], axis=1)))):
        d0, d1 = float(L[k0]), float(L[k1]); prof = [(0, r - .12), (0, r - .03), (.03, r)] if k0 == 0 else [(0, r)]

        def relief(d, a, U):
            d = d + d0; k = np.array([np.interp(d, L, K[:, i]) for i in range(3)]); w = float(np.linalg.norm(k)); g = r * gonfle * (math.sin(1.55 * d + r * 9) + .7 * math.sin(3.7 * d + 1)) * min(1, d / .5, (tot - d) / .5)
            return g + (.09 * r * min(1, w * r * 2) * np.clip(U @ (k / max(w, 1e-9)), 0, 1) ** 1.5 * math.cos(math.pi * d / e) if plis and plis[0] <= d <= plis[1] and w * r > .13 else 0 * a)
        if plis: prof += [(k * e - d0, r) for k in range(1, int(tot / e)) if max(plis[0], d0 + .1) <= k * e <= min(plis[1], d1 - .15) and np.interp(k * e, L, c) * r > .13]
        p = p + _coque(P[k0:k1 + 1], prof + ([(-.03, r), (-.0, r - .03), (-.0, r - .12)] if k1 == len(P) - 1 else [(-.0, r)]), n_, fin, ang, lmax, relief=relief)
    return p, allege(P, 6.0)


''' + s[j:]
r('zones=((0, 999),), cotes=(16, 6), plat=.58', 'zones=((0, 999),), cotes=(12, 5), plat=.58')
r('de vraies ondes (creux etroit, cote ronde) dans les zones proches de l\'oeil ; ailleurs, une section par coude.', 'de vraies ondes, creux etroit et cote ronde, dans les zones proches de l\'oeil (a, b) ; (a, b, 0) : ondes simples ; ailleurs, une section par coude.')
r('''        d = i * pas
        if any(a <= d <= b for a, b in zones): prof += [(d, r - creux), (d + pas * (1 - plat) / 2, r), (d + pas * (1 + plat) / 2, r)]''', '''        d = i * pas; z = next((q for q in zones if q[0] <= d <= q[1]), None)
        if z: prof += [(d, r - creux), (d + pas * (1 - plat) / 2, r), (d + pas * (1 + plat) / 2, r)] if len(z) < 3 else [(d, r - creux), (d + pas / 2, r)]''')
r('R, 28, plis=(60, 999));', 'R, 28, plis=(80, 999), coupe=(V(14.72, -.95, 41.75), 18));')
r('g = g + _annelee(A, .90, .355, .10, (1, .25, 0))', 'a_ = float(longueur(souple(A, .2))[-1]); g = g + _annelee(A, .90, .355, .10, (1, .25, 0), zones=((6.0, 13.5), (a_ - 9.5, 999), (0, 999, 0)))')
r('zones=((lb - 15.0, 999),))', 'zones=((lb - 11.5, 999), (lb - 17, 999, 0)))')
r('.585, .29, .035, 18)', '.585, .29, .035, 14)')
r('(.62, r_ - .10)], 28, f) + aux(_vis_b(.11, vis)', '(.62, r_ - .10)], 22, f) + aux(_vis_b(.11, vis, 7)')
open(p, "w", encoding="utf-8", newline="\n").write(s)
