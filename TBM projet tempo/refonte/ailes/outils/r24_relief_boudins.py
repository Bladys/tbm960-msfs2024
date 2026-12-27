# -*- coding: utf-8 -*-
"""tubes des boudins : a 4096 le sillon de .13 pouce avait une pente de 2,8 degres, trop marquee pour un caoutchouc degonfle ; .20 pouce et .033 mm : 1,2 degre, 1,5 au plus. Rien sur les petites pieces noires (vis) qui portent la meme matiere."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/patine_aile.py", textes=[
('    m = F.est("degivreur"); h = np.zeros(m.shape, np.float32)\n    if not m.any(): return h\n    X, V, PAS',
 '    m = F.est("degivreur"); h = np.zeros(m.shape, np.float32); lab, n = ND.label(m, np.ones((3, 3))); m &= (np.bincount(lab.ravel(), minlength=n + 1) * F.px ** 2 > 30.0)[lab]      # les grands ilots seulement : pas les vis\n    if not m.any(): return h\n    X, V, PAS'),
('w = max(.13, 1.7 * F.px); force = np.clip(1 + .30 * bruit3(F.P[m], (17, 2, 2), 2, 420), .35, 1.7)', 'w = max(.20, 1.7 * F.px); force = np.clip(1 + .30 * bruit3(F.P[m], (17, 2, 2), 2, 420), .35, 1.3)'),
('(-.0032 * (.13 / w) * np.exp(-(g / w) ** 2))', '(-.0013 * (.20 / w) * np.exp(-(g / (.5 * w)) ** 2))'),
('Pas 1,2 in, creux .08 mm [E].', 'Pas 1,2 in, creux .033 mm [E].'),
], essai=essai)
