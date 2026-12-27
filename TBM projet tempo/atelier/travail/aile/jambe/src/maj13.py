R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# ---- fut : le ressaut du manchon monte vers le flasque ; grands conges entre l'ame, le flasque et le manchon
r('''def champ_fut():
    manchon = tourne([(0, 0), (0, 2.12), (.12, 2.24), (1.50, 2.24), (1.74, 2.14), (4.20, 2.14), (4.50, 1.985), (8.2, 1.96), (8.2, 0)], AXH)
''','''def _monte(f):
    """le ressaut du manchon ne reste pas a la meme hauteur : devant, il monte rejoindre l'arete du flasque [M] photo Daher b"""
    X, Y = np.array([(0, 0)] + [(d, h - 4.50) for d, h in CRETE[:5]]).T; pas = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    return lambda Q: f(np.column_stack([Q[:, 0], Q[:, 1] - pas((Q[:, 1] - 2.2) / 2) * (1 - pas((Q[:, 1] - 5.3) / 1.8)) * np.interp(Q[:, 2], X, Y), Q[:, 2]])) * .9


def champ_fut():
    manchon = _monte(tourne([(0, 0), (0, 2.12), (.12, 2.24), (1.50, 2.24), (1.74, 2.14), (4.20, 2.14), (4.50, 1.985), (8.2, 1.96), (8.2, 0)], AXH))
''')
r('''    f = union(fut, biais(bras), r=.22)
''','''    f = union(fut, biais(bras), r=.22); ame = biais(inter(bras, plan(P(0, 0, 0), (-1, 0, 0)))); f = union(f, union(fut, ame, r=.55), r=.02)                # conge de l'ame, des deux cotes
    f = union(f, inter(union(fut, biais(bras), r=1.10), plan(P(0, FRONT(0) + .22, 0), (0, 1, -.64)), r=.08), r=.02)      # sous le bras, le flasque s'evase vers le manchon [M] photo Daher b
''')
r('"JAMBE_FUT", 6800','"JAMBE_FUT", 6750'); r('def p_fut(): return forge(champ_fut, (-2.6, 0, -3.6), (3.7, 18.5, 15.6), "JAMBE_FUT", 6750)','def p_fut(): return forge(champ_fut, (-2.6, 0, -3.6), (3.7, 18.5, 15.6), "JAMBE_FUT", 6750, dep=(_monte,))')
# ---- bloc du bas : moins haut, bouchon plus large au-dessus de la vis
r("q = bloc_dore(B0 + P(0, .02, 0), 1.86, 3.06, .34, .30)","q = bloc_dore(B0, 1.86, 3.06, (-.17, .36), .30)")
r("bloc(ovale(.32, .24, 12), -.03, .11, .06, \"caoutchouc_noir\").T(repere(B0 + P(2.36, .36, 0), UY, UX))","bloc(ovale(.40, .27, 12), -.03, .17, .08, \"caoutchouc_noir\").T(repere(B0 + P(2.72, .36, -.02), UY, UX))")
r("c = adouci([(u0, -h2), (u1, -h2), (u1, h2), (u0, h2)], .07, 45);","ha, hb = h2 if isinstance(h2, tuple) else (-h2, h2); c = adouci([(u0, ha), (u1, ha), (u1, hb), (u0, hb)], .07, 45);")
r("rx([(u0 - .10, 0), (u0 - .10, .52), (u0 - .08, .54), (u0 + .03, .54), (u0 + .03, 0)], y, z, 24, \"noir_satin\")","rx([(u0 - .10, 0), (u0 - .10, .50), (u0 - .08, .52), (u0 + .03, .52), (u0 + .03, 0)], y, z, 24, \"noir_satin\")")
# ---- collier P plus court
r('q = bague(A, t, R_FLEX[1], .72, "caoutchouc_noir", 18, .19, .04) + bague(A, t, R_FLEX[1] + .16, .28, "inox", 18, .055)','q = bague(A, t, R_FLEX[1], .56, "caoutchouc_noir", 18, .19, .04) + bague(A, t, R_FLEX[1] + .16, .25, "inox", 18, .055)')
r("(3.24, A[1] - .14), (3.24, A[1] + .14), (3.02, B0[1] + .36), (2.62, B0[1] + .36)]","(3.28, A[1] - .125), (3.28, A[1] + .125), (3.02, B0[1] + .36), (2.62, B0[1] + .36)]")
# ---- triangles
r("(-demi - .010, R * .79), (-demi - .010, R - .03), (-demi + .02, R + .02), (demi - .02, R + .02), (demi + .010, R - .03), (demi + .010, R * .79)]","(-demi - .010, R * .79), (-demi - .010, R + .005), (demi + .010, R + .005), (demi + .010, R * .79)]")
r("for z, a in ((4.2 + 8.2 * k / 32, math.radians(200 + 360 * 2.3 * k / 32)) for k in range(33))]","for z, a in ((4.2 + 8.2 * k / 28, math.radians(200 + 360 * 2.3 * k / 28)) for k in range(29))]")
r("(12.52, RC + .012), (12.52, 1.59), (12.885, 1.59), (12.915, 1.54), (12.915, RC + .06), (12.88, RC + .012)]","(12.52, RC + .012), (12.52, 1.59), (12.885, 1.59), (12.915, 1.54), (12.915, RC + .012)]")
open(F,'w',encoding='utf-8',newline='\n').write(s)
F=R0+'mouv_aile_jambe.py'; s=open(F,encoding='utf-8').read()
r("PINCE, T_PINCE = np.array([3.45, G.COMPAS_B0[1] - G.Y_BAS_FUT + .12, 3.67]), np.array([.08, -.968, -.239])","PINCE, T_PINCE = np.array([3.52, G.COMPAS_B0[1] - G.Y_BAS_FUT + .19, 3.67]), np.array([.04, -.968, -.239])")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
