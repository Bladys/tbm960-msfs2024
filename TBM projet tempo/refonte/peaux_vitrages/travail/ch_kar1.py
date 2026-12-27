L = [
('''import cotes_fuselage as F, surface_fuselage as S, tolerie as T''', '''import cotes_fuselage as F, surface_lisse, tolerie as T
S = surface_lisse.Peau()                          # la peau maillee : sans la marche de 2 a 3 mm a 125 degres, qui pliait le nez du carenage'''),
('''    q = po[:, 0] > 0; VV[1][q, :3] = _peau(VV[1][q, :3].reshape(-1, 3)).reshape(-1, 3, 3)
''', '''    pj = np.clip(np.minimum(g_ + 168, T_BAS + 168 - g_) / 16, 0, 1); pj = (pj * pj * (3 - 2 * pj))[:, None, None]; VV[1][:, :3] += pj * (_peau(VV[1][:, :3].reshape(-1, 3)).reshape(-1, 3, 3) - VV[1][:, :3])      # bride posee sur la peau ; le poids croit doucement a partir de a -168, ou elle cesse de s'en ecarter
'''),
('''    w = np.minimum(np.maximum(w, 1e-4), np.maximum(2 * x, 1e-4))
''', '''    w = np.maximum(w, 1e-4); x2 = np.maximum(2 * x, 1e-4); K = _table(); nz = np.clip(np.minimum(t + 152, K["T_BAS"] + 152 - t) / 12, 0, 1); nz = nz * nz * (3 - 2 * nz); w = np.minimum(w, x2) * (1 - nz) + nz * np.minimum((w ** -4.0 + x2 ** -4.0) ** -.25, np.minimum(w, x2))      # la fenetre ne deborde pas du bord ; au nez elle y tend sans cassure de courbure
'''),
]
