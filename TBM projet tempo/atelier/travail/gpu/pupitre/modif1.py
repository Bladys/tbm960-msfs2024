import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
# vis plus legeres
rem('''return rv([(-.7, r), (.35 * h, r), (.85 * h, .74 * r), (h, .44 * r), (.38 * h, .38 * r), (.38 * h, 0)], n, fin, fins=[fin] * 3 + ["fond_vis"] * 2, seuil=50)''',
    '''return rv([(-.7, r), (.42 * h, r), (h, .52 * r), (.42 * h, .42 * r), (.42 * h, 0)], n, fin, fins=[fin] * 2 + ["fond_vis"] * 2, seuil=50)''')
# face arriere plane
rem('''AR = Pliage([(s, R(h)) for s, h in (G.COQUE[5], G.COQUE[4], G.COQUE[3])], -1)\n''', '''AR = T.CartePlane(MV.P(G.LONGUEUR - RT, 0, 0), (-1, 0, 0), (0, 1, 0))                # panneau arrière : u = -lat, v = hauteur vraie\n''')
# bord haut de la poche
rem('''_P = G.POCHE; PO_BAS, PO_HAUT = R(_P["bas"]), R(_P["haut"]); PO_FOND = _P["lat"] - 12.0      # fond un peu plus étroit : parois en dépouille [E]
H_HAUT = 1566.0                                                                   # la façade monte derrière le biseau clair du toit [E]''',
'''PLI_BLANC = 24.5                                                                  # le pli blanc du toit recouvre le haut du pan sur cette hauteur (module caisse)
_P = G.POCHE; PO_BAS, PO_HAUT = R(_P["bas"]), min(R(_P["haut"]), R(G.H_TOIT) - PLI_BLANC - 24.0); PO_FOND = _P["lat"] - 12.0      # bord haut un peu abaissé pour garder la bande noire que montrent les planches A et B ; fond plus étroit : parois en dépouille [E]
H_HAUT = 1566.0                                                                   # la façade monte derrière le pli blanc du toit [E]''')
rem('''def fond_poche(e, d):
    """bord du fond, dans le plan des commandes ; mêmes points que rive"""''', '''def fond_poche(e, d, bas=0.0, haut=0.0):
    """bord du fond, dans le plan des commandes ; mêmes points que rive ; bas, haut : reculs supplémentaires de ces deux bords"""''')
rem('''return pum(cadre(-q, q, -e, L + e, max(10 + e, 1.5), np.interp(((v0 + vc) / 2, vc, (vc + v1) / 2), (v0, vc, v1), (0, tc, L))), d)''',
    '''return pum(cadre(-q, q, -e + bas, L + e - haut, max(10 + e, 1.5), np.interp(((v0 + vc) / 2, vc, (vc + v1) / 2), (v0, vc, v1), (0, tc, L))), d)''')
