import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "retouche1.py"), encoding="utf-8").read().split("# ---------------------------------------------------------------- formes")[0])
change("pieces_fus_escalier.py", [
 ('POLI, NOIR, GARNI, LAITON, VIS = "alu_poli_ext", "peinture_noire", "garniture_noire", "cadmium_jaune", "visserie"',
  'POLI, NOIR, LAITON, VIS = "alu_poli_ext", "peinture_noire", "cadmium_jaune", "visserie"\nGARNI, FIL_GARNI = {"claire": ("z_cuir_paroi", "couture_claire"), "sombre": ("z_cuir_ebene", "couture_sombre")}[os.environ.get("TBM_PAROI_BASSE", "claire")]          # escalier replie : meme cuir que le bas des parois (guide Daher, planche London)\nCHROMES = ("ESC_LIMON_AV", "ESC_LIMON_AR", "ESC_BARRES", "ESC_POIGNEE", "ESC_MARCHE_MI_NEZ", "ESC_MARCHE_BAS_NEZ", "ESC_PALIER_ARETE")          # chromes sur le vrai : limons, barres, poignee, nez'),
 ('RB.ruban(c_, cn, "couture_sombre", largeur=.20', 'RB.ruban(c_, cn, FIL_GARNI, largeur=.20'),
 ('(*n, 0), "couture_sombre", largeur=.17', '(*n, 0), FIL_GARNI, largeur=.17'),
 ('"[M] [P]", (3, 3, 0), detail="GARNITURE", densite=D_GRAIN)', '"[M] [P]", (3, 3, 0), detail="CUIR", densite=D_CUIR)'),
])
change("pieces_fus_cabine_meubles.py", [('"[E]", (0, 0, 0), angle=30, densite=.2)', '"[E]", (0, 0, 0), angle=30, detail="GARNITURE", densite=.42)')])
