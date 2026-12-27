W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; f = W + "aile/pieces_aile_mecavolet.py"; t = open(f, encoding="utf-8").read(); p3 = open(W + "travail/aile/mecavolet/partie3.py", encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) >= 1, a[:80]; t = t.replace(a, b)
# coque : bouts et largeurs
a = p3.index('        Q = D["fixe"]; s0, s1'); b = p3.index('        q = _lin([(s0, 0.0)]')
p3 = p3[:a] + '''        Q = D["fixe"]; s0, s1 = Q[0][0], JOINT["fixe"]; u = np.array([0, .035, .09, .16, .25, .36, .48, .61, .74, .87, 1.0]); s = np.repeat((s0 + (s1 - s0) * u)[:, None], len(a), 1); f = 1 - (1 - u) ** 1.95; bout = dict(I=20.0, C=3.0, E=8.0)[k]; g = np.minimum(1, f * dict(I=1.3, C=1.0, E=1.7)[k])
        tl, tr = bout + (t0 - bout) * f, bout + (t1 - bout) * g; t = tl[:, None] + (tr - tl)[:, None] * (a[None] + 1) / 2
''' + p3[b:]
a = p3.index('        te = {"I": 372.0'); b = p3.index('    else: h = hb - .4')
p3 = p3[:a] + '''        te = s_bf(k); g = np.clip((s - te + 10) / (sh_ - te + 10), 0, 1); hb = np.where(s > te - 10, float(h_peau(k, te - 10, tm)) * (1 - g) + hh * g, hb); kq = _lin(list(Q[:-1]) + [(sh_, he + (he - Q[-3][1]) / (se - Q[-3][0]) * (sh_ - se))], s); h = hb - .4 - b[None] * (hb - kq)
''' + p3[b:]
p3 = p3.replace('''    if moitie == "fixe": J[0] = P[0] + np.array([0, -.9, 0]) + (J[1] - P[1]) * 0; J[0, :, 0] += 3.0; J[1:, :, 0] = np.maximum(J[1:, :, 0], P[0, 0, 0] + 4.0)
''', '''    if moitie == "fixe": J[0] = P[0]; J[0, :, 0] += 3.0; P[0, :, 1] -= 1.2; J[1:, :, 0] = np.maximum(J[1:, :, 0], P[0, 0, 0] + 4.0)
    J[..., 1] = np.minimum(J[..., 1], np.maximum(P[:, :1, 1], P[:, -1:, 1]) - .02)
''').replace("J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]", "J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]")
p3 = p3.replace("def coque(k, moitie):", '''def s_bf(k):
    """abscisse s du bord de fuite du volet dans le plan du rail"""
    s, x = 300.0, G.RAILS[k].x
    for _ in range(12): q = G.RAILS[k].pt(s, float(h_peau(k, s, 0.0)), 0); s += (float(q[2]) - float(G.a_bf(float(q[0])))) * 25.4
    return s


def coque(k, moitie):''')
i = t.index("# ================================================================== liste"); t = t[:i] + p3 + "\n\n" + t[i:]
# chanfrein du dessous en mm
r('blo = lambda C, a, b, c=.8, fin="rail_creme", **o: FO.bloc(mil(C), a * K, b * K, c * K, fin, **o)', 'blo = lambda C, a, b, c=.8, fin="rail_creme", bas=0.0: FO.bloc(mil(C), a * K, b * K, c * K, fin, bas=bas * K)')
# corps du verin externe : champ miroir, pour garder les normales dehors
r('return FT.coule(f, (-12 * K, -16 * K, 7 * K), (53 * K, 46 * K, 48 * K), "MVOLET_CORPS_" + k, tri, NOIR, M=M, pas=.045)', '''lo, hi = np.array([-12, -16, 7.0]) * K, np.array([53, 46, 48.0]) * K
    if k == "E": S = np.array([1, 1, -1.0]); return FT.coule(lambda P: f(P * S), np.array([lo[0], lo[1], -hi[2]]), np.array([hi[0], hi[1], -lo[2]]), "MVOLET_CORPS_" + k, tri, NOIR, M=M @ np.diag([1, 1, -1, 1.0]), pas=.045)
    return FT.coule(f, lo, hi, "MVOLET_CORPS_" + k, tri, NOIR, M=M, pas=.045)''')
