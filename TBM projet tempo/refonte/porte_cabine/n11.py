# -*- coding: utf-8 -*-
"""Contre-examen de 5 h 45 : bande grise large et striee au bord de la porte, chant adapte, vis au milieu du mur ; pan arriere bas complet derriere le dernier crochet."""
import os, sys, tempfile
f = sys.argv[1]; t = open(f, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in t[:4000] else "\n"; t = t.replace("\r\n", "\n")
def rempl(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:140]); t = t.replace(a, b)

# ---- 1. bande grise
i = t.index("R_JOINT, E_JT, D_JT = "); k = t.index("# ------------------------------------------------------------------ 2. l'encadrement fixe")
t = t[:i] + '''L_JOINT, H_JOINT, R_JOINT = .335, .195, .16                    # bande tubulaire de la porte : 17 mm de large sous le filet clair, 4,5 mm de relief, bords ronds, dessus a peine bombe [M] F-HAHF et N960DH porte ouverte, l'ecart des crochets pour regle


def _coupe_joint():
    """section de la bande (en travers, relief), du dedans vers la peau, et place de chaque segment sur la bande commune, en mm depuis son milieu : fines nervures en long, et au milieu deux rangs de trous fins, discrets."""
    b, r = L_JOINT - R_JOINT, R_JOINT; p = lambda t: (r * math.cos(math.radians(t)), .02 + r * math.sin(math.radians(t))); x = .0886
    return [(u - b, h) for u, h in map(p, (155, 122, 90))] + [(-x, H_JOINT), (x, H_JOINT)] + [(b + u, h) for u, h in map(p, (90, 45, 0))], [(19.6, 18.2), (18.2, 16.8), (16.8, 18.2), (-.95, 3.55), (18.2, 16.8), (16.8, 18.9), (18.9, 20.9)]


def _pose_joint(s):
    """repere de la bande le long du bord : ecart et hauteur de son milieu, penchee de 8 degres vers le dedans d'ou on la regarde, de 25 en bas pour ne pas cacher les crochets ; rend aussi la fonction (en travers, relief) -> (e, d)."""
    t = np.radians(8 + 17 * _sur(f_ba, s)); c, n = np.cos(t), np.sin(t); E = -.064 - np.max([x * n + h * c for x, h in _coupe_joint()[0]], 0) + _sur(_recul(), s); D = -.136 - L_JOINT * c + .02 * n; return t, E, D, lambda x, h: (E + x * n + h * c, D + x * c - h * n)


def joint_porte():
    """bande gris moyen tout le tour de la porte, striee en long, contre laquelle appuient les levres du cadre."""
    s = L[:-1]; t, E, D, _ = _pose_joint(s); M_ = bord(s, E, D); S_, v = _coupe_joint()
    if (M_[1, :3, 3] - M_[0, :3, 3]) @ M_[0, :3, 0] < 0: S_, v = [(-x, h) for x, h in S_[::-1]], [(b, a) for a, b in v[::-1]]      # le contour tourne dans l'autre sens : le dedans reste du bon cote
    p = RB.ruban(M_[:, :3, 3], np.cos(t)[:, None] * M_[:, :3, 2] - np.sin(t)[:, None] * M_[:, :3, 1], "joint_perfore", section=S_, ferme=True); b = RB.B["joint_perfore"]; g = lambda y: b["v0"] + (b["v1"] - b["v0"]) * (.5 + y / b["haut_mm"]); m = len(v)
    for i, u in enumerate(p.uv): c, d = (g(y) for y in v[i % m]); p.uv[i] = [(u[0][0], c), (u[1][0], c), (u[2][0], d), (u[3][0], d)]
    return p


def chant():
    """chant noir : fond de la bande grise, petite levre arrondie qui la retient, plage etroite, puis mur ou se logent les verins ; en bas la levre redescend sur la plage des crochets. Memes abscisses que la bande : leur ligne commune est reguliere."""
    s = L[:-1]; f = lambda v: _sur(v, s); t, E, D, q = _pose_joint(s); l = [q(x, h) for x, h in ((-.321, .104), (-.340, .129), (-.392, .136), (-.437, .102))]; dp = l[-1][1]; m = f(E_MUR); w = np.minimum(m, l[-1][0] - .05); d = np.minimum(f(D_MUR), -.70); o = np.minimum(f(E_DOS), w - .12); r = f(_recul())
    return lisse(moul(section((o, d), (o, -.50), (-.36 + r, -.46), *l, (w, dp), (w, d + .05 * np.tanh((dp - d) / .1)), (w - .05, d), n=len(s)), "peinture_noire"), 50)


''' + t[k:]
rempl('lieu(-203.0, "ha"), 3.9), -1.02)', 'lieu(-203.0, "ha"), 3.9), -1.34)'); rempl("12.6, 16.3)]), -.95))", "12.6, 16.3)]), -1.30))")      # vis du chant : au milieu du mur noir, comme sur N960DH
rempl("((-5.7, -1.35), (-12.0, -.98), (-12.9, -.98))", "((-5.7, -1.35), (-12.0, -1.10), (-12.9, -1.10))")

# ---- 2. pan arriere bas : la jupe continue a plat contre la bande noire jusqu'au mur du chant arriere
rempl("_XB = [16.50, 16.90, 17.20, 17.60,", "_XB = [18.23, 17.93, 17.71, 17.60,")
i = t.index("def _bout_bande(u):"); j = t.index("def champ_poutre(P):")
t = t[:i] + '''def _bout_bande(u):
    """station du bout arriere de la bande noire et du pan qui la couvre : au ras du mur du chant arriere, a peine de biais [M] F-HAHF, N960DH."""
    return .16 * rampe(u, .45, 3.2) - 238.04


''' + t[j:]
rempl('ub = u_bande(bx, np.full(len(a), Y_BAS), a) - .75 * rampe(-a, 234.8, 236.4)', 'ub = np.where(a > -232.8, u_bande(bx, np.full(len(a), Y_BAS), a), np.interp(a, [-236.6, -235.0, -232.8], [.66, .75, .875]))')
rempl('''bb = _smax(_bout_bande(u) + .03 - a, w + .05, u - 2.86, r=.10); q = np.where(a < -235.3, B._u2(q, np.maximum(bb, d + 1.30), .75), q)
''', '''pan = np.maximum(_smax(_smax(face, jupe, r=.30), u - 3.30, ub - u, _bout_bande(u) - .05 - a, r=.12), a + 233.4); q = np.where(a < -232.6, B._u2(q, pan, .28), q)      # derriere le dernier crochet, un pan plat de 12 cm sur 7 file jusqu'au mur du chant [M] F-HAHF, N960DH
''')
rempl("a - _bout_bande(u) - .22))\n", "a + 240.0))\n")
rempl('"PC_GARNI_BAS", 5050,', '"PC_GARNI_BAS", 4900,')
rempl('"Joint tubulaire de la porte, gris et finement percé, contre lequel appuient les lèvres du cadre"', '"Bande grise du bord de la porte, striée en long et finement percée, contre laquelle appuient les lèvres du cadre"')
compile(t, f, "exec"); h, q = tempfile.mkstemp(dir=os.path.dirname(f)); os.close(h); open(q, "w", encoding="utf-8", newline="").write(t.replace("\n", nl)); os.replace(q, f); print("fait")
