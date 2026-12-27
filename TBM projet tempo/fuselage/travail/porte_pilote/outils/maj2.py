from rempl import rempl
# ---- levier : corps noir en trois sections planes
rempl("40_poignee.py", [
 ('ep = lambda x: .46 - .22 * np.clip(x / l, 0, 1) ', 'ep = lambda x: .46 - .037 * x '),
 ('''c = X.bloc(olive(0, r - .035, l, b - .035, 12), -1.0, .02, .001, "plastique_noir", bas=.12); k = c.v[:, 2] < 0; c.v[k, 2] *= ep(c.v[k, 0]); p = p + c''',
  '''o1, o2 = olive(0, r - .035, l, b - .035, 12), olive(0, r - .08, l, b - .08, 12); p = p + coque(np.array([np.c_[o2, -ep(o2[:, 0])], np.c_[o1, .045 - ep(o1[:, 0])], np.c_[o1, np.full(24, .02)]]), "plastique_noir")''')])
# ---- relief : cretes, retraits, embrasure ; nouvelle carte te = epaisseur de la peau qui habille l'embrasure
rempl("50_relief.py", [
 ('(67.6, 1.40, -3.95), (69.0, 1.25, -3.96), (70.2, 1.0, -3.88), (71.2, .70, -3.80), (72.6, .25, -3.73), (75.0, -.30, -3.64), (77.5, -.40, -3.58), (80.0, -.46, -3.54), (85.0, -.52, -3.50)', '(67.6, 1.47, -3.95), (69.0, 1.30, -3.96), (70.2, .95, -3.88), (71.2, .57, -3.80), (72.6, .15, -3.73), (75.0, -.27, -3.64), (77.5, -.34, -3.58), (80.0, -.40, -3.54), (85.0, -.48, -3.50)'),
 ('(76.0, -.76), (82.0, -.66), (88.2, -.65), (89.5, -.71), (91.6, -.75), (92.6, -.55), (94.0, -.52), (95.0, -.94)', '(76.0, -.80), (82.0, -.77), (88.2, -.77), (89.5, -.80), (91.4, -.83), (92.5, -.44), (93.7, -.42), (94.3, -.62), (95.0, -.94)'),
 ('PUITS_AV = [(9.0, .60, .30), (10.6, .45, .14), (11.4, .33, .10), (13.5, .33, .10), (15.0, .42, .10), (17.0, .52, .10), (19.0, .62, .20), (21.0, .62, .55), (22.5, .60, .74), (24.4, .60, .84)] ', 'PUITS_AV = [(9.0, .17, .44), (10.6, .17, .44), (11.4, -.09, .50), (12.4, -.05, .48), (13.5, .10, .42), (15.0, .21, .38), (17.0, .27, .43), (19.0, .38, .52), (21.0, .54, .65), (22.5, .62, .72), (24.4, .66, .75)] '),
 ('PUITS = [(-180, .78, .12), (-150, .76, .20), (-120, .62, .66), (-90, .60, .76), (90, .60, .84), (125, .62, .66), (155, .76, .20), (180, .78, .12)] ', 'PUITS = [(-180, .78, .12), (-150, .76, .20), (-120, .62, .66), (-105, .60, .75), (-90, .60, .75), (90, .60, .84), (125, .62, .66), (155, .76, .20), (180, .78, .12)]; HABIT_PUITS = [(-180, -.3), (-128, -.3), (-112, .20), (62, .20), (80, -.3), (180, -.3)] '),
 ('"D", "db", "wi", "li"); NC = 14', '"D", "db", "wi", "li", "te"); NC = 15'),
 ('PUITS, PUITS_AV, TRANS, D_BRIDE)] + [K.point(C0).ravel(), V0.ravel(), [PROF, 16]])', 'PUITS, PUITS_AV, HABIT_PUITS, TRANS, D_BRIDE)] + [K.point(C0).ravel(), V0.ravel(), [PROF, 17]])'),
 ('* r, -.60) for k in (2, 3)]', '* r, -.42) for k in (2, 3)]'),
 ('av = np.interp(an, [-88.0, -50.0, 62.0, 84.0], [0.0, 1.0, 1.0, 0.0])', 'av = np.interp(an, [-92.0, -72.0, 62.0, 84.0], [0.0, 1.0, 1.0, 0.0])'),
 ('np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1)', 'np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0]), flou(np.interp(an, *np.array(HABIT_PUITS).T).reshape(f), 2).ravel()], 1)')])
# ---- champs
rempl("60_champs.py", [
 ('_LEV = C._polygone([(-.62, .9), (-.05, .05), (.50, -.72), (.80, -.84), (4.48, -.94), (4.80, -.80), (5.42, .05), (6.05, .9)])', '_LEV = C._polygone([(-.95, .9), (-.50, .05), (-.10, -.60), (.10, -.76), (4.30, -.93), (4.62, -.80), (5.25, .05), (5.9, .9)])\n_FPO = C._polygone([(-.14, -2.0), (3.20, -2.0), (3.20, -.05), (-.14, -.05)])                 # fente entre le bord de la poignee et l\'embrasure : (q, v), entre 1,74 et 1,91 in sous la peau [M] t980_pilote_z'),
 ('''    ar = d + np.maximum(1.85, 1.28 + 1.432 * (r[4] + .25) + .15); return i2(i2(n, r[10] + .02 - d, .22), ar, .045)''', '''    return i2(i2(n, r[10] + .02 - d, .22), d + 1.80, .045), np.maximum(_FPO(np.stack([q, v], 1)), np.abs(d + 1.825) - .085)'''),
 ('''f = i2(f, q, np.clip((-2.72 - D) * .8, .05, .36)); f = i2(f, np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d, 1.22 - w), .03)                    # bord franc sur la collerette de l'embrasure de la glace
    f = u2(f, f_poignee(P, r, ch), .20); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)''',
  '''f = i2(f, q, np.clip((-2.72 - D) * .8, .05, .36)); f = i2(f, np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d, 1.22 - w), -q - r[14]), .03)                    # bord franc sur la collerette de l'embrasure ; en bas, devant et sur le montant oblique, une peau de .2 in habille l'embrasure
    f = i2(f, np.minimum(d + 1.44, 1.22 - w), .02); g, h = f_poignee(P, r, ch); f = i2(u2(f, g, .16), -h, .02); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)'''),
 ('''    f = np.maximum(f, np.minimum(.62 - np.hypot(P[:, 1] - MV.BOUTON[1], P[:, 2] - MV.BOUTON[2]), 24.05 - P[:, 0]))                              # logement du bouton''', '''    for o, R_, x in ((MV.BOUTON, .62, 24.05), (MV.INT, .935, x_fond(MV.INT[2]) + .26)): f = np.maximum(f, np.minimum(R_ - np.hypot(P[:, 1] - o[1], P[:, 2] - o[2]), x - P[:, 0]))          # logements du bouton et du socle du levier'''),
 ('sur_porte(f_bas, 31.5, -3.40)[:3, 2]', 'sur_porte(f_bas, 29.0, -3.40)[:3, 2]')])
print("ok")
