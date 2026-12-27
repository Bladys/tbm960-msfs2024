# -*- coding: utf-8 -*-
"""Coins de jupe et butees recales sur la photo de face 6prd11 et sur la piece reelle vue de dessous : equerre d'acier vissee sur la corne, dans un repere tourne de 28 degres."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("Y_BORD = K.Y_JUPE + .20                           # bord bas de la jupe : 14,63 sur le 960 de face, 14,2 a 14,45 de cote, 14,5 sur la piece de TBM 700",
  "Y_BORD = K.Y_JUPE + .30                           # bord bas de la jupe : 14,63 sur le 960 de face, 14,33 de cote, 14,5 sur la piece de TBM 700")
r('''def _fut(P):
''', '''def _corne(r, d, s=1):
    """Point (Z, X) d'une corne de butee : r le long du flanc de l'index braque a 28 degres, d = ecart a ce flanc. s = cote."""
    return -.148 + .883 * r - .469 * d, s * (.278 + .469 * r + .883 * d)


def _fut(P):
''')
r('''    td = adouci([(2.60, -1.95), (2.60, -2.20), (1.2, -2.40), (.2, -2.47)] + arr(-1)[1:] + [(-1.9, 0), (0, -.6), (1.6, -1.26), (2.0, -1.47), (2.30, -1.66)], [.06, .16, .5, .5] + [0] * 8 + [0, 0, .1, .1, .1])
    haut = plan((-2.4, 15.32, 2.2), (-.05, 1, .12))
    f = union(f, inter(prisme(td, PXZ, Y_BORD, 16.2, .05), haut, plan((0, 15.0, -1.75), (0, .5, -.87)), r=.17), r=.18)
''', '''    # cornes : flanc interieur et face avant suivent l'index braque a 28 degres (vus de dessous sur la piece reelle), la butee les coiffe
    corne = lambda sg: [(0, sg * .6), (1.5, sg * 1.15), _corne(2.30, .06, sg), _corne(2.55, .12, sg), _corne(2.74, .195, sg)]
    td = adouci([_corne(3.04, .195, -1), _corne(3.04, .675, -1), (1.2, -2.42), (.2, -2.47)] + arr(-1)[1:] + [(-1.9, 0)] + corne(-1), [.03, .14, .5, .5] + [0] * 9 + [0, .1, .1, .15, .1])
    haut = plan((-2.4, 15.22, 2.2), (-.05, 1, .12))
    f = union(f, inter(prisme(td, PXZ, Y_BORD, 16.2, .05), haut, plan((0, 15.0, -1.75), (0, .5, -.87)), r=.20), r=.18)
''')
r('''    tg = adouci([(2.60, 1.95), (2.60, 2.20), (1.5, 2.44), (.6, 2.62), (-.72, 2.60), (-.78, 2.36)] + arr(1)[2:] + [(-1.9, 0), (0, .6), (1.6, 1.26), (2.0, 1.47), (2.30, 1.66)], [.06, .16, .4, .2, .08, .1] + [0] * 7 + [0, 0, .1, .1, .1])
    fg = adouci([(16.95, -.72), (16.95, 1.20), (15.32, 1.32), (15.25, 1.60), (15.22, 3), (13.9, 3),''', '''    tg = adouci([_corne(3.04, .195), _corne(3.04, .675), (1.5, 2.46), (.6, 2.62), (-.72, 2.60), (-.78, 2.36)] + arr(1)[2:] + [(-1.9, 0)] + corne(1), [.03, .14, .4, .2, .08, .1] + [0] * 8 + [0, .1, .1, .15, .1])
    fg = adouci([(16.95, -.72), (16.95, 1.20), (15.24, 1.32), (15.19, 1.60), (15.17, 3), (13.9, 3),''')
r('''    f = union(f, inter(prisme(tg, PXZ, Y_BORD, 17.10, .05), prisme(fg, PYZ, 0, 3.2, .0), r=.07), r=.14)
    return f
''', '''    coin = prisme([(1.97, 15.24), (2.10, 15.19), (2.20, 15.11), (2.28, 14.99), (2.32, 14.84), (2.9, 14.84), (2.9, 15.6), (1.97, 15.6)], I4, 1.42, 3.2, .0)      # epaule arrondie de la corne gauche
    return union(f, moins(inter(prisme(tg, PXZ, Y_BORD, 17.10, .05), prisme(fg, PYZ, 0, 3.2, .0), r=.07), coin, r=.05), r=.14)
''')
r("P_VIS = {s: (s * 2.25, 14.86, 2.215) for s in (1, -1)}", "Y_BUTEE = (14.53, 15.13); R_VIS, D_VIS = 2.86, .655                          # hauteur des butees ; place des vis le long du flanc, et ecart du siege\nP_VIS = {s: (_corne(R_VIS, D_VIS, s)[1], sum(Y_BUTEE) / 2, _corne(R_VIS, D_VIS)[0]) for s in (1, -1)}")
r("        L.append(cylindre(_le_long(P_VIS[s], N_VIS[s], -.03), _le_long(P_VIS[s], N_VIS[s], .6), .27, 0))", "        L.append(cylindre(P_VIS[s], _le_long(P_VIS[s], N_VIS[s], .6), .205, 0))")
i, j = s.index("# ================================================================== 7. butees de braquage"), s.index("# ================================================================== 8. joint et bague de la jupe")
s = s[:i] + '''# ================================================================== 7. butees de braquage
def _butee(s):
    """Equerre d'acier qui coiffe la corne [P] : flanc de contact perce, face avant et son chanfrein peints en rouge."""
    c = adouci([_corne(a, b, s) for a, b in ((2.72, .02), (3.11, .02), (3.172, .082), (3.172, .28), (3.02, .28), (3.02, .225), (2.72, .225))], .012, 95); z, x = _corne(R_VIS, .02, s)
    p = bloc(c, *Y_BUTEE, .015, "acier_nu", bas=.015).T(PXZ); le_long = (np.abs(p.v[:, 0]) - .278) * .469 + (p.v[:, 2] + .148) * .883
    p.m = ["rouge_vif" if min(le_long[i] for i in f) > 3.08 else m for f, m in zip(p.f, p.m)]
    b, t = objet(p.T(K.T2H), "butee"), objet(tige(-.2, .16, .095, 14, "bronze", 0).T(K.T2H @ repere((x, P_VIS[s][1], z), N_VIS[s], UY)), "trou"); booleen(b, [t]); jette(t); nettoie(b); deplie(b); return b


