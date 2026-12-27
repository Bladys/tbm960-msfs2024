# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remplace import remplace
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv
remplace(A + "/pieces_aile_peau.py", [
('def _pose_bouts(B, q, ferme, tol=.45, fleche=.008):', 'def _pose_bouts(B, q, ferme, dedans, tol=.45, fleche=.008):'),
('ferme : bouts qu\'on ne deplace pas"""', 'ferme : bouts qu\'on ne deplace pas ; dedans : cote de la matiere (+1 : a l\'interieur de B). Les bouts poses sur un cote droit y dessinent un creux de quelques microns : trois points alignes feraient un triangle nul"""'),
('B = np.asarray(B, float); n = len(B); s = T.longueur(B); L = s[-1]; D = np.roll(B, -1, 0) - B;', 'B = np.asarray(B, float); n = len(B); s = T.longueur(B); L = s[-1]; D = np.roll(B, -1, 0) - B; nl = np.stack([-D[:, 1], D[:, 0]], 1) / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9) * dedans * np.sign(T.aire(B));'),
('X = B + t[:, None] * D; k = int(', 'X = B + t[:, None] * D + np.minimum(.004, 2e-4 * np.linalg.norm(D, axis=1))[:, None] * (4 * t * (1 - t))[:, None] * nl; k = int('),
('[L[n][3] for n, k in Q])\n', '[L[n][3] for n, k in Q], 1 if m == 0 else -1)\n'),
('trous = [allege(t, .008) if k not in dict(cadres) else', 'trous = [allege(t, .012) if k not in dict(cadres) else'),
('m = dict(d0=-EPL, maille=(2000.0, 400.0), bord=(1e4, 1e4), dos=False)', 'm = dict(d0=-EPL, maille=(2000.0, 2000.0), bord=(1e4, 1e4), dos=False)'),
], essai)
