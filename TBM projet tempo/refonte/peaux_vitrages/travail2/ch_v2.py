L=[
(', verre(k, leger(k, T.decale(c, -.10), .010, 3.5), -.33, -.030, (1.7, 3.4), 1, "vitre")])', '])'),
('"""glace d\'un hublot : vitre exterieure bombee, claire (a travers elle se lisent la tranche grise et le second filet), et vitre interieure', '"""vitre interieure teintee d\'un hublot,'),
('def cadre_hublot(nom,', '''def glace_hublot(nom):
    """glace exterieure bombee d'un hublot, claire : a travers elle se lisent la tranche grise et le second filet"""
    k, c = F.contour(nom); return verre(k, leger(k, T.decale(c, -.10), .010, 3.5), -.33, -.030, (1.7, 3.4), 1, "vitre")


def cadre_hublot(nom,'''),
('        p = Piece()\n        for h in noms: p = p + joint_hublot(h)\n', '''        L.append(dict(p=reunit("VITRE_HUBLOT_EXT_" + suf, [glace_hublot(h) for h in noms]), nom="VITRE_HUBLOT_EXT_" + suf, os_=g, libelle="Glace extérieure bombée et claire de hublot, au ras de la tôle", ref="[M] [R]", eclate=(0, 12, 0) if len(noms) > 1 else (18 * F.cote(noms[0]), 3, 0), atlas="V", ouvert=1))
        p = Piece()
        for h in noms: p = p + joint_hublot(h)
'''),
('libelle="Vitres du " + lieu[h] + " : glace extérieure bombée et vitre intérieure teintée, à opacité réglable"', 'libelle="Vitre intérieure du " + lieu[h] + " : teintée, à opacité réglable"'),
]