def butees():
    """Les deux equerres et leurs vis a tete basse, noyees dans un lamage du flanc exterieur."""
    p = Piece(); n = "acier_phosphate"
    for s in (1, -1): p = p + (extrusion(cercle(0, 0, .152, 18), -.02, .055, trous=[cercle(0, 0, .082, 6)], fin=n, fin_cote=n) + rond(-.3, .012, .10, 6, n)).T(repere(P_VIS[s], N_VIS[s], UY))
    return reunit("CORPS_BUTEES", _butee(1), _butee(-1), p)


''' + s[j:]
r('return revy([(14.475, 2.165), (14.462, 2.08), (14.53, 2.00), (14.465, 1.90), (14.728, 1.90), (14.728, 2.165)], 42,', 'y = Y_BORD; return revy([(y + .075, 2.21), (y + .062, 2.09), (y + .13, 2.01), (y + .065, 1.91), (y + .328, 1.91), (y + .328, 2.21)], 42,')
r('revy([(14.77, 1.43), (14.77, 1.80), (14.81, 1.835), (15.00, 1.835), (15.00, 1.43)], 40,', 'revy([(14.77, 1.43), (14.77, 1.83), (14.81, 1.862), (15.00, 1.862), (15.00, 1.43)], 40,')
r("cercle(0, 0, 1.865, 40), 14.98, 16.55", "cercle(0, 0, 1.850, 40), 14.98, 16.55")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
