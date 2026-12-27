# -*- coding: utf-8 -*-
"""Vitre teintee glissee sous le bord du conge (bord vu = conge, lisse), levre exterieure fine, gradins caches plus legers, bandes invisibles retirees."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change("(-.17, -1.52), (-.04, -1.64), (.09, -2.175)]      # gradins, de la glace exterieure a la rainure sombre de la vitre teintee", "(-.17, -1.52), (-.04, -1.64), (.02, -2.09)]      # levre et gradins, de la glace exterieure au dos de la vitre teintee")
change("E_CONGE, D_CONGE = .04, D_TEINTE + .03            # depart du conge : rainure de .09 in autour de la vitre teintee (bord a e = -.05)", "E_CONGE, D_CONGE = .03, D_TEINTE - .015           # depart du conge : il recouvre le bord de la vitre teintee (e = .09), le bord vu de la cabine est donc le sien, lisse")
change('''def bord_interieur(nom):
    """(carte, contour) du bord de la vitre teintee,''', '''def tour_hublot(nom):
    """(carte, contour) du bord exterieur d'un hublot : les points du contour commun (corde a moins de .005 in), les memes que ceux du trou de la peau"""
    k, c = F.contour(nom); return k, T.serre(T.propre(T.direct(c)), 3.8, 5.0)


def bord_interieur(nom):
    """(carte, contour) du bord de la vitre teintee,''')
change("(k, leger(k, T.decale(C, -.05), .05, 5.0, plan=.03), D_TEINTE, D_TEINTE + .10,", "(k, leger(k, T.decale(C, .09), .05, 5.0, plan=.035), D_TEINTE, D_TEINTE + .10,")
change('''    """encadrement d'un hublot en deux nappes sans dos (il est cache derriere la garniture) : les gradins derriere la vitre teintee, puis le conge lisse qui va de la rainure a la garniture, a la profondeur fond, avec la normale de la garniture au raccord"""
    k, c = F.contour(nom); C = bord_interieur(nom)[1]; g = leger(k, c, .045, 5.0, plan=.024); W = T._dehors(g); v = C[0] - T.serre(c, 1.75, 4.9)[0]; m = len(CADRE_H); e, d = np.array(CADRE_H).T; s = np.clip((-.52 - d) / (-.52 - CADRE_H[-1][1]), 0, 1)
    P = k.point((g[None] + s[:, None, None] * v + e[:, None, None] * W[None]).reshape(-1, 2), np.repeat(d, len(g))).reshape(m, -1, 3); t = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.array([[np.cross(t[q + z], P[q + 1] - P[q]) for z in (0, 1)] for q in range(m - 1)]); ax = P.mean((0, 1)); N *= np.sign(((ax - P[1]) * N[1, 0]).sum())
    G = [nappe_boucle(P, N, T.longueur(g), np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(d)))], [CREME] + [GRIS] * (m - 3) + ["gris_boitier"])]
''', '''    """encadrement d'un hublot en nappes sans dos (il est cache derriere la garniture) : la levre claire vue de dehors, les gradins derriere la vitre teintee, puis le conge lisse qui va de la vitre a la garniture, a la profondeur fond, avec la normale de la garniture au raccord"""
    k, c = F.contour(nom); C = bord_interieur(nom)[1]; v = C[0] - T.serre(c, 1.75, 4.9)[0]; G = []
    for g, H, fi in ((tour_hublot(nom)[1], CADRE_H[:3], [CREME, GRIS]), (leger(k, c, .045, 5.0, plan=.035), [(-.31, -.90)] + CADRE_H[3:], [GRIS] * 3 + ["gris_boitier"])):
        W = T._dehors(g); m = len(H); e, d = np.array(H).T; s = np.clip((-.52 - d) / (-.52 - CADRE_H[-1][1]), 0, 1)
        P = k.point((g[None] + s[:, None, None] * v + e[:, None, None] * W[None]).reshape(-1, 2), np.repeat(d, len(g))).reshape(m, -1, 3); t = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.array([[np.cross(t[q + z], P[q + 1] - P[q]) for z in (0, 1)] for q in range(m - 1)]); ax = P.mean((0, 1)); N *= np.sign(((ax - P[1]) * N[1, 0]).sum())
        G.append(nappe_boucle(P, N, T.longueur(g), 40 * len(G) + np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(d)))], fi))
''')
change('''    """joint noir d'un hublot, coins lisses (corde a moins de .005 in) ; sans sa face arriere, cachee contre la structure"""
    k, c = F.contour(nom); p = anneau(k, leger(k, c, .005, 3.8), JOINT_H, ["joint_noir", GRIS, "joint_noir"]); g = [i for i in range(len(p.f)) if i % 3 != 2]; p.f, p.uv, p.m = ([L[i] for i in g] for L in (p.f, p.uv, p.m)); return p
''', '''    """joint noir d'un hublot, coins lisses ; sans sa face arriere, cachee contre la structure"""
    k, c = tour_hublot(nom); return bandes(anneau(k, c, JOINT_H, ["joint_noir", GRIS, "joint_noir"]), 3, (0, 1), len(c))


def bandes(p, m, garde, n):
    """anneau de m segments de profil dont on ne garde que les bandes visibles (n : nombre de troncons) : objet ouvert"""
    g = [i for i in range(m * n) if i % m in garde]; p.f, p.uv, p.m = ([L[i] for i in g] for L in (p.f, p.uv, p.m)); return p
''')
# issue
change('return p + cuvette(KI, T.decale(v, .06), .07, -.06, -.40, "plastique_noir")', 'return p + cuvette(KI, T.decale(leger(KI, v, .02, 3.4), .06), .07, -.06, -.40, "plastique_noir")')
change('''    return anneau(KI, _ci(.035, 4.0), [(-.10, -.60), (-.10, -.30), (.06, -.155), (.29, -.17), (.40, -.60)], "joint_caoutchouc")
''', '''    c = _ci(.035, 4.0); return coque(bandes(anneau(KI, c, [(-.10, -.60), (-.10, -.30), (.06, -.155), (.29, -.17), (.40, -.60)], "joint_caoutchouc"), 5, (0, 1, 2, 3), len(c)), "ISSUE_JOINT")      # sans son assise, collee au cadre du panneau
''')
change('k = np.r_[[(ut(A_P + s * 2.74), A_P + s * 2.74)], k, [(ut(A_P - s * 2.74), A_P - s * 2.74)]]; r = anneau(KI, k, [(.10, -.99), (.04, -2.65), (-.02, -2.65), (.04, -.99)], CREME, ferme=False); return [o, r]', 'k = np.r_[[(ut(A_P + s * 2.74), A_P + s * 2.74)], k, [(ut(A_P - s * 2.74), A_P - s * 2.74)]]; r = coque(bandes(anneau(KI, k, [(.10, -.99), (.04, -2.65), (-.02, -2.65), (.04, -.99)], CREME, ferme=False), 4, (0, 1), len(k) - 1), "ISSUE_GARNITURE_BORD"); return [o, r]')
change('biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0))', 'biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0), dos=False)')
change('''"[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), "D")''', '''"[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), "D", ouvert=1)''')
change('''aj(r, "ISSUE_GARNITURE_BORD", "ISSUE", "Bord replié de l'habillage, contre le cadre du panneau", "[E]", (5, 0, 0), "D", densite=.6)''', '''aj(r, "ISSUE_GARNITURE_BORD", "ISSUE", "Bord replié de l'habillage, contre le cadre du panneau", "[E]", (5, 0, 0), "D", densite=.6, ouvert=1)''')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