# allegements
r("N = [(zf, D), (zf + s * g, m), (zf + s * conge, P), (ze - s * .7, P), (ze, E)]", "N = [(zf, D), (zf + s * conge * .8, P), (ze - s * .7, P), (ze, E)]")
r("NT = dict(oreille=14, allege=36, moyen=18, petit=10, support=10, palier=28, bague=10, boulon=14)", "NT = dict(oreille=12, allege=30, moyen=14, petit=8, support=6, palier=20, bague=8, boulon=12)")
r('p = p + rev([(e + h - .8, 0), (e + h - .8, r), (e + h + tige_ - .7, r), (e + h + tige_, r * .75), (e + h + tige_, 0)], 10, fin)', 'p = p + rev([(e + h - .5, 0), (e + h - .5, r), (e + h + tige_ - .5, r), (e + h + tige_, r * .7), (e + h + tige_, 0)], 8, fin)')
r("(1.0, rondelle), (1.0, 0)], 14, fin); e = .8", "(1.0, rondelle), (1.0, 0)], 12, fin); e = .8")
r('p = p + rev([(e + hb - .5, 0), (e + hb - .5, r), (e + h + .6, r), (e + h + 1.5, r * .72), (e + h + 1.5, 0)], 12, fin)', 'p = p + rev([(e + hb - .5, 0), (e + hb - .5, r), (e + h + .7, r), (e + h + 1.5, r * .72), (e + h + 1.5, 0)], 9, fin)')
r('tige(-ro * 1.12 * K, ro * 1.12 * K, .85 * K, 6, "inox", .01)', 'tige(-ro * 1.12 * K, ro * 1.12 * K, .85 * K, 5, "inox", .01)')
r('def galet(k, n=26):', 'def galet(k, n=22):')
r('p = rev([(-a, 6.1), (-a, r - .6), (-a + .6, r), (-b - .6, r), (-b, r - .6), (-b, 12.6), (-b + .8, V.RG), (b - .8, V.RG), (b, 12.6), (b, r - .6), (b + .6, r), (a - .6, r), (a, r - .6), (a, 6.1)], n, "rail_nu", ferme=True, fins=["acier_usine"] * 5 + ["rail_nu"] * 3 + ["acier_usine"] * 6)', 'p = rev([(-a, 6.1), (-a, r - .7), (-a + .7, r), (-b, r - .3), (-b, 12.6), (-b + .8, V.RG), (b - .8, V.RG), (b, 12.6), (b, r - .3), (a - .7, r), (a, r - .7), (a, 6.1)], n, "rail_nu", ferme=True, fins=["acier_usine"] * 4 + ["rail_nu"] * 3 + ["acier_usine"] * 5)')
r('1.9), (a + .22, 1.7), (a + .22, 0)], 8, "vis_noire")', '1.9), (a + .22, 1.7), (a + .22, 0)], 6, "vis_noire")'); r('c, r, a = ("C", 21.0, 9.6)', 'c, r, a = ("C", 18.5, 9.6)')
r('p = rev([(0, 6.0), (0, 9.8), (.8, 10.6), (22, 10.6), (22, 0)], n, CR).T(S @ tra(0, 0, 0)) if False else rev([(0, 0), (0, 9.8), (.8, 10.6), (23, 10.6), (23, 0)], n, CR).T(S)', 'p = rev([(0, 0), (0, 9.8), (.8, 10.6), (23, 10.6), (23, 0)], n, CR).T(S)'); r("def _joint(z, sens, boulon=True, n=14):", "def _joint(z, sens, boulon=True, n=13):")
r('(20, 12.6), (24, 16.6), (27.5, 17.4), (30, 15.6), (33, 16.8), (35.5, 15.0), (38.5, 15.6), (41, 13.6), (46, 12.2), (50, 11.6), (50, 0)', '(20, 12.4), (25.5, 17.4), (29.5, 15.2), (33, 16.6), (36.5, 14.2), (40, 14.6), (43.5, 12.0), (50, 11.6), (50, 0)')
r('.T(np.diag([1, 1, s, 1.0]) @ tra(0, 0, 0) if s > 0 and False else _z(z, s))', '.T(_z(z, s))'); r('.T(FO.repere((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ np.diag([1, -1, 1, 1.0]) if False else _yz())', '.T(_yz())')
r('C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 30); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 30)', 'C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 22); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 22)')
r('filet(r, .95 if k == "I" else .72, G.PAS_VIS[k], x0, x1, 12 if k == "I" else 10,', 'filet(r, .95 if k == "I" else .72, G.PAS_VIS[k], x0, x1, 10 if k == "I" else 8,')
r('[(rond(0, 0, 16.4, 20), None), (rond(6, 30 * f + 2, 5.0, 12), None)]', '[(rond(0, 0, 16.4, 16), None), (rond(6, 30 * f + 2, 5.0, 8), None)]'); r('(-26, hb(-26) - 13, 9), (av + 14, hb(av) - 13, 9)], 30)', '(-26, hb(-26) - 13, 9), (av + 14, hb(av) - 13, 9)], 46)'); r('hexa(9.5, 4.6, 0, "visserie", 6.4)', 'hexa(9.5, 4.6, 0, "visserie", 0)')
# liste
r('''    # ---- verins et transmission
''', '''    add(pond(palier_e(), "MVOLET_PALIER_AILERON"), "PALIER_AILERON", "AILE", "Roulement intérieur de l'aileron dans le rail extérieur, plaquette à trois vis", "[M] bague 30/19/9,5 mm, vis sur un rayon de 31 mm [E]", (6, -10, 0))
    add(pond(chapes(), "MVOLET_CHAPES"), "CHAPES", "AILE", "Ferrures en U des rails sur le longeron arrière", "[O] fig. 7.2.5, [E] formes", (0, -4, 4)); add(pond(chape_c(), "MVOLET_CHAPE_C"), "CHAPE_C", "VOLET", "Chape centrale du volet et axe de son galet", "[C] pièce 2148592 : semelle 95 x 88, joues de 5 mm", (0, -6, -4))
    add(pond(attaches_c(), "MVOLET_ATTACHES_C"), "ATTACHES_C", "AILE", "Attaches du rail central, pastille de levage et cornières du carénage", "[C] photos 2066681 et 2066684, [E] pied", (0, -5, 2)); add(pond(lanieres(), "MVOLET_LANIERES"), "LANIERES", "AILE", "Lanières métalliques et rondelles de caoutchouc sous la peau fixe", "[C] photo 2066684", (0, -3, 0), niv=1)
    # ---- verins et transmission
''')
r('''densite=.25, cote="g")
    return L''', '''densite=.25, cote="g")
    # ---- carenages
    for k, n in (("I", "intérieur"), ("C", "central"), ("E", "extérieur")):
        add(pond(carenage(k, "fixe"), "MVOLET_CARENAGE_FIXE_" + k, 50), "CARENAGE_FIXE_" + k, "AILE", "Carénage %s de rail de volet, moitié avant fixée sous l'aile" % n, "[M] profils de F-HAHF, N700EL, N883CA, [C] pièces de N101NX", (0, -22, 0), atlas="Y"); add(pond(carenage(k, "mobile"), "MVOLET_CARENAGE_MOBILE_" + k, 50), "CARENAGE_MOBILE_" + k, "VOLET", "Carénage %s de rail de volet, moitié arrière portée par le volet" % n, "[M] profils de F-HAHF, N700EL, N883CA", (0, -22, -10), atlas="Y")
    return L''')
