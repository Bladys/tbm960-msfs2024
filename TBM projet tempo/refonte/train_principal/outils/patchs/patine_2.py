# patine_aile.py : levre de jante peinte comme le voile ; chrome dur du tube coulissant : fines rayures en travers et mince trait brun laisse par le racleur [M] photo Daher b
R = [
('''"inox_poli", "plaque_alu", "or_verin", "jante_levre"); voile(F, m, .011, 1.4, g + 1)''', '''"inox_poli", "plaque_alu", "or_verin"); voile(F, m, .011, 1.4, g + 1)'''),
('''"acier_sombre", "cadmium_jaune", "visserie", "bronze", "acier_poli"): creux(F, F.est(f), .13 * k, (.080, .050, .026), .56, g, .35)
    m = F.est("alu_brosse", "alu_brut", "inox", "inox_poli", "plaque_alu", "or_verin"''', '''"acier_sombre", "ecrou_sombre", "cadmium_jaune", "visserie", "bronze", "acier_poli"): creux(F, F.est(f), .13 * k, (.080, .050, .026), .56, g, .35)
    m = F.est("alu_brosse", "alu_brut", "inox", "inox_poli", "plaque_alu", "or_verin"'''),
('''    h = F.est("chrome"); F.orm[..., 1]''', '''    t = F.est("chrome_dur"); yc = E[1] + 12.92; yt = G.Y_BAS_FUT - .65 * (G.Y_BAS_FUT - yc)      # haut du collier ; trait du racleur a .65 de la partie visible [M] photo Daher b
    if t.any():
        q = np.clip(br(F, t, (5.0, .030, 5.0), 3, 478), -2, 3); F.orm[..., 1] = np.where(t, np.clip(F.orm[..., 1] + .020 * np.clip(q, 0, 3), .08, .4), F.orm[..., 1]); F.c[t] *= (1 - .022 * np.clip(q[t], 0, 2))[:, None]
        F.teinte(t * np.exp(-((y - yt - .035 * br(F, t, (.12, 9.0, .12), 3, 479)) / .030) ** 2) * np.clip(.30 + .55 * br(F, t, (.45, 9.0, .45), 3, 480), 0, 1) * .42, (.085, .062, .042), .42)
    h = F.est("chrome", "chrome_dur"); F.orm[..., 1]'''),
('''n = F.est("jante_grise"); voile(F, n, .008, 1.2, 485)''', '''n = F.est("jante_grise", "jante_levre"); voile(F, n, .008, 1.2, 485)'''),
]