rem('''fond_poche(0, -3.5), fond_poche(-14, -3.5), fond_poche(-14, -5.5), fond_poche(2, -5.5)''', '''fond_poche(0, -3.5), fond_poche(-14, -3.5, haut=18), fond_poche(-14, -5.5, haut=18), fond_poche(2, -5.5)''')
rem('''(s * 291 * K, (AV.v(R(1541)) - 14) * K)''', '''(s * 299 * K, (AV.v(R(G.H_TOIT) - PLI_BLANC) - 14) * K)''')
# touches
rem('''c = bl(rc(30, 30, 4.5, pas=30), -.6, 4.6, 1.1, "alu_brut", trous=[rc(24.4, 24.4, 2.4, pas=45)])''', '''c = bl(rc(30, 30, 4.5, pas=45), -.6, 4.6, 1.1, "alu_brut", trous=[rc(24.4, 24.4, 2.4, pas=45)])''')
rem('''; r = rv([(5.8, 8.6), (7.6, 8.6), (8.6, 7.4), (9.0, 4.5), (9.1, 0)], 16, "gpu_rouge", seuil=60); p = Piece()''', '''; p = Piece()''')
# soudures du pied
rem('''loft([b(-.7, 4.6), b(2.2, 3.4), b(4.4, 1.2), b(5.0, -.4), b(-.7, -.4)], "gpu_arceau", boucle=True)''', '''loft([b(-.7, 4.6), b(2.6, 3.2), b(4.8, -.4), b(-.7, -.4)], "gpu_arceau", boucle=True)''')
# grille et panneau arriere
a = t.index("Y_AR = R(H_HAUT); _G"); b = t.index("_l = G.LOQUET_AR"); t = t[:a] + '''_G = G.GRILLE_AR; Y_CASSE = R(G.COQUE[4][1]); Y_AR = Y_CASSE + 8.0                # au-dessus de la cassure arrière, la caisse est blanche (planches A et C) : le panneau noir et la grille s'arrêtent dessous
GR = dict(u=_G["lat"], y0=R(_G["h"][0]), y1=min(R(_G["h"][1]), Y_CASSE - 20.0)); GI = dict(u=GR["u"] - 31.0, y0=GR["y0"] + 18, y1=GR["y1"] - 9)      # cadre de la grille, et jour entre les montants [E]
''' + t[b:]
a = t.index("def dos():"); b = t.index("def grille_poignee():"); t = t[:a] + '''def dos():
    b = G.FACE_AR["lat"] + 10; r = lambda lat, y, l, h, q: cadre(-lat - l / 2 + 1, -lat + l / 2 - 1, y - h / 2 + 1, y + h / 2 - 1, q - 1)
    trous = [r(0, (GR["y0"] + GR["y1"]) / 2, 2 * GR["u"], GR["y1"] - GR["y0"], 14), r(LOQ["lat"], LOQ["y"], LOQ["l"], LOQ["h"], 10), r(0, NICHE["y"], NICHE["l"], NICHE["h"], 12)]
    return T.tole("PUPITRE_ARRIERE", AR, np.array([(-b, G.FACE_AV["bas"]), (b, G.FACE_AV["bas"]), (b, Y_AR), (-b, Y_AR)]) * K, [t * K for t in trous], -2 * K, 0.0, biseau=.8 * K, fin=NOIR, fin_dos=SOMBRE, fin_chant=NOIR)


Z_LAMES = -7.0                                                                    # lèvre des lames, en retrait de la face du panneau


def grille_cadre():
    M = ar(0, 0); r = lambda e, z: dans(M, cadre(-GR["u"] - e, GR["u"] + e, GR["y0"] - e, GR["y1"] + e, 14 + e), z); i = lambda e, z: dans(M, cadre(-GI["u"] - e, GI["u"] + e, GI["y0"] - e, GI["y1"] + e, 3.5), z)
    return loft([r(0, -.6), r(0, .9), r(-1.1, 2.0), r(-3.4, 2.0), r(-4.6, .8), r(-5.2, -3.4), i(1.2, -3.4), i(0, -4.6), i(0, Z_LAMES - 30), i(2, Z_LAMES - 30), i(2, -5.6), r(-2.4, -5.6), r(-2.4, -.6)], NOIR, boucle=True)


def grille_lames():
    """lames inclinées à lèvre basse arrondie, et barre centrale derrière elles"""
    n = _G["lames"]; y0, y1 = GI["y0"], GI["y1"]; pas = (y1 - y0) / n; C = [(0, 0), (0, 3.2), (-.7, 4.5), (-2.0, 5.3), (-22, 16.6), (-22.7, 15.2), (-2.6, 3.4), (-2.6, 0)]; p = Piece(); M = ar(0, 0); u = GI["u"] + 1.0
    for i in range(n): p = p + loft([(np.array([(x, y0 + pas * i + 1.5 + b, Z_LAMES + a) for a, b in C]) * K @ M[:3, :3].T + M[:3, 3]) / K for x in (-u, u)], "gpu_grille")
    return p + bo((-5, 5), (y0 - 1, y1 + 1), (Z_LAMES - 28.6, Z_LAMES - 23.4), "gpu_grille").T(M)


''' + t[b:]
rem('''y = (R(1205) + R(1257)) / 2; M = ar(0, y, Z_LAMES)''', '''y = GR["y0"] + (GR["y1"] - GR["y0"]) * (1231.0 - _G["h"][0]) / (_G["h"][1] - _G["h"][0]); M = ar(0, y, Z_LAMES)''')
rem('''pose(v, B @ dep(0, 0, -4.6), [(s, y) for s in (-190, 0, 190)]) + somme([v.T(repere(AR.point([(s * (GR["u"] - 13) * K, (GR["v1"] - 12) * K)], -4.6 * K)[0], AR.n[1], (-1, 0, 0))) for s in (-1, 1)])''',
    '''pose(v, B @ dep(0, 0, -3.4), [(s, GR["y0"] + 11) for s in (-190, 0, 190)] + [(s * (GR["u"] - 18), GR["y1"] - 18) for s in (-1, 1)])''')
rem('''y = R(_G["h"][0]) + 11; B = ar(0, 0)''', '''B = ar(0, 0)''')
rem('''"Cadre de la grille arrière, plié avec le panneau"''', '''"Cadre de la grille arrière"''')
rem('''], 40, fins=[PLAST] * 3 + ["gpu_rouge"] * 3 + [PLAST] * 5, seuil=30)''', '''], 36, fins=[PLAST] * 3 + ["gpu_rouge"] * 3 + [PLAST] * 5, seuil=30)''')
open(f, "w", encoding="utf-8").write(t); print("ok")
