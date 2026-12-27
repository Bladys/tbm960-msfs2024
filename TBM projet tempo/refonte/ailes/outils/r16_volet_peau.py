# -*- coding: utf-8 -*-
"""volet : surface reglee, donc moins de colonnes en envergure (memes rangs serres au nez) ; bande du nez, bossages, vis et meche plus sobres. Peau : panneau du logement (regle lui aussi) sans rangs inutiles, plaques de visite a 56 cotes. Grain du nid d'abeilles moins marque."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_volet.py", textes=[
('rows = _dp(np.concatenate([a, b * 1.1, c * 1.2], 1), .16)', 'rows = _dp(np.concatenate([a, b * 1.1, c * 1.2], 1), .20)'),
('    x = [rows[0]]                                                                    # rangees : au plus 75 mm d\'ecart', '    x = [rows[0]]                                                                    # rangees : au plus 95 mm d\'ecart'),
('n = max(1, math.ceil(float(SU.lg(k, NI) - SU.lg(x[-1], NI)) / 75))', 'n = max(1, math.ceil(float(SU.lg(k, NI) - SU.lg(x[-1], NI)) / 95))'),
('milieu = [NI + 44, NI + 75, NI + 130, NI + 210, NI + 330, NI + 480, NI + 660, NI + 870, NI + 1110, C1, NI + 1650, NI + 1940, NI + 2230, NI + 2520, C2, NI + 3080, NI + 3360, NI + 3620, NE - 420, NE - 250, NE - 130, NE - 60, NE - 22]', 'milieu = [NI + 44, NI + 85, NI + 170, NI + 340, NI + 620, NI + 980, C1, NI + 1840, NI + 2320, C2, NI + 3180, NI + 3560, NE - 380, NE - 180, NE - 75, NE - 22]'),
('def disque(s, h, t0, t1, r, fin=PEINT, n=24, ch=.35):', 'def disque(s, h, t0, t1, r, fin=PEINT, n=16, ch=.35):'),
('for z, q in ((0, 0), (0, r), (e - ch, r), (e, r - ch), (e, 0))], n, fin)', 'for z, q in ((0, r), (e - ch, r), (e, r - ch), (e, 0))], n, fin)'),
('T.vis_fraisee(8.8 / IN, "acier_phosphate", "croix", 1.1 / IN, .95 / IN, 16).T(', 'RB.tete_croix(8.8 / IN, "acier_phosphate", 1.1 / IN, 11, 0.0).T('),
('p = [ruban(a, b, -1.0, 21.0, 1.3, "joint_caoutchouc", 8, 8) for a, b', 'p = [ruban(a, b, -1.0, 21.0, 1.3, "joint_caoutchouc", 3, 6) for a, b'),
('(L - .04, .050), (L, .030), (L, 0)], 10, "meche_noire"', '(L - .04, .050), (L, .030), (L, 0)], 7, "meche_noire"'),
], essai=essai)
change(R + "/aile/pieces_aile_peau.py", textes=[
('for a, b in zip(X[:-1], X[1:]): k = int((b[0] - a[0]) / 8.5) + 1;', 'for a, b in zip(X[:-1], X[1:]): k = int((b[0] - a[0]) / 21.0) + 1;'),
('t = lin(0, 2 * np.pi, 41)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); B, S = [], []', 't = lin(0, 2 * np.pi, 57)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); B, S = [], []'),
], essai=essai)
change(R + "/aile/famille.py", textes=[('"nid_blanc": ("maille", .17, .0040)', '"nid_blanc": ("maille", .25, .0016)')], essai=essai)
