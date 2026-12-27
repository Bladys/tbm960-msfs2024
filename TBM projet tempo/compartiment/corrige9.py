"""Corrections du cote droit et du dessous avant du capot : ecopes et tubes d'echappement par cote, ventre avant releve, lames d'entree, vis. A n'executer qu'une fois."""
import os, sys
sys.argv = ["x"]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrige3.py"), encoding="utf-8").read().split("A, B = F(")[0])
PCF = F("src/pieces_capot.py")
# --- ventre avant : vrai bas du capot .5 a .9 in plus haut que le mien sur trois photos ; rien au levre ni a partir de l'ouverture du train
PCF.r('''@lru_cache(None)
def _coupes(s, f=1):''', '''LEVE = _pchip([4.25, 5.8, 7.5, 9.1, 12.5, 17.4, 20.7, 27.3, 32.3, 36.0, 39.0, 40.6, 74.0], [0, .03, .13, .25, .44, .58, .63, .63, .50, .28, .08, 0, 0])      # [M] silhouette basse sur N961PG, N330KT et F-HAHF


def _leve(Q, s):
    """Remonte le dessous du capot avant de LEVE(s), en s'effacant sur les flancs."""
    h = float(LEVE(s))
    if h < 1e-4:
        return Q
    Q = np.array(Q, float); t = np.clip((-12.5 - Q[:, 1]) / (float(K.creux(s)) - 12.5), 0, 1); Q[:, 1] += h * t * t * (3 - 2 * t); return Q


@lru_cache(None)
def _coupes(s, f=1):''')
PCF.r('''    return np.vstack([_sup(s, N_HAUT * f), h[1:]]), b\n''', '''    return np.vstack([_sup(s, N_HAUT * f), h[1:]]), _leve(b, s)\n''')
PCF.r('''    return spline(P, (1, 0), (-1, 0), (3, 4, 5, 5, 6, 6, 7))''', '''    return _leve(spline(P, (1, 0), (-1, 0), (3, 4, 5, 5, 6, 6, 7)), s)''')
# --- ecopes par cote
a = PCF.t.index("_yu = _pchip("); b = PCF.t.index("# ------------------------------------------------------------------ decoupe et tubes d'echappement")
PCF.t = PCF.t[:a] + '''# Celle de droite commence 6,8 in plus en arriere et finit 5,5 in plus en arriere : [M] N961PG et trois images de la video (1158,9 / 1160,2 / 1164,3 s). Nez arrondi : vue de face 1124,2 s.
ECOPE = {1: dict(s=(6.95, 22.35), nez=.45, conduit=(21.9, 28.0), haut=([6.9, 8.4, 10.4, 12, 14.3, 16.4, 18.0, 19.5, 21.0, 22.8], [-6.21, -6.22, -6.14, -6.02, -5.58, -4.95, -4.25, -3.72, -3.46, -3.40]), bas=([6.9, 8.4, 10.4, 13.4, 16.4, 18.0, 19.5, 21.0, 22.8], [-6.88, -7.00, -7.26, -7.75, -8.42, -9.05, -9.92, -10.80, -11.42])),
         -1: dict(s=(13.60, 27.85), nez=.40, conduit=(27.4, 32.0), haut=([13.5, 15.0, 17.0, 19.2, 21.0, 22.8, 24.4, 25.8, 26.8, 28.3], [-6.42, -6.24, -5.98, -5.62, -5.24, -4.74, -4.25, -3.86, -3.64, -3.55]), bas=([13.5, 15.1, 16.95, 18.8, 20.6, 22.4, 23.8, 25.1, 26.5, 28.3], [-7.45, -7.64, -7.91, -8.32, -8.82, -9.50, -10.07, -10.86, -11.30, -11.50]))}
_EC = {c: (_pchip(*d["haut"]), _pchip(*d["bas"])) for c, d in ECOPE.items()}


def bords_ecope(c, s, e=0.0):
    """Hauteurs des deux bords de l'ecope a la station s ; nez arrondi ; e : elargissement (sans arrondi)."""
    d = ECOPE[c]; h, b = (float(f(s)) for f in _EC[c]); t = min(1.0, max(0.0, (s - d["s"][0]) / d["nez"])); k = 1.0 if e else max(.12, math.sqrt(1 - (1 - t) ** 2)); m, l = (h + b) / 2, (h - b) / 2 * k; return m + l + e, m - l - e


def _prof(c, s):
    a, b = ECOPE[c]["s"]; t = np.clip((s - a) / (b - a), 0, 1); return .05 + 2.70 * t ** 1.35


def outil_ecope(c, e=0.0, fin="capot_ext"):
    """Volume retire pour l'ecope ; e : surepaisseur pour la cuvette."""
    (a0, a1), nez = ECOPE[c]["s"], ECOPE[c]["nez"]; ss = list(np.linspace(a0 - e * 1.5, a1 + e, 26)) if e else [a0 + nez * k for k in (0, .04, .14, .32, .60, 1.0)] + list(np.linspace(a0 + nez + .5, a1, 22)); G = []
    for s in ss:
        sc = float(np.clip(s, a0 - .03, a1 + .35)); h, b = bords_ecope(c, sc, e); a, b = abscisse(sc, y=h), abscisse(sc, y=b); G.append([(s, a + (b - a) * j / 8) for j in range(9)])
    return nappe(G, c, -.8, lambda i, j: float(_prof(c, ss[i])) + e + .015, fin)


def _bouche(c, e=0.0):
    """Abscisses curvilignes du haut et du bas de l'entree d'air, au fond de l'ecope."""
    s = ECOPE[c]["s"][1]; h, b = bords_ecope(c, s); return s, abscisse(s, y=h - .35 + e), abscisse(s, y=b + .45 - e)


def outil_conduit(c, e=0.0, fin="interieur_noir"):
    """Entree d'air proprement dite, sous la levre arriere de l'ecope."""
    s0, s1 = ECOPE[c]["conduit"]; G = []; _, a, b = _bouche(c, e)
    for s in np.linspace(s0, s1 + e, 6):
        G.append([(s, a + (b - a) * j / 6) for j in range(7)])
    return nappe(G, c, .55 - e, 2.76 + e, fin)


def lames_ecopes():
    """Lames horizontales minces a l'entree des deux conduits, visibles de face (video, 18:44)."""
    p = Piece()
    for c in (1, -1):
        s0, a, b = _bouche(c); n = 8; z = np.linspace(s0 + .55, min(s0 + 3.0, ECOPE[c]["conduit"][1] - .3), 3)
        for i in range(1, n):
            l = a + (b - a) * i / n; p = p + nappe([[(float(s), l - .03), (float(s), l + .03)] for s in z], c, .60, 2.72, "noir_satin")
    return p


''' + PCF.t[b:]
# --- tubes par cote
PCF.entre("AXE_ECH = [(9.42,", "EP_ECH = .05", '''# Tube droit : [M] ajuste sur N961PG, trois images de la video et la vue officielle de dessus : 20 degres au lieu de 28, un peu plus large et moins haut, sortie 6 cm plus en arriere (+- 3 cm : les sources ne concordent pas mieux).
AXE_ECH = {1: [(9.42, 16.71, -.55), (10.6, 16.1, -.46), (12.5, 15.2, -.22), (14.4, 14.35, -.03), (16.2, 13.95, .03), (18.2, 14.25, .02), (20.0, 15.4, -.03), (21.4, 17.05, -.07), (22.6, 19.2, -.12), (23.75, 21.6, -.19), (25.15, 24.3, -.29), (26.65, 27.4, -.43), (28.0, 30.1, -.58), (29.25, 32.6, -.72)], -1: [(9.42, 16.71, -.55), (10.6, 16.1, -.46), (12.5, 15.2, -.22), (14.2, 14.52, -.01), (15.85, 14.12, .12), (17.42, 14.03, .20), (18.95, 14.32, .22), (20.1, 15.08, .19), (21.0, 16.45, .14), (21.87, 18.6, .07), (22.84, 21.13, -.02), (23.8, 23.76, -.13), (24.76, 26.39, -.27), (25.73, 29.02, -.43), (26.69, 31.65, -.61), (27.9, 35.0, -.80)]}      # (x, s, y)
LARG_ECH, HAUT_ECH, EXPO_ECH = {1: ([0, 1, 7, 11, 20], [4.45, 4.42, 4.0, 3.92, 3.87]), -1: ([0, 1, 7, 11, 20], [4.45, 4.42, 4.08, 4.05, 4.0])}, {1: ([0, 1, 7, 11, 16, 22, 28], [4.45, 4.42, 3.6, 3.36, 3.22, 3.14, 2.92]), -1: ([0, 1, 7, 11, 16, 22, 28], [4.45, 4.42, 3.42, 3.17, 3.04, 2.96, 2.75])}, ([0, 11], [2, 2.10])      # longueur le long de l'axe : demi-largeur, demi-hauteur, exposant
COUPE_ECH = {1: [(29.5, 20.55), (28.6, 20.95), (27.95, 21.32), (27.62, 21.56), (27.1, 21.98), (26.45, 22.61), (25.77, 23.46), (25.14, 24.54), (24.64, 25.83), (24.40, 27.1), (24.38, 28.32), (24.53, 29.40), (24.70, 30.45), (24.25, 30.64), (24.02, 30.72), (23.0, 30.95)], -1: [(29.9, 22.84), (28.3, 23.54), (27.78, 23.88), (27.09, 24.23), (26.4, 24.83), (25.62, 25.7), (24.84, 26.74), (24.23, 27.86), (23.89, 28.73), (23.63, 29.94), (23.54, 31.15), (23.51, 32.36), (23.46, 32.88), (23.06, 33.08), (21.96, 33.28), (20.5, 33.38)]}      # (x, s) : coupe en creux, puis bout tronque
''')
PCF.r("for x, s, y in AXE_ECH])", "for x, s, y in AXE_ECH[c]])")
PCF.r("np.interp(L[i], *LARG_ECH) - e, np.interp(L[i], *HAUT_ECH) - e,", "np.interp(L[i], *LARG_ECH[c]) - e, np.interp(L[i], *HAUT_ECH[c]) - e,")
PCF.r("cut = COUPE_ECH + [(23.0, 40), (44, 40), (44, COUPE_ECH[0][1])]", "K_ = COUPE_ECH[c]; cut = K_ + [(K_[-1][0], 44), (44, 44), (44, K_[0][1])]")
# --- vis avant gauches du joint horizontal
PCF.r('''(("SUP", 2.6, .47), ("SUP", 8.5, .47),''', '''(("SUP", 1.8 if c > 0 else 2.6, .47), ("SUP", 7.6 if c > 0 else 8.3, .47),''')
PCF.ecrit()
CL = F("src/coque_lointaine.py"); CL.r("A = np.array(PC._tube_ech(1, 0));", "A = np.array(PC._tube_ech(c, 0)) * [c, 1, 1];"); CL.r("coupe = np.array(PC.COUPE_ECH);", "coupe = np.array(PC.COUPE_ECH[c]);"); CL.ecrit()
PE = F("src/peindre_moteur.py")
PE.r('''    ca, sa = math.cos(math.radians(26)), math.sin(math.radians(26)); q = np.array(cote("COUPE_ECH")); w_ = q[:, 0] * ca - q[:, 1] * sa; o_ = np.argsort(w_); z_ = q[:, 0] * sa + q[:, 1] * ca
    X = np.maximum(np.interp(ax * ca - s * sa, w_[o_], z_[o_]) - ax * sa - s * ca, 0) / 7.0; ao =''', '''    X = np.zeros_like(ax)
    for c_, g_ in ((1, 26.0), (-1, 20.0)):
        ca, sa = math.cos(math.radians(g_)), math.sin(math.radians(g_)); q = np.array(cote("COUPE_ECH")[c_]); w_ = q[:, 0] * ca - q[:, 1] * sa; o_ = np.argsort(w_); z_ = q[:, 0] * sa + q[:, 1] * ca
        X = np.where(x * c_ > 0, np.maximum(np.interp(ax * ca - s * sa, w_[o_], z_[o_]) - ax * sa - s * ca, 0) / 7.0, X)
    ao =''')
PE.ecrit()
CM = F("src/construire_moteur.py")
i = CM.t.index('''    pose(P.bride_echappement(c), "BRIDE_ECHAPPEMENT_"'''); j = CM.t.index("\n", i) + 1; k = CM.t.rfind("\nfor ", 0, i) + 1
print(repr(CM.t[k:j][:700]))
