import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
# rangs communs a la peau et au caoutchouc autour du bord d'attaque
r('''_NEZ = np.array([1, .72, .5, .34, .21, .11, .04]); X_LANG = 30.95      # rangs serres autour du bord d'attaque ; a l'emplanture, avant le bout du boudin, la peau fait le tour du bord d'attaque jusqu'a x X_LANG (cache sous le boudin)
def v_de(f, x, face): return float(uv(float(x), float(f(x)), face)[0, 1])
def autour(x, f, face, sens=1): v = v_de(f, x, face); return np.array([[-x, v * k] for k in np.r_[0, _NEZ[::-1]]])[::sens]''', '''BANDE = .72; _FH, _FB = np.array([1, .80, .60, .43, .30, .20, .12, .055]), np.array([1, .75, .5, .3, .14]); X_LANG = 30.95      # BANDE : largeur de la bandelette des vis ; _FH, _FB : rangs autour du bord d'attaque, communs a la peau et au boudin ; X_LANG : a l'emplanture, avant le bout du boudin, la peau fait le tour du bord d'attaque jusque la (cache sous le boudin)
def v_de(f, x, face): return float(uv(float(x), float(f(x)), face)[0, 1])
def nez(x, face): return (v_de(G.BOUDIN_H, x, "h") + BANDE) * _FH if face == "h" else (v_de(G.BOUDIN_B, x, "b") - BANDE) * _FB
def autour(x, f, face, sens=1): return np.array([[-x, v] for v in np.r_[0, nez(x, face)[::-1], v_de(f, x, face)]])[::sens]''')
r('''_S = np.array([0, .035, .60, .72])''', '''_S = np.array([0, .035, .60, BANDE])''')
r('''_F = np.array([.76, .55, .38, .25, .15, .07, 0])
''', '')
r('''    a, b = vh + _S, vb - _S; return np.r_[a, _F * a[-1], _F[::-1][1:] * b[-1], b[::-1]]''', '''    a, b = vh + _S, vb - _S; return np.r_[a, _FH[1:] * a[-1], 0.0, _FB[::-1][:-1] * b[-1], b[::-1]]''')
r('''    return np.array([PEAU.point(np.stack([np.full(15, -x), np.r_[v_de(av_h, x, "h") * _NEZ, 0.0, v_de(av_b, x, "b") * _NEZ[::-1]]], 1), d) for x in xs])''', '''    return np.array([PEAU.point(np.concatenate([autour(x, av_h, "h", -1), autour(x, av_b, "b")[1:]]), d) for x in xs])''')
# mailles : serrees a l'emplanture, au bout et le long du boudin
r('''X_REFENDS = (31.9, 34.4, 37.2, 40.5, 44.5, 49.0)
''', '''

def longe(f0, face, ecart, x0, x1, trous=(), pas=7.0, marge=.45):
    """lignes imposees en envergure, a la distance ecart derriere le bord avant f0, interrompues autour des trous"""
    x = lin(x0, x1, 600); P = uv(x, f0(x) - ecart, face); g = np.ones(600, bool); R = []
    for t in trous: g &= ~T.dedans(P, t) & (T.distance(P, t) > marge)
    for q in np.split(np.arange(600), np.nonzero(np.diff(g.astype(int)))[0] + 1):
        if g[q[0]] and x[q[-1]] - x[q[0]] > 2.0: R.append(P[q[np.round(lin(0, len(q) - 1, max(2, int((x[q[-1]] - x[q[0]]) / pas) + 1))).astype(int)]])
    return R
X_REFENDS = (31.9, 34.4, 37.2, 40.5, 44.5, 49.0, 232.6, 234.6, 236.4)
''')
r('refends(X_REFENDS, av_h, G.LEVRE, "h"))', 'refends(X_REFENDS, lambda x: av_h(x) - 1.0, lambda x: G.LEVRE(x) if x < 190 else G.AILERON_H(x), "h") + longe(av_h, "h", .95, 32.5, 109.4) + longe(av_h, "h", .95, 111.2, 229.8))')
r('refends(X_REFENDS, av_b, G.LEVRE_B, "b", tr))', 'refends(X_REFENDS, lambda x: av_b(x) - 1.0, lambda x: G.LEVRE_B(x) if x < 190 else G.AILERON_B0(x), "b", tr) + longe(av_b, "b", .95, 32.5, 108.1, tr) + longe(av_b, "b", .95, 109.9, 229.8, tr))')
# refends du bout : ne pas depasser la limite avec le bout d'aile
r('''    for x in xs:
        a = lin(float(f1(x)) + marge, float(f0(x)) - marge, 200);''', '''    for x in xs:
        a = lin(float(f1(x)) + marge, min(float(f0(x)), -144.2 if x > 231 else 0.0) - marge, 200);''')
# marche
r('d0=-.004, d1=.02, biseau=.008, maille=(3.5, 2.5), bord=(3., 2.)', 'd0=-.004, d1=.028, biseau=.010, maille=(2.4, 2.1), bord=(2.4, 2.1)')
# joint sous la fente entre le karman et la peau
r('''def rondelle(r, h, n=12):''', '''def joint_karman():
    """mastic peint au fond de la fente de 1 mm entre le bord du karman (x 29,60) et la peau : aucun jour"""
    hb = [autour(X0, av_h, "h", -1)[:-1], autour(X0, av_b, "b")]; ar = [uv(np.full(20, X0), lin(float(G.LEVRE(X0)) + .02, float(av_h(X0)), 20), "h")[:-1], uv(np.full(20, X0), lin(float(av_b(X0)), float(G.LEVRE_B(X0)) + .02, 20), "b")[1:]]; v = np.concatenate([ar[0], hb[0], hb[1], ar[1]])[:, 1]; n = len(v)
    P = np.stack([PEAU.point(np.stack([np.full(n, -x), v], 1), -.047) for x in (29.588, 29.66)]); return [dict(p=nappe(P, PEINT, vers=(0, 1, 0)), nom="AILE_JOINT_KARMAN", libelle="Mastic peint entre le karman et la peau de l'aile", ref="[C] DGA 1372", eclate=(-2, 0, 0), atlas="W", densite=.5, ouvert=1)]


def rondelle(r, h, n=12):''')
r("talon() + paroi_racine() + ", "talon() + joint_karman() + paroi_racine() + ")
open(f, "w", encoding="utf-8", newline="\n").write(s)
