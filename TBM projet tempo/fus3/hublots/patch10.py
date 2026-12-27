f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change('G = []; r = leger(k, c, .18, 9.0, plan=.18); lr = largeur_conge(nom, T._dehors(r)) - .02\n    for g, H, fi, sens in (', 'G = []\n    for g, H, fi in (')
change('(tour_hublot(nom)[1], CADRE_H[:2], [CREME], 1)', '(tour_hublot(nom)[1], CADRE_H[:2], [CREME])')
change('[GRIS] * 4 + ["gris_boitier"], 1), (r, [(.10, -.36), (.42, -2.06), (lr, fond + .20)], [CREME] * 2, -1)):', '[GRIS] * 4 + ["gris_boitier"])):')
change('N *= sens * np.sign(', 'N *= np.sign(')
change('''N *= -np.sign((N[0] * S_).sum()); N[-1] = -S_
    return G + [nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), T.longueur(C), x * float(l.mean()) + 500, [CREME] * (r - 1))]
''', '''N *= -np.sign((N[0] * S_).sum()); N[-1] = -S_
    G.append(nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), T.longueur(C), x * float(l.mean()) + 500, [CREME] * (r - 1)))
    P = np.stack([k.point((C - v - .10 * W)[::3], -.34), k.point((C + (l - .02)[:, None] * W)[::3], fond + .03)]); N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), P[1] - P[0]); N *= np.sign((N[0] * (P[0] - P[0].mean(0))).sum())      # dos, un point sur trois
    return G + [nappe_boucle(P, N[None], T.longueur(C[::3]), np.array([600, 603.0]), ["gris_boitier"])]
''')
change('''    return reunit(nom, [g, (k.point(P) + d0 * N, r.tolist()''', '''    o = reunit(nom, [g, (k.point(P) + d0 * N, r.tolist()''')
change('''.reshape(-1, 2) + [2000, 0], [fin_dos] * len(r))])
''', '''.reshape(-1, 2) + [2000, 0], [fin_dos] * len(r))]); o["ouvert"] = 1; return o      # ses bords ne sont pas soudes a ceux de la face
''')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
