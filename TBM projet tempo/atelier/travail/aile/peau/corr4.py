import re
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
# passages sous les deux ferrures du spoiler : encoche ouverte pour la bielle, poche sous la charniere simple
i, j = s.index("FERRURES_SP = ("), s.index("def d_plat(x, g):")
s = s[:i] + '''FERRURES_SP = ((158.0, 160.9, 0.0), (184.97, 187.53, 1.05))      # (x, x, poche) sous les ferrures du spoiler (module gauchissement) : encoche ouverte pour la bielle de commande, poche de 27 mm sous la charniere simple
def t_sp(x): a = float(G.SPOILER_AV(x)) - .5; return float((np.array([x, float(y_haut(x, a)) - 1.3, a]) - G.AXE_I) @ U)
T_SP = [(t_sp(a), t_sp(b), h) for a, b, h in FERRURES_SP]
def poche(t, g): t, g = np.asarray(t, float), np.asarray(g, float); return np.clip((g - .90) / .20, 0, 1) * sum(h * np.clip(np.minimum(t - a, b - t) / .10, 0, 1) for a, b, h in T_SP)
''' + s[j:]
rem('def profondeur(x, g, A):', 'def profondeur(x, g, A, t=None):')
rem('return sans + A * (avec - sans) + poche(x, g)', 'return sans + A * (avec - sans) + (0 if t is None else poche(np.broadcast_to(t, x.shape), g))')
rem('def colonnes(x):', 'def colonnes(x, t=None):')
rem('G.SPOILER_AV(x) + .35); c = a1 - a0;', 'G.SPOILER_AV(x) + np.where((np.full(x.shape, -99.0) if t is None else np.minimum(t - T_SP[0][0], T_SP[0][1] - t)) > .01, -1.05, .35)); c = a1 - a0;')
rem('a, g = colonnes(x[:, NC // 2]); D = profondeur(x, g, A);', 'a, g = colonnes(x[:, NC // 2], t); D = profondeur(x, g, A, t[:, None]);')
rem('X = np.array(sorted(X + [(x + d, 1) for x in FERRURES_SP for d in (-1.95, -1.35, 1.35, 1.95)] + [(195.1, 1), (195.95, 0)])); Z = [X[0]]', 'X = np.array(X + [(195.1, 1), (195.95, 0)]); Z = [X[0]]')
rem('    Z = np.array(Z); return np.r_[T_I + .04, t_x(Z[:, 0]), T_E - .04], np.r_[0, Z[:, 1], 0]', '''    Z = np.array(Z); t, A = np.r_[T_I + .04, t_x(Z[:, 0]), T_E - .04], np.r_[0, Z[:, 1], 0]; q = np.array([v for (a, b, h), e in zip(T_SP, (.02, .10)) for v in (a, a + e, b - e, b)])
    k = np.array([np.abs(q - v).min() > .5 or i in (0, len(t) - 1) for i, v in enumerate(t)]); T_ = np.r_[t[k], q]; o = np.argsort(T_); return T_[o], np.r_[A[k], np.interp(q, t, A)][o]''')
# baie du rail externe : le panneau continue sous le bout du spoiler
rem('for k, t in enumerate((np.r_[t_x(X0 + .16), T_I + .04], np.r_[T_E - .04, T_E + .42,', 'for k, t in ((0, np.r_[t_x(X0 + .16), T_I + .04]), (2, np.r_[T_E - .04, T_E + .62, T_E + .66,')
rem('Q.append(nappe(P, BLANC, 300 * k,', 'Q.append(nappe(P, BLANC, 150 * k,')
# nervures : passage du renvoi du verin exterieur, passage de la bielle interieure un peu plus grand
rem('tr = [ce + .70 * c1]', 'tr = [ce + .84 * c1]')
rem('B[B[:, 0] > ce[0, 0] + .66]]); tr = []', 'B[B[:, 0] > ce[0, 0] + .66]]); tr = [C.plat((np.asarray(G.pivot(G.RAIL_E), float) + [-2.53, 1.276, .062])[None]) + .74 * c1]      # passage du renvoi du verin exterieur (module mecavolet, bride de 28 mm)')
rem('libelle="Bord rabattu du passage de la bielle"', 'libelle="Bord rabattu du passage du renvoi" if vers else "Bord rabattu du passage de la bielle"')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
