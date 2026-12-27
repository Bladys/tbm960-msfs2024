# -*- coding: utf-8 -*-
"""premiere passe sur les seules fonctions issue_* de pieces_fus_vitrage.py : planche T pour le dedans, coins et trous ronds, grain fin, faces jamais vues retirees."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read(); i0 = t.index("# ================================================================== issue de secours (groupe ISSUE)"); tete, t = t[:i0], t[i0:]


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:150]); t = t.replace(a, b)


rem('''D_GARNI = -2.73                                   # face vue de la garniture mobile ; le conge du hublot R2 s'y raccorde
''', '''D_GARNI = -2.73                                   # face vue de la garniture mobile ; le conge du hublot R2 s'y raccorde
D_GRAIN = .7                                      # finesse des garnitures a grain fin de la planche T : la meme que dans pieces_fus_escalier.py (un seul carreau de grain par planche)


def issue_ouvre(p, cache=("cuivre",)):
    """coque ouverte : d'un solide ferme (sens des faces deja vers le dehors), retire les faces jamais vues, marquees "cuivre" """
    q = Piece(); q.v = p.v; k = [i for i in range(len(p.f)) if p.m[i] not in cache]; q.f, q.uv, q.m = [p.f[i] for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]; V = np.asarray(p.v, float); c = V.mean(0); s = sum(float((V[f[0]] - c) @ np.cross(V[f[j]] - c, V[f[j + 1]] - c)) for f in p.f for j in range(1, len(f) - 1))
    if s < 0: q.f, q.uv = [tuple(f)[::-1] for f in q.f], [list(u)[::-1] for u in q.uv]
    n = sorted({i for f in q.f for i in f}); r = {a: b for b, a in enumerate(n)}; q.v = V[n]; q.f = [tuple(r[i] for i in f) for f in q.f]; q.sens = True; return q
''')
# cadre du panneau : coins ronds ; raidisseurs et face cachee non modelises (entre la tole et la garniture, jamais vus)
i = t.index("    c = _ci(.06, 5.0); p = anneau(KI, c, [(-.14, -.07)"); j = t.index("    return p + cuvette(KI,", i); t = t[:i] + '''    c = _ci(.018, 5.0); p = issue_ouvre(anneau(KI, c, [(-.14, -.07), (-.14, -.60), (-.12, -.62), (.53, -.62), (.55, -.64), (.55, -.95), (.53, -.97), (-1.15, -.97)], ["joint_noir"] * 5 + ["primaire_vert"] * 2 + ["cuivre"]))      # le chant se voit dans la fente, l'aile et son bord sous le panneau qui s'ouvre : garnis de noir
    bac = cuvette(KI, T.decale(leger(KI, v, .02, 3.4), .06), .07, -.06, -.40, "plastique_noir"); r = p + bac; r.sens = True; return r
''' + t[t.index("\n", j) + 1:]
rem('''"""cadre du panneau : tole pliee a large face [O] fig. 7.3.14, quatre raidisseurs, et la cuvette noire du volet exterieur"""''', '''"""cadre du panneau : tole pliee a large face [O] fig. 7.3.14, et la cuvette noire du volet exterieur ; les quatre raidisseurs, entre la tole et la garniture, ne se voient jamais"""''')
rem('''    return anneau(KI, _ci(.035, 4.0), [(-.10, -.60), (-.10, -.30), (.06, -.155), (.27, -.17), (.27, -.60)], "joint_caoutchouc")''', '''    return issue_ouvre(anneau(KI, _ci(.018, 4.0), [(-.10, -.60), (-.10, -.33), (-.05, -.215), (.05, -.160), (.17, -.155), (.25, -.215), (.27, -.31), (.27, -.60)], ["joint_caoutchouc"] * 7 + ["cuivre"]))      # boudin rond ; son dos est colle a l'aile''')
rem('''    c = _ci(.033, 4.2); W = T._dehors(c)''', '''    c = _ci(.02, 4.2); W = T._dehors(c)''')
rem('''(len(c), len(X_))), "cadre_porte_gris")
''', '''(len(c), len(X_))), "cadre_porte_gris"); p.angle = 30.0
''')
# garniture : grain fin, un seul cote, coins ronds
rem('''T.tole("ISSUE_GARNITURE", KI, leger(KI, C, .03, 4.4), trous=[trou_garniture(KI, "R2", .04), leger(KI, lo, .035, 3.0)], d0=D_GARNI, d1=-2.64, maille=(3.6, 9.0), biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0))''', '''T.tole("ISSUE_GARNITURE", KI, leger(KI, C, .012, 4.4), trous=[trou_garniture(KI, "R2", .04), leger(KI, lo, .02, 3.0)], d0=D_GARNI, d1=-2.64, maille=(3.6, 9.0), biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0))''')
rem('''r = anneau(KI, k, [(.10, -.99), (.04, -2.65), (-.02, -2.65), (.04, -.99)], CREME, ferme=False); return [o, r]''', '''r = issue_ouvre(anneau(KI, k, [(.10, -.99), (.09, -1.60), (.04, -2.65), (-.02, -2.65), (.04, -.99)], [CREME] * 3 + ["cuivre", CREME], ferme=False)); return [o, r]''')
# cache : trous ronds
rem('''trous=[r(-23.25, .78, 14), r(-21.5, .50, 10)]''', '''trous=[r(-23.25, .78, 32), r(-21.5, .50, 24)]''')
rem('''KI, leger(KI, c, .02, 3.4), trous=[r(''', '''KI, leger(KI, c, .008, 3.4), trous=[r(''')
# poignee : plaque rouge, trou rond, axe d'acier
rem('''X.bloc(pl, AXE_Z - .06, AXE_Z + .06, .025, "alu_brut", .025, [tr, _rond(0, -.98, .17, 10)]); b = tige(-1.52, 1.52, .17, 10, "alu_brut", .02)''', '''X.bloc(pl, AXE_Z - .06, AXE_Z + .06, .025, "rouge_peint", .025, [tr, _rond(0, -.98, .17, 18)]); b = tige(-1.52, 1.52, .17, 16, "acier_nu", .02)''')
rem('''pl = X.adouci([(-1.50, d - .10), (1.50, d - .10), (1.66, -1.62), (-1.66, -1.62)], [.05, .05, .55, .55]); tr = [(-.86, .42), (.86, .42), (1.05, -.60), (.50, -.60), (.28, -.40), (0, -.34), (-.28, -.40), (-.50, -.60), (-1.05, -.60)]''', '''pl = X.adouci([(-1.50, d - .10), (1.50, d - .10), (1.66, -1.62), (-1.66, -1.62)], [.05, .05, .55, .55], 15); tr = X.adouci([(-.86, .42), (.86, .42), (1.05, -.60), (.50, -.60), (.28, -.40), (0, -.34), (-.28, -.40), (-.50, -.60), (-1.05, -.60)], [.14, .14, .10, .10, .12, .3, .12, .10, .10], 30)''')
rem('''.35, .35, .8, .8], .3), .035, 3.0); W = T._dehors(lo)''', '''.35, .35, .8, .8], .3), .02, 3.0); W = T._dehors(lo)''')
rem('''p = p + couronne(KI, R, np.array([-2.655, -1.0, -1.0, -2.655]), "cadre_porte_gris")''', '''p = p + couronne(KI, R, np.array([-2.655, -1.0, -1.0, -2.655]), "cadre_porte_gris")''')
# planches
i = t.index("def issue(L):"); q = t[i:]


