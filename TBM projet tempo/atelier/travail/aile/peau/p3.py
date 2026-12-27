import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
# --- coques posees sur la peau : pas de dos
r('''def troue(C, D, g, fin, dec=0.0):
    """solide entre deux grilles dont seules les cases g (n-1, m-1) existent : chants poses sur chaque bord libre"""''', '''def coque(C, D, g, fin, dec=0.0):
    """tole collee : face C dont seules les cases g (n-1, m-1) existent, et chants jusqu'a D sur chaque bord libre ; pas de dos (il touche la peau, jamais visible)"""''')
r("a = nappe(C, fin, dec); b = nappe(D, fin, dec + 700); F, UV, M = [], [], []; k = lambda i, j: i * m + j", "a = nappe(C, fin, dec); F, UV = [], []; k = lambda i, j: i * m + j")
r("q = i * (m - 1) + j; F += [a.f[q], tuple(z + o for z in b.f[q][::-1])]; UV += [a.uv[q], b.uv[q][::-1]]", "q = i * (m - 1) + j; F.append(a.f[q]); UV.append(a.uv[q])")
r("return Piece().ajoute(V[u], [tuple(int(re[i]) for i in f) for f in F], UV, fin)", "return ouverte(Piece().ajoute(V[u], [tuple(int(re[i]) for i in f) for f in F], UV, fin))")
r('''    if not entaille: return plein(C, D, "degivreur")
    xa, xb, va, vb = entaille; i0, i1''', '''    g = np.ones((n - 1, m - 1), bool)
    if entaille: xa, xb, va, vb = entaille; i0, i1''')
r('''; g = np.ones((n - 1, m - 1), bool); g[i0:i1, j0:j1] = False; return troue(C, D, g, "degivreur")''', '''; g[i0:i1, j0:j1] = False
    return coque(C, D, g, "degivreur")''')
r('''    """solide ferme autour du bord d'attaque entre x0 et x1.''', '''    """caoutchouc colle autour du bord d'attaque entre x0 et x1.''')
r('boudin(b1[0], b1[1] - j, (1.2, .8), None, 6.6)', 'boudin(b1[0], b1[1] - j, (.25, .25), None, 6.6)'); r('RADAR_G[0], None, (2.2, 1.0))', 'RADAR_G[0], None, (.35, .35))'); r('b3[1] - j, (2.2, 1.0), None)', 'b3[1] - j, (.35, .35), None)')
r('eclate=(0, 0, 14), atlas="W", densite=.8, niv=5, **({"cote": c} if c else {}))', 'eclate=(0, 0, 14), atlas="W", densite=.8, niv=5, ouvert=1, **({"cote": c} if c else {}))')
# --- bord du train
r('[(-.004, -.012), (-.004, -.17), (-.05, -.17), (-.05, -.012)], "composite_blanc")', '[(-.004, -.012), (-.05, -.012), (-.05, -.17)], "composite_blanc", boucle=False, bord=(3., 3.))')
r('''ref="[M] D-FBNV", eclate=(0, -10, 0), atlas="W")]''', '''ref="[M] D-FBNV", eclate=(0, -10, 0), atlas="W", ouvert=1)]''')
# --- coupelle
i = s.index("def coupelle():"); j = s.index("def vis_boudin():")
s = s[:i] + '''def coupelle():
    """vis cruciforme de 8 mm au creux de sa coupelle grise bombee de 15 mm ; base ouverte, posee sur la bandelette du boudin"""
    n = 12; t = lin(0, 2 * np.pi, n + 1)[:-1]; V = [(math.cos(q) * r, math.sin(q) * r, z) for r, z in ((.293, .0), (.19, .030), (.165, .026)) for q in t]; F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(1) for i in range(n)] + [tuple(range(n, 2 * n))]; M = ["alu_brosse"] * n + ["visserie"]; V = V[:2 * n]
    for k, (a, b) in enumerate(((.105, .026), (.026, .105))): o = len(V); z = .0312 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; F.append((o, o + 1, o + 2, o + 3)); M.append("fond_vis")
    return ouverte(Piece().ajoute(V, F, [[(V[i][0] + (0 if m != "fond_vis" else 2), V[i][1]) for i in f] for f, m in zip(F, M)], M))


''' + s[j:]
# --- panneau du logement : face visible seule ; dos sous le spoiler a part
r('''    p = plein(C, K, NID, BLANC, NID, fins=FINS_LOG) if s else plein(C[:, ::-1], K[:, ::-1], NID, BLANC, NID, fins=FINS_LOG[::-1]); R = [dict(p=p, nom="AILE_LOGEMENT", libelle="Panneau blanc du logement du volet, sous l'extrados, avec son long raidisseur en chapeau", ref="[M] N101NX, N940ZA", eclate=(0, 0, 8), atlas="X", densite=.55)]; Q = []''', '''    p = nappe(C, NID, fins=FINS_LOG) if s else retourne(nappe(C, NID, fins=FINS_LOG)); R = [dict(p=p, nom="AILE_LOGEMENT", libelle="Panneau blanc du logement du volet, sous l'extrados, avec son long raidisseur en chapeau", ref="[M] N101NX, N940ZA", eclate=(0, 0, 8), atlas="X", densite=.55, ouvert=1)]; Q = []
    i = int(np.argmin(np.abs(C[:, NC // 2, 0] - 147.15))); q = np.concatenate([K[i:, 8:], C[i:, -1:]], 1); R.append(dict(p=nappe(q, BLANC, vers=(0, 1, 0)), nom="AILE_FOND_SPOILER", libelle="Fond du logement du spoiler : dessus du panneau du logement du volet", ref="[C] N101NX", eclate=(0, 5, 3), atlas="X", densite=.6, ouvert=1))''')
