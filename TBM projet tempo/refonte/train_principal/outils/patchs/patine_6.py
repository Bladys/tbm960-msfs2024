# patine_aile.py, tour 4 : trait du racleur en zigzag court, plus epais et plus coulant cote fuselage ; rainures du pneu noires [M] photo Daher b
R = [
('''dy = y - yt - .030 * br(F, t, (.45, 9.0, .45), 3, 479)      # an : cote fuselage, un peu vers l'avant, ou la photo montre les coulures
        F.teinte(t * np.exp(-(dy / .026) ** 2) * np.clip(.42 + .38 * an + .55 * br(F, t, (.30, 9.0, .30), 3, 480), 0, 1) * .80, (.050, .036, .026), .46)
''',
 '''dy = y - yt - .030 * br(F, t, (.12, 9.0, .12), 2, 479) - .026 * br(F, t, (.75, 9.0, .75), 2, 483)      # an : cote fuselage, un peu vers l'avant, ou la photo montre les coulures
        F.teinte(t * np.exp(-(dy / (.020 + .020 * an)) ** 2) * np.clip(.36 + .50 * an + .60 * br(F, t, (.20, 9.0, .20), 3, 480), 0, 1) * .88, (.036, .026, .019), .48)
        F.teinte(t * (.25 + .75 * an) * np.exp(-((dy + .075) / .013) ** 2) * np.clip(1.6 * br(F, t, (.11, 9.0, .11), 2, 488) - .25, 0, 1) * .60, (.045, .033, .024), .46)      # quelques tirets juste sous le trait
'''),
('''F.teinte(g * marche(F.ao + .05 * fin, .56, .26) * np.clip(.20 + .08 * long_, 0, .5), (.085, .073, .057), .84)''',
 '''ra = s & (np.abs(X) < 2.0) & (R > 7.9); F.c[ra] *= .42; F.teinte(g * ~ra * marche(F.ao + .05 * fin, .56, .26) * np.clip(.20 + .08 * long_, 0, .5), (.085, .073, .057), .84)'''),
]
