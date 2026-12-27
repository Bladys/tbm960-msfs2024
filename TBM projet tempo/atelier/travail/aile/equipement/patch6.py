import os
f = os.environ["FDW"] + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rempl("(5.50, 4.78, -5.39), (5.27, 5.05, -6.04)])", "(5.50, 4.78, -5.39), (5.27, 5.05, -6.04), (5.19, 5.14, -6.27)])")
rempl("_LIGNE = np.array([(59, -1.15), (52, -1.85), (45.5, -2.52), (39.5, -3.18), (33, -3.90), (27, -4.62), (21, -5.25), (15, -5.80)])", "_LIGNE = np.array([(59, -1.32), (52, -2.03), (45.5, -2.70), (39.5, -3.36), (33, -4.08), (27, -4.80), (21, -5.43), (15, -5.98)])")
rempl("_BAISSE = table([(-16.5, .16), (-14.2, .07), (-12, .02), (-10, 0), (9, 0)])", "_BAISSE = table([(-16.5, .24), (-14.2, .11), (-12, .04), (-9.5, 0), (9, 0)])")
rempl('"""congé de mastic : .25 in sur le flanc du corps, .13 in sur la peau,', '"""congé de mastic : .17 in sur le flanc du corps, .11 in sur la peau,')
rempl("H = .25 * k; C1 = contour_mastic(H)", "H = .17 * k; C1 = contour_mastic(H)")
rempl("V = np.concatenate([PEAU.point(C + .14 * k * N, -.006 * o), PEAU.point(C + .075 * k * N, .055 * k[:, 0]), PEAU.point(.55 * C + .45 * C1 + .035 * k * N, .50 * H), PEAU.point(C1 - .012 * N, H)])", "V = np.concatenate([PEAU.point(C + .11 * k * N, -.006 * o), PEAU.point(C + .070 * k * N, .042 * k[:, 0]), PEAU.point(.45 * C + .55 * C1 + .042 * k * N, .58 * H), PEAU.point(C1 - .035 * N, 1.10 * H)])")
rempl('p.ajoute(V, FA, U, "mastic_noir"); return garde_sens(lisse(p, 80)), C', 'p.ajoute(V, FA, U, "gris_boitier"); return garde_sens(lisse(p, 80)), C')
open(f, "w", encoding="utf8").write(s)
