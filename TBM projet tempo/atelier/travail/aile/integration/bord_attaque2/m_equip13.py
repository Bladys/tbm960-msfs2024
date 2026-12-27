M = [
 ('    larg = np.linalg.norm(bord(T_) - pli(T_), axis=1)\n',
  '    larg = np.linalg.norm(bord(T_) - pli(T_), axis=1); cg = .18\n    def racine(t):      # pied de la face visible : posé sur le capot, .18 in avant le pli, avec la normale du capot ; le pli se lit comme un petit arrondi régulier [M] F-HEGM (bande de .4 in), TBM 980, N694PB, au lieu de la ligne brisée où deux peaux se croisent\n        p, b = pli(t), bord(t); f = np.radians(_fin(_PLI, t)[:, 0]); nr = np.stack([np.sin(f), np.cos(f), 0 * f], 1); d = b - p; d = d - (d * nr).sum(1)[:, None] * nr; q = p - cg * d / np.linalg.norm(d, axis=1, keepdims=True); f = np.arctan2(q[:, 0], q[:, 1] + _BAISSE(q[:, 2])); return _sur_cyl(np.degrees(f), q[:, 2], RC + .004), np.stack([np.sin(f), np.cos(f), 0 * f], 1)\n'),
 ('w = -DEDANS / larg; g = np.concatenate([w[:, None], (W[:, None] * np.arange(1, m + 1)[None] / m)], 1); tt = np.repeat(t[:, None], m + 1, 1)',
  'w = -DEDANS / larg; g = np.stack([w, cg / larg, W], 1); tt = np.repeat(t[:, None], m + 1, 1)'),
 ('    A, NA, UA = nappe(bi, 0.0); B, NB, UB = nappe(0.0, bi)', '    A, NA, UA = nappe(bi, 0.0); A[:, 0], NA[:, 0] = racine(bi / lb + T_ * (1 - 2 * bi / lb)); B, NB, UB = nappe(0.0, bi)'),
 ('ha = .034 * np.sqrt(k) - .004 * (k <= 0)', 'ha = .018 * np.sqrt(k) - .004 * (k <= 0)      # trait fin : relief à peine visible sur F-HEGM, .05 in de large sur la TBM 980'),
 ('prof = [(-.066, -.035 * np.ones(nb)), (-.034, ha), (.034, ha), (.066, -.035 * np.ones(nb))]', 'prof = [(-.045, -.035 * np.ones(nb)), (-.020, ha), (.020, ha), (.045, -.035 * np.ones(nb))]'),
]
