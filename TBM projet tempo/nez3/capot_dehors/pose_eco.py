# remplace le bloc des ecopes dans pieces_capot.py
f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/pieces_capot.py"; t=open(f,encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in t else "\n"; t=t.replace("\r\n","\n")
a=t.index("# ------------------------------------------------------------------ ecopes laterales"); b=t.index("# ------------------------------------------------------------------ decoupe et tubes d'echappement")
N='''# ------------------------------------------------------------------ ecopes laterales
# Celle de droite commence 5,7 in plus en arriere et finit 5,3 in plus en arriere : [M] N961PG et trois images de la video (1158,9 / 1160,2 / 1164,3 s).
# [M] Bords vifs releves sur 98wab3 et N330KT (gauche, les deux photos s'accordent a 0,2 in pres) et sur N961PG (droite) : nez coupe de biais, bord haut 0,4 in plus haut et bord bas 0,3 a 0,5 in plus bas qu'avant.
# La levre arriere est enfoncee : la peau s'incurve de 0,6 in vers l'interieur sur 1,4 in de long (F-HAHF, 98wab3 et JU-CO recoupes) ; la rampe continue dessous, sans marche.
ECOPE = {1: dict(s=(7.05, 22.55), fond=24.60, haut=([7.05, 7.8, 9.1, 10.9, 12.8, 14.3, 16.0, 17.1, 18.3, 19.4, 20.4, 21.3, 22.4, 25.0], [-6.40, -6.26, -6.07, -5.75, -5.43, -5.17, -4.76, -4.42, -3.98, -3.63, -3.42, -3.33, -3.28, -3.25]), bas=([7.05, 7.2, 7.4, 7.6, 8.04, 8.75, 10.26, 11.7, 13.8, 15.46, 16.7, 18.0, 19.2, 20.2, 20.84, 21.45, 22.04, 22.8, 23.4, 24.1, 25.0], [-6.50, -6.62, -6.76, -6.89, -7.09, -7.23, -7.49, -7.78, -8.22, -8.55, -8.84, -9.28, -9.88, -10.46, -10.84, -11.10, -11.24, -11.23, -11.15, -11.0, -10.85])),
         -1: dict(s=(12.75, 27.85), fond=29.90, haut=([12.7, 15.6, 17.3, 19.0, 20.1, 21.3, 22.8, 24.4, 25.8, 26.8, 28.3, 30.0], [-6.55, -6.30, -6.08, -5.79, -5.55, -5.26, -4.80, -4.26, -3.86, -3.64, -3.52, -3.50]), bas=([12.7, 13.0, 13.5, 15.1, 16.25, 17.4, 18.54, 19.7, 20.8, 22.0, 23.1, 24.3, 25.1, 26.0, 27.2, 28.3, 29.0, 30.0], [-7.42, -7.56, -7.69, -7.98, -8.21, -8.45, -8.71, -9.02, -9.43, -9.86, -10.33, -10.79, -11.17, -11.46, -11.58, -11.55, -11.45, -11.30]))}
_EC = {c: (_pchip(*d["haut"]), _pchip(*d["bas"])) for c, d in ECOPE.items()}
CREUX_ECO, LG_ECO = .60, 1.45                                                       # levre arriere : enfoncement et longueur de l'incurve
_ARR = ((-.11, -.012), (-.0464, .0113), (-.0137, .042), (0, .085))                  # arete arrondie R 0,09 : (distance au bord, profondeur)


def bords_ecope(c, s, e=0.0):
    """Hauteurs des deux bords de l'ecope a la station s ; e : elargissement."""
    h, b = (float(f(s)) for f in _EC[c]); return h + e, b - e


def _prof(c, s):
    a, b = ECOPE[c]["s"]; return .10 + 2.75 * max(0.0, (s - a) / (b - a)) ** 1.35


def _tapis(c, rangs, e=0.0, marge=0.0):
    """Grille (s, l) et profondeurs d'un creux borde par les deux lignes de l'ecope. rangs : (s, profondeur au milieu) ; aretes arrondies, flancs droits, conges au pied. marge : flancs repousses vers le milieu, sans arete arrondie."""
    G, Z = [], []; th = np.radians([15, 30, 45, 60, 75, 90])
    for s, D in rangs:
        h, b = bords_ecope(c, s); la, lb = abscisse(s, y=h), abscisse(s, y=b); k = min(1.0, max(D, 0) / .2); w = min(.12 + .5 * max(D, 0), .46, .45 * (lb - la)); a = [(x * (.35 + .65 * k), z * k if z > 0 else z) for x, z in _ARR]
        q = a + [(w * (1 - math.cos(u)), a[-1][1] + (D - a[-1][1]) * math.sin(u)) for u in th] if D > 0 else [(x, D) for x in np.linspace(-.11, w, 10)]
        if marge:
            q = [(marge + (w - marge) * i / 5, a[-1][1] + (D - a[-1][1]) * math.sqrt(max(0.0, 1 - (1 - (marge + (w - marge) * i / 5) / w) ** 2))) for i in range(6)]
        m = [la + w + (lb - la - 2 * w) * i / 4 for i in (1, 2, 3)]; G.append([(s, la + x - e) for x, _ in q] + [(s, l) for l in m] + [(s, lb - x + e) for x, _ in q[::-1]]); Z.append([z + e for _, z in q] + [D + e] * 3 + [z + e for _, z in q[::-1]])
    return G, Z


def outil_ecope(c, e=0.0, fin="capot_ext"):
    """Volumes retires pour l'ecope : la rampe, jusqu'a la levre arriere, puis l'incurve de la peau derriere cette levre ; e : surepaisseur pour la cuvette."""
    a, b = ECOPE[c]["s"]; n = 18; ss = [a + x for x in (.06, .16, .30, .50, .75, 1.0, 1.4, 1.9, 2.5)] + list(np.linspace(a + 3.2, b, n)); R = [(a - .11, -.012), (a - .0464, .0113), (a - .0137, .042), (a, .085)] + [(s, _prof(c, s)) for s in ss]
    G, Z = _tapis(c, R, e); p = nappe(G, c, -.8, lambda i, j: Z[i][j], fin); r = [(b - .30, .50), (b - .01, .655), (b + .03, .625), (b + .10, CREUX_ECO)] + [(b + .10 + LG_ECO * u, CREUX_ECO * (1 - u) ** 2) for u in (.14, .28, .42, .56, .70, .83)] + [(b + .10 + LG_ECO, -.012)]
    G2, Z2 = _tapis(c, r, e); return p, nappe(G2, c, -.8, lambda i, j: Z2[i][j], fin)


def outil_conduit(c, e=0.0, fin="interieur_noir"):
    """Suite de la rampe sous la levre arriere : meme plancher, peint, plafond noir au dos de la levre ; e : surepaisseur."""
    b, f = ECOPE[c]["s"][1], ECOPE[c]["fond"]; ss = (b - .30, b - .005, b + .035, b + .11, b + .7, b + 1.4, f + e); y = (.72, .72, .765, .79, .79, .79, .79); G, Z = _tapis(c, [(s, _prof(c, s) - .004) for s in ss], e, .12)
    return nappe(G, c, lambda i, j: y[i] - e, lambda i, j: Z[i][j], fin, fin_bas="capot_ext" if fin == "interieur_noir" else fin)


def lames_ecopes():
    """Fond des deux ecopes : cadre mince dont on voit l'arete claire en L (JU-CO, 98wab3, video 18:41), cloison noire au-dessus, lames minces enfoncees dans la partie basse (video, vue de face 18:44)."""
    p = Piece()
    for c in (1, -1):
        s0, f = ECOPE[c]["s"][1] + .80, ECOPE[c]["fond"] - .05; h, b = bords_ecope(c, s0); L = lambda s, y: abscisse(s, y=y); yh, yb = h - 1.27, b + .50; d1 = _prof(c, s0) - .05; bande = lambda a, z, y, e_, x0, x1, fin: nappe([[(a, L(a, y) - e_), (a, L(a, y) + e_)], [(z, L(z, y) - e_), (z, L(z, y) + e_)]], c, x0, x1, fin)
        for y in (yh, yb):
            p = p + bande(s0 + .05, f, y, .025, .84, d1, "noir_satin")
        p = p + bande(s0, s0 + .05, yh, .034, .84, d1, "alu_brut")                                             # arete claire du haut
        yy = np.linspace(yh, yb, 9); p = p + nappe([[(s, L(s, y)) for y in yy] for s in (s0 + .05, f)], c, d1 - .045, d1, "noir_satin") + nappe([[(s, L(s, y)) for y in yy] for s in (s0, s0 + .05)], c, d1 - .062, d1 + .005, "alu_brut")      # joue interieure et son arete
        mur = lambda s, y0, y1, fin: nappe([[(q, L(q, y)) for y in np.linspace(y0, y1, 4)] for q in (s, s + .05)], c, .84, d1, fin)
        p = p + mur(s0 + .45, h - .10, yh + .03, "interieur_noir") + mur(s0 + .55, yh - .03, yh - 2.45, "noir_satin")      # cloisons : au-dessus du cadre, puis dans le haut du cadre
        for i in range(5):
            y = yh - 2.62 - .75 * i
            if y > yb + .15:
                p = p + bande(s0 + .42, f, y, .022, .84, d1 - .05, "noir_satin")
    return p


'''
t=t[:a]+N+t[b:]
t=t.replace('elargi = [objet(outil_ecope(c, .13, INT), "e", **KW) for c in (1, -1)] + [objet(outil_conduit(c, .10, INT), "f", **KW) for c in (1, -1)]','elargi = [objet(q, "e", **KW) for c in (1, -1) for q in outil_ecope(c, .13, INT)] + [objet(outil_conduit(c, .10, INT), "f", **KW) for c in (1, -1)]')
t=t.replace("booleen(creux[0], elargi[:2]); booleen(creux[2], elargi)","booleen(creux[0], elargi[:4]); booleen(creux[2], elargi)")
t=t.replace('trous += [objet(outil_ecope(c), "ecope", **KW), objet(outil_conduit(c), "conduit", **KW)]','trous += [objet(q, "ecope", **KW) for q in outil_ecope(c)] + [objet(outil_conduit(c), "conduit", **KW)]')
open(f,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
