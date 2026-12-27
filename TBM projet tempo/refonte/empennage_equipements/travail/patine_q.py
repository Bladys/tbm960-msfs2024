import sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/empennage_equipements/outils")
from remplace import remplace
SF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"
s = open(SF + "patine_fus.py", encoding="utf-8").read().replace("\r\n", "\n")
a = s.index("def empennage(F):"); b = s.index("def ouvrants(F):"); ancien = s[a:b].rstrip("\n")
nouveau = '''def empennage(F):
    """queue et petits equipements d'un avion bien entretenu et lustre : aucun nuage sur la peinture, la salete reste pres d'une vraie source et trois a quatre fois plus faible qu'en 0.7.0.
    Sources gardees : air tiede et gras sorti des ouies du ventre, air du condenseur, graisse des axes de gouvernes, fond des joints. Boudins : noir uni, polis comme un miroir (N14NX, N961PG, N4MD)."""
    import patine as PA
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; p = F.est("fuselage_ext", "ventre_ext", "vis_peinte", "peinture_blanche"); PA.peau(F, p, .006, .35, 121)          # grain de brillance seulement, a l'echelle de la peau d'orange
    b = br(F, p, (.35, 6.0, 14.0), 3, 122); k = p * np.clip(-F.N[..., 1], 0, 1) * marche(Z, -298.0, -304.0) * marche(Z, -346.0, -322.0) * marche(np.abs(X), 7.5, 5.0) * marche(Y, 14.0, 10.0) * np.clip(-.35 + .55 * b, 0, 1); F.teinte(k * .10, (.075, .066, .052), .34)      # filets derriere les ouies
    creux(F, p, .07, (.050, .043, .034), .45, 123, .8)
    m = F.est("alu_brosse", "alu_poli_ext", "alu_brut", "inox", "plaque_alu", "visserie", "cadmium_jaune", "cuivre", "bronze", "acier_nu", "acier_phosphate", "tresse_metal"); creux(F, m, .14, (.080, .066, .048), .58, 124, .4)
    n = F.est("antenne_blanche", "antenne_noire", "composite_blanc", "composite_noir", "autocollant_blanc", "gris_boitier"); creux(F, n, .09, (.100, .088, .070), .52, 125, .6)
    d = F.est("degivreur")
    if d.any(): F.c[d] = (.0098, .0098, .0104); F.orm[..., 1][d] = .19; F.orm[..., 2][d] = 0.0      # uni : ni bruit de couleur, ni eclats, ni voile'''
remplace(SF + "patine_fus.py", [(ancien, nouveau)])
