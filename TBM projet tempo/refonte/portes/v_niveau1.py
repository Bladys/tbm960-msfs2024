# -*- coding: utf-8 -*-
"""Ce que le jeu affiche au-dela de 7 a 8 m : niveau 1 des portes, compare au niveau 0, meme pixel qu'un ecran 2560 x 1440."""
from cale_vrai import *
W, H = 2560, 1440; vues = (("porte cabine, a 8 m", (7.4, .9, -8.2), (.9, .55, -5.4), 330), ("porte pilote, a 8 m", (7.9, .6, -5.2), (.95, .25, -3.1), 300)); L = []
for q in (0, 1):
    S = charge(["FUSELAGE"], niveau=q) + charge(["COCKPIT"], niveau=1)
    for nom, o, v, r in vues:
        K = vers(o, v, champ=.466); c = projette(K, np.array([v], float), W, H)[0]
        # recadrage : on rend la meme direction avec un champ reduit, au double des pixels de l'ecran
        K2 = K.copy(); K2[9] = .466 * r / (H / 2); im, Q = rend(S, K2, r * 4, r * 4, None, soleil=(.7, .6, -.3), force=1.1, sur=1); L.append((q, nom, im.resize((800, 800), Image.LANCZOS)))
O = Image.new("RGB", (1608, 1660), (20, 20, 20)); Dr = ImageDraw.Draw(O)
for q, nom, im in L:
    x = q * 808; y = 0 if "cabine" in nom else 830; O.paste(im, (x, y + 26)); Dr.text((x + 8, y + 7), "%s : niveau %d (%s)" % (nom, q, "moins de 7 m" if q == 0 else "au-dela de 7 m environ"), fill=(240, 240, 240))
O.save(ICI + "v_niveau1.png")
