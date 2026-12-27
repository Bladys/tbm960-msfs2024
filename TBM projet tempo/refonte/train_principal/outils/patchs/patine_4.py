# patine_aile.py : trait du racleur sur le tube chrome, a sa vraie hauteur (photo Daher b : .655 de la partie visible, amortisseur enfonce de 69 %), avec ses coulures brunes cote fuselage
R = [
('''t = F.est("chrome_dur"); yc = E[1] + 12.92; yt = G.Y_BAS_FUT - .65 * (G.Y_BAS_FUT - yc)      # haut du collier ; trait du racleur a .65 de la partie visible [M] photo Daher b''',
 '''t = F.est("chrome_dur"); yt = E[1] + 12.92 + 1.10      # trait du racleur : 1,10 in au-dessus du collier [M] photo Daher b (.655 de la partie visible, amortisseur enfonce de 69 %)'''),
('''        F.teinte(t * np.exp(-((y - yt - .035 * br(F, t, (.12, 9.0, .12), 3, 479)) / .030) ** 2) * np.clip(.30 + .55 * br(F, t, (.45, 9.0, .45), 3, 480), 0, 1) * .42, (.085, .062, .042), .42)''',
 '''        an = np.clip((((x - G.X_JAMBE) * -.97 + (a - G.A_JAMBE) * .236) / np.maximum(np.hypot(x - G.X_JAMBE, a - G.A_JAMBE), .1) - .20) / .55, 0, 1); dy = y - yt - .030 * br(F, t, (2.2, .1, 2.2), 3, 479)      # an : cote fuselage, un peu vers l'avant, ou la photo montre les coulures
        F.teinte(t * np.exp(-(dy / .026) ** 2) * np.clip(.42 + .38 * an + .55 * br(F, t, (3.5, .1, 3.5), 3, 480), 0, 1) * .80, (.050, .036, .026), .46)
        F.teinte(t * an * (dy > 0) * np.clip(1 - dy / (.10 + .30 * np.clip(br(F, t, (4.0, .05, 4.0), 2, 481) + .35, 0, 1)), 0, 1) * np.clip(1.5 * br(F, t, (11.0, .35, 11.0), 3, 482) + .25, 0, 1) * .62, (.060, .043, .031), .44)'''),
]
