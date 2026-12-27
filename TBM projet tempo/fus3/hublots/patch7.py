f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# pieces mobiles de l'issue : solides fermes (controle des collisions, vue eclatee)
change('biseau=.012, bord=(3.4, 4.0), dos=False), v', 'biseau=.012, bord=(3.4, 4.0)), v')
change('fin_dos=CREME, bord=(4.0, 5.0), dos=False)', 'fin_dos=CREME, bord=(4.0, 5.0))')
change('''    c = _ci(.035, 4.0); return coque(bandes(anneau(KI, c, [(-.10, -.60), (-.10, -.30), (.06, -.155), (.29, -.17), (.33, -.60)], "joint_caoutchouc"), 5, (0, 1, 2, 3), len(c)), "ISSUE_JOINT")      # sans son assise, collee au cadre du panneau
''', '''    return anneau(KI, _ci(.035, 4.0), [(-.10, -.60), (-.10, -.30), (.06, -.155), (.29, -.17), (.33, -.60)], "joint_caoutchouc")
''')
change('r = coque(bandes(anneau(KI, k, [(.10, -.99), (.04, -2.65), (-.02, -2.65), (.04, -.99)], CREME, ferme=False), 4, (0, 1), len(k) - 1), "ISSUE_GARNITURE_BORD"); return [o, r]', 'r = anneau(KI, k, [(.10, -.99), (.04, -2.65), (-.02, -2.65), (.04, -.99)], CREME, ferme=False); return [o, r]')
change('''"[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), "D", ouvert=1)''', '''"[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), "D")''')
change('''"[E]", (5, 0, 0), "D", densite=.6, ouvert=1)''', '''"[E]", (5, 0, 0), "D", densite=.6)''')
# encadrement des hublots : dos leger
change('T.serre(c, 1.75, 4.9) + [.5 * MONTE', 'T.serre(c, 2.4, 4.9) + [.5 * MONTE')
change(': 73 points, les memes pour', ': 69 points, les memes pour')
a = t.index('    """encadrement d\'un hublot en nappes sans dos'); b = t.index('    W = T._dehors(C); l = largeur_conge(nom, W); x, z = np.array(CONGE).T')
t = t[:a] + '''    """encadrement d'un hublot en nappes : la levre claire vue de dehors, les gradins derriere la vitre teintee, puis le conge lisse qui va de la vitre a la garniture, a la profondeur fond, avec la normale de la garniture au raccord ; un dos leger ferme la piece, cache derriere la garniture"""
    k, c = F.contour(nom); C = bord_interieur(nom)[1]; v = C[0] - T.serre(c, 2.4, 4.9)[0]; G = []; r = leger(k, c, .08, 6.0, plan=.08); lr = largeur_conge(nom, T._dehors(r)) - .02
    for g, H, fi, sens in ((tour_hublot(nom)[1], CADRE_H[:2], [CREME], 1), (leger(k, c, .045, 5.0, plan=.035), [(-.30, -.54)] + CADRE_H[2:], [GRIS] * 4 + ["gris_boitier"], 1), (r, [(-.10, -.34), (.30, -2.06), (lr, fond + .03)], [CREME] * 2, -1)):
        W = T._dehors(g); m = len(H); e = np.array([np.broadcast_to(q[0], len(g)) for q in H]); d = np.array([q[1] for q in H]); s = np.clip((-.52 - d) / (-.52 - CADRE_H[-1][1]), 0, 1)
        P = k.point((g[None] + s[:, None, None] * v + e[..., None] * W[None]).reshape(-1, 2), np.repeat(d, len(g))).reshape(m, -1, 3); q = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.array([[np.cross(q[i + z], P[i + 1] - P[i]) for z in (0, 1)] for i in range(m - 1)]); N *= sens * np.sign(((P.mean((0, 1)) - P[-2]) * N[-1, 0]).sum())
        G.append(nappe_boucle(P, N, T.longueur(g), 40 * len(G) + np.r_[0, np.cumsum(np.hypot(np.diff(e.mean(1)), np.diff(d)))], fi))
''' + t[b:]
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