open(f, "w", encoding="utf-8", newline="\n").write(t)
m = W + "aile/mouv_aile_mecavolet.py"; t = open(m, encoding="utf-8").read()
r('R_C = 266.0                                                                         # rayon du rail central : 260 dans les cotes communes, « interpole, jamais mesure » ; a 260 le bout du rail percerait le carenage mobile', 'R_C = 272.0                                                                         # rayon du rail central [E] : 260 dans les cotes communes, « interpole, jamais mesure » ; a 260 le bout du rail percerait le carenage mobile')
r('252.3', '251.4'); r('arc(289, -11.8, -1.6, 3.4) + [(3, 294.2, 2.4)', 'arc(290, -11.8, -1.6, 3.4) + [(3, 294.6, 2.4)')
r('contour=coins([(-250, 281, 6), (-196, 246.5, 60), (-104, 230.5, 60), (0, 222.4, 60), (96, 214.4, 40), (*sh(R_C, 31.4 + 4.6), 0)][:5] + [(118, 212.2, 20)] + [tuple(np.array(sh(R_C, 31.4)) + 19.5 * np.array([math.cos(q * RAD), math.sin(q * RAD)])) for q in (-86, -62, -38, -14, 10, 34)]\n                  + arc(R_C + 22.0, 34.2, -14.0, 3.4)', 'contour=coins([(-250, 281, 6), (-196, 246.5, 60), (-104, 231.5, 60), (0, 224.4, 60), (90, 219.6, 40)] + [tuple(np.array(sh(R_C, 31.4)) + 18.5 * np.array([math.cos(q * RAD), math.sin(q * RAD)])) for q in (-100, -74, -48, -22, 6, 32, 58.6)]\n                  + arc(R_C + 18.5, 28.4, -13.6, 3.4)')
r('(-88, 285, 12), (-104, 293.5, 5)', '(-88, 286, 12), (-104, 293.5, 5)')
open(m, "w", encoding="utf-8", newline="\n").write(t)
