M = [
 ("def corps_bas(P): L = local(P); return np.maximum(_i(_i(np.maximum(nacelle(P), -.03 - _seam(L)), _joint(L), .02), A_FENTE + .020 - P[:, 2], .015), -.08 - aile(P))",
  "def corps_bas(P): L = local(P); s = _seam(L); return np.maximum(_i(_i(np.maximum(nacelle(P) + .018 * np.clip(1 - s / .10, 0, 1), -.03 - s), _joint(L), .02), A_FENTE + .020 - P[:, 2], .015), -.08 - aile(P))      # le haut du corps passe .018 in sous le capot : arête nette au lieu de deux peaux confondues"),
]