# --- nervure exterieure : la bielle passe au ras de l'intrados, le passage est une encoche ouverte vers le bas
r('''    R = []
    for nom, plan, vers, l in (("AILE_NERVURE_I"''', '''    R = []; c1 = np.array(cercle(0, 0, 1, 24))
    for nom, plan, vers, l in (("AILE_NERVURE_I"''')
r('''B = section_plan(plan, lin(float(K[-1, 2]), ah, 5), "b", -.125); P = C.plat(np.concatenate([H, K, B])); tr = C.plat(passe_bielle(plan)[None]) + .70 * np.array(cercle(0, 0, 1, 24))
        R += [dict(p=T.tole(nom, C, P, [tr], d0=-.08''', '''B = C.plat(section_plan(plan, lin(float(K[-1, 2]), ah, 5), "b", -.125)); ce = C.plat(passe_bielle(plan)[None]); tr = [ce + .70 * c1]
        if vers: yb = float(np.interp(ce[0, 0], B[:, 0], B[:, 1])); q = math.asin((yb - ce[0, 1]) / .60); q = lin(math.pi - q, q, 15); B = np.concatenate([B[B[:, 0] < ce[0, 0] - .66], ce + .60 * np.stack([np.cos(q), np.sin(q)], 1), B[B[:, 0] > ce[0, 0] + .66]]); tr = []
        P = np.concatenate([C.plat(np.concatenate([H, K])), B]); R += [dict(p=T.tole(nom, C, P, tr, d0=-.08''')
r('''eclate=(0, 0, 6), atlas="X", densite=.6), dict(p=T.moulure(C, tr, [(.0, .004)''', '''eclate=(0, 0, 6), atlas="X", densite=.6)]
        if tr: R += [dict(p=T.moulure(C, tr[0], [(.0, .004)''')
r("ax = C.plat(G.RAIL_E.pt(-78, 252, 26.6)[None]) + .50 * np.array(cercle(0, 0, 1, 24))", "ax = C.plat(G.RAIL_E.pt(-78, 252, 26.6)[None]) + .38 * c1")
# --- vis six pans sans sommets inutiles
r('''def rondelle(r, h, n=12):''', '''def nette(p):
    """retire les sommets qui ne servent a aucune face"""
    u = np.unique(np.concatenate([np.array(f) for f in p.f])); re = -np.ones(len(p.v), int); re[u] = np.arange(len(u)); q = Piece(); q.v, q.f, q.uv, q.m = np.asarray(p.v, float)[u], [tuple(int(re[i]) for i in f) for f in p.f], p.uv, p.m; return q


def rondelle(r, h, n=12):''')
r("b = six_pans(.42, .19, fin=\"visserie\") + rondelle(.30, .03)", "b = nette(six_pans(.42, .19, fin=\"visserie\") + rondelle(.30, .03))")
# --- mailles serrees pres de l'emplanture, ou la peau se creuse pour rejoindre le karman
r('''def peaux():
    j = G.X_JOINT_PEAU;''', '''def refends(xs, f0, f1, face, trou=None, marge=.9, pas=2.2):
    """lignes a x constant imposees au maillage, du bord arriere f1 au bord avant f0, interrompues autour d'un trou (contour a plat)"""
    R = []
    for x in xs:
        a = lin(float(f1(x)) + marge, float(f0(x)) - marge, 200); P = uv(np.full(200, x), a, face); g = np.ones(200, bool) if trou is None else ~T.dedans(P, trou) & (T.distance(P, trou) > marge)
        for q in np.split(np.arange(200), np.nonzero(np.diff(g.astype(int)))[0] + 1):
            if g[q[0]] and a[q[-1]] - a[q[0]] > 1.0: R.append(P[q[np.round(lin(0, len(q) - 1, max(2, int((a[q[-1]] - a[q[0]]) / pas) + 1))).astype(int)]])
    return R
X_REFENDS = (31.9, 34.4, 37.2, 40.5, 44.5, 49.0)


def peaux():
    j = G.X_JOINT_PEAU;''')
r('lin(float(av_h(j)), float(G.LEVRE(j)), 24), "h")])', 'lin(float(av_h(j)), float(G.LEVRE(j)), 24), "h")] + refends(X_REFENDS, av_h, G.LEVRE, "h"))')
r('lin(float(av_b(j)), float(G.LEVRE_B(j)), 20), "b")])', 'lin(float(av_b(j)), float(G.LEVRE_B(j)), 20), "b")] + refends(X_REFENDS, av_b, G.LEVRE_B, "b", tr[0]))')
open(f, "w", encoding="utf-8", newline="\n").write(s)