def rq(a, b, n=1):
    global q
    assert q.count(a) == n, (q.count(a), a[:150]); q = q.replace(a, b)


rq('''aj = lambda p, nom, os_, lib, ref, ecl, atl, **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=atl, **k))''', '''aj = lambda p, nom, os_, lib, ref, ecl, atl="T", **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=atl, **k))      # planche T : tout le dedans ; D : la tole peinte par la livree et le volet''')
rq('''"[O] manuel, fig. 7.3.14 et 7.3.15", (-10, 3, 0), "D")''', '''"[O] manuel, fig. 7.3.14 et 7.3.15", (-10, 3, 0), densite=.6, ouvert=1)''')
rq('''"Cadre et raidisseurs du panneau, cuvette de la poignée extérieure"''', '''"Cadre du panneau, garni de noir, et cuvette de la poignée extérieure"''')
rq('''"[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), "D")''', '''"[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), densite=.7, ouvert=1)''')
rq('''"[E] déduit du mouvement", (-5, 1.5, 0), "C", densite=.7)''', '''"[E] déduit du mouvement", (-5, 1.5, 0), densite=.7)''')
rq('''"[M] F-HAHF, guide officiel", (9, 0, 0), "D", densite=.7)''', '''"[M] F-HAHF, guide officiel", (9, 0, 0), densite=D_GRAIN, detail="GARNITURE")''')
rq('''"Bord replié de l'habillage, contre le cadre du panneau", "[E]", (5, 0, 0), "D", densite=.6)''', '''"Bord replié de l'habillage, contre le cadre du panneau", "[E]", (5, 0, 0), densite=D_GRAIN, detail="GARNITURE", ouvert=1)''')
rq('''    aj(issue_rebord(yt), "ISSUE_REBORD", "ISSUE", "Tronçon de tablette et panneau de cuir qui partent avec l'issue", "[M] joints relevés sur F-HAHF", (13, -3, 0), "D", densite=.7)''', '''    r, cu = issue_rebord(yt); aj(r, "ISSUE_REBORD", "ISSUE", "Tronçon de tablette qui part avec l'issue, et son fond noir", "[M] joints relevés sur F-HAHF", (13, -3, 0), densite=.7); aj(cu, "ISSUE_REBORD_CUIR", "ISSUE", "Panneau de cuir noir sous la tablette, qui part avec l'issue", "[M] joints relevés sur F-HAHF", (13, -5, 0), densite=.7, detail="CUIR")''')
rq('''"[M] [O] plaquette n° 24", (15, 2, 0), "D")''', '''"[M] [O] plaquette n° 24", (15, 2, 0), densite=D_GRAIN, detail="GARNITURE")''')
rq('''"Poignée intérieure : la tirer fait rentrer les deux griffes", "[O] fig. 7.3.14, plaquette n° 24", (12, 2, 0), "D")''', '''"Poignée intérieure rouge : la tirer fait rentrer les deux griffes", "[O] fig. 7.3.14, plaquette n° 24 : forme et bande rouge ; [E] plaque entière rouge", (12, 2, 0))''')
rq('''"[O] fig. 7.3.14, cotes [E]", (7, 1, 0), "D")''', '''"[O] fig. 7.3.14, cotes [E]", (7, 1, 0), densite=.7)''')
t = t[:i] + q
rem('''    return p + _dalle(V, (-.45, 0, 0), "cuir_noir", NOIR)''', '''    return p, _dalle(V, (-.45, 0, 0), "cuir_noir", NOIR)''')
open(F, "w", encoding="utf-8", newline="\n").write(tete + t); print("ok")
