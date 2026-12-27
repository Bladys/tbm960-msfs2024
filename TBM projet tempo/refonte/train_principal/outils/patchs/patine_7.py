# patine_aile.py, tour 4 : l'ombre cuite sous les lettres moulees du pneu ne reste plus quand les lettres disparaissent (niveau 1 et plus)
R = [('''    h = np.zeros(F.num.shape, np.float32); m = F.est("porte_tissee")
''', '''    fl = F.est("pneu") & (np.abs(np.hypot(F.P[..., 1] - G.ESSIEU[1], F.P[..., 2] - G.ESSIEU[2]) - 6.72) < .66)      # flanc du pneu : l'ombre cuite sous les lettres en relief restait, noire, a partir du niveau 1 ou elles n'existent plus ; l'ombre de la gomme voisine la recouvre
    if fl.any(): d = int(.16 / F.px) * 2 + 1; q = np.where(fl, ND.maximum_filter(np.where(fl, F.ao, 0), size=d), 1); F.ao[fl] = np.maximum(F.ao[fl], ND.minimum_filter(q, size=d)[fl])
    h = np.zeros(F.num.shape, np.float32); m = F.est("porte_tissee")
''')]
