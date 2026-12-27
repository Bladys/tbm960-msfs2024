import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_peau.py", [
# 1. panneau du logement : deux echancrures ouvertes sous les ferrures du spoiler, plus de poche
("""FERRURES_SP = ((158.0, 160.9, 0.0), (184.97, 187.53, 1.12))      # (x, x, poche) sous les ferrures du spoiler (module gauchissement) : encoche ouverte pour la bielle de commande, poche de 27 mm sous la charniere simple
""",
 """FERRURES_SP = ((157.45, 160.35, 1.55), (185.50, 187.05, .66))      # (x, x, recul) : echancrures du bord avant du panneau sous les ferrures du spoiler (module gauchissement), derriere le bord avant de l'ouverture ; la bielle de commande passe dans la premiere, les griffes de la charniere simple dans la seconde
"""),
("""def poche(t, g): t, g = np.asarray(t, float), np.asarray(g, float); return np.interp(g, [.90, 1.10, 1.16, 1.30], [0, .045, .045, 1]) * sum(h * np.clip(np.minimum(t - a, b - t) / .10, 0, 1) for a, b, h in T_SP)
""",
 """def recul(t): t = np.asarray(t, float); return sum(h * (np.minimum(t - a, b - t) > .01) for a, b, h in T_SP)      # 0 hors des echancrures
"""),
("""def profondeur(x, g, A, t=None):""", """def profondeur(x, g, A):"""),
("""return sans + A * (avec - sans) + (0 if t is None else poche(np.broadcast_to(t, x.shape), g))""", """return sans + A * (avec - sans)"""),
("""G.SPOILER_AV(x) + np.where((np.full(x.shape, -99.0) if t is None else np.minimum(t - T_SP[0][0], T_SP[0][1] - t)) > .01, -1.55, .35));""",
 """G.SPOILER_AV(x) + (.35 if t is None else np.where(recul(t) > 0, -recul(t), .35)));"""),
("""D = profondeur(x, g, A, t[:, None]);""", """D = profondeur(x, g, A);"""),
("""for (a, b, h), e in zip(T_SP, (.02, .10)) for v in (a, a + e, b - e, b)])""", """for a, b, h in T_SP for v in (a, a + .02, b - .02, b)])"""),
("""ep = np.full(D.shape, .079); ep[np.ix_((t > T_SP[1][0] + .05) & (t < T_SP[1][1] - .05), range(NC - 3, NC))] = .02; K[..., 1]""", """ep = np.full(D.shape, .079); K[..., 1]"""),
# 2. levre avant du logement du spoiler : franche a l'encoche, bordee d'un fond noir ; fente de 27 mm devant les griffes
("""    \"\"\"bord avant du logement du spoiler, roule vers le bas, avec ses petits trous ovales ; l'encoche de la ferrure est franche\"\"\"
""",
 """    \"\"\"bord avant du logement du spoiler, roule vers le bas, avec ses petits trous ovales. Il s'interrompt a l'encoche de la ferrure commandee, coupee franche [M] N101NX : sous son bord avant et son bord exterieur, une rigole noire fait le trait en L [M] DGA 1372, N694PB ; et devant les griffes de la charniere simple, fente de 27 mm [M] 910, 930\"\"\"
"""),
("""    for a, b, av in ((x0 + .01, g - .01, 0), (g + .01, d - .01, float(G.ENCOCHE_SPOILER["avant"])), (d + .01, G.X_SPOILER_APPUI - .60, 0), (G.X_SPOILER_APPUI + .90, x1 - .01, 0)): X = lin(a, b, max(2, int((b - a) / 7) + 2)); A = G.SPOILER_AV(X) + av + r; q.append(boucle(np.stack([PEAU.point(uv(X, A - e - .004, "h"), z - .003) for e, z in pr], 1), BLANC))
""",
 """    for a, b in ((x0 + .01, g - .01), (d + .01, G.X_SPOILER_APPUI - .46), (G.X_SPOILER_APPUI + .60, x1 - .01)): X = lin(a, b, max(2, int((b - a) / 7) + 2)); A = G.SPOILER_AV(X) + r; q.append(boucle(np.stack([PEAU.point(uv(X, A - e - .004, "h"), z - .003) for e, z in pr], 1), BLANC))
    av = float(G.ENCOCHE_SPOILER["avant"]) + r; rigole = lambda L, vers: nappe(np.array([PEAU.point(uv([p[0] for p in l], [p[1] for p in l], "h"), np.array([-.05, -.14, -.14])) for l in L]), "fond_vis", 960, vers=vers)
    X = lin(g, d, 3); q.append(rigole([[(x, a), (x, a), (x, a - .26)] for x, a in zip(X, G.SPOILER_AV(X) + av + .003)], (0, 1, -1))); q.append(rigole([[(d + .003, a), (d + .003, a), (d - .125, a)] for a in float(G.SPOILER_AV(d)) + np.array([av, .4, -.06])], (-1, 1, 0)))
"""),
])
