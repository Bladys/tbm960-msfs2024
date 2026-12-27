# -*- coding: utf-8 -*-
"""3e tour : pli de la poche a hauteur constante, vis, chant mince de la porte basse"""
p = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits/essai_puits.py"; s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
i = s.index("_CHUTE = G.pchip("); j = s.index("def sur_mur(t, r=R_P)", i); s = s[:i] + '''H_PLI = 8.1                                                                           # [M] N850BN, onze points du pli de 184 a 280 degres : 7,9 a 8,3 in au-dessus du bord, donc parallele a la peau d'intrados et non au plafond ; [E] cote nez
_PAN = G.pchip([0, 6.4, 7.5, 8.4, 9.2, 10.0, 10.5], [0, 0, .035, .18, .48, 1.0, 1.4])      # pan arrondi entre le plafond et le pli
_DD = lin(0, 360, 73); _XM, _AM = CX + R_P * np.cos(_DD * RD), CA + R_P * np.sin(_DD * RD); _CHUTE = np.maximum(yh(_XM, _AM) - G.PLAFOND_PUITS - yb(_XM, _AM) - H_PLI, 0)
def _poids(d): return np.interp(d, [0, 43, 62, 281.5, 303.5, 317, 360], [0, 0, 1, 1, .55, 0, 0])      # le pan s'efface vers le passage de la tranchee
def y_fond(x, a):
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); r = np.hypot(x - CX, a - CA); d = np.degrees(np.arctan2(a - CA, x - CX)) % 360
    return yh(x, a) - G.PLAFOND_PUITS - _PAN(np.minimum(r, 10.5)) * _poids(d) * np.interp(d, _DD, _CHUTE)


''' + s[j:]
i = s.index("    for d in (74, 98, 122, 146, 170, 194, 218, 256):"); j = s.index("    return garde_sens(q)", i); s = s[:i] + '''    for d in (74, 98, 122, 146, 170, 193, 218, 256): x, a = sur_mur(d, R_P); q = q + v.T(repere((x, float(y_fond(x, a)) - .40, a), (-math.cos(d * RD), 0, -math.sin(d * RD))))
    for d, h in ((40, .70), (64, .70), (88, .70), (112, .70), (134, .60), (157, .35), (221, 1.70), (261, .70), (287.5, 3.70), (299, .95)): x, a = sur_mur(d, R_P); q = q + v.T(repere((x, float(yb(x, a)) + h, a), (-math.cos(d * RD), 0, -math.sin(d * RD))))
''' + s[j:]
rep('"[M] N850BN : pas de 21 à 24 degrés ; [E] côté nez"', '"[M] N850BN : azimuts et hauteurs relevés ; [E] côté nez"')
# chant de la porte basse : 2 mm au bord
rep("_BANDE_B = G.pchip([0, .06, .14, .52, .64, 1.14, 1.28], [.15, .16, .19, .21, .25, .54, .58])      # porte basse : les deux peaux collees sur un demi-pouce, puis la rampe du nid d'abeilles [M] photo Daher b",
    "_BANDE_B = G.pchip([0, .06, .14, .52, .64, 1.14, 1.28], [.075, .085, .10, .125, .18, .54, .58])      # porte basse : les deux peaux collees sur un demi-pouce (chant de 2 mm), puis la rampe du nid d'abeilles [M] photo Daher b")
rep("h = lambda P: np.maximum(np.minimum(_BANDE_B(np.clip(T.distance(P, L, False), 0, 1.28)), .17 + 12.0 * np.maximum(T.distance(P, H, False) - .055, 0)), .15);",
    "recul = lambda P: .10 * G.lisse((-P[:, 0] - 50.26) / .12); h = lambda P: np.maximum(np.minimum(_BANDE_B(np.clip(T.distance(P, L, False), 0, 1.28)), .19 + 12.0 * np.maximum(T.distance(P, H, False) - .055, 0)), .075 + recul(P));")
rep("d0=-.165, aretes=marche, decalage=lambda P: -.10 * G.lisse((-P[:, 0] - 50.26) / .12))", "d0=-.088, aretes=marche, decalage=lambda P: -recul(P))")
rep("R = [1.2] * len(P); R[0] = .35;", "R = [1.2] * len(P); R[0] = .45;")
rep('revolution([(.46, .158), (.80, .158)], 10, "acier_usine")', 'revolution([(.505, .158), (.80, .158)], 10, "acier_usine")')
open(p, "w", encoding="utf-8").write(s); print("ok partie 3")
