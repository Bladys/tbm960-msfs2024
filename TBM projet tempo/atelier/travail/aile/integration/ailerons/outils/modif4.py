import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_saumon.py", [
('dict(nom="phare_g", genre="atterrissage"', 'dict(nom="aile_atterrissage", genre="atterrissage"'),
('dict(nom="roulage_g", genre="roulage"', 'dict(nom="aile_roulage", genre="roulage"'),
('dict(nom="nav_g", genre="nav", p=tuple(R("position")), dir=tuple(norme(N("position") + .9 * U_C)), piece="SAUMON_LUMIERE_NAV_ROUGE"),\n',
 'dict(nom="aile_nav", genre="nav", p=tuple(R("position")), dir=tuple(norme(N("position") + .9 * U_C)), piece="SAUMON_LUMIERE_NAV_ROUGE", cote="g"), dict(nom="aile_nav", genre="nav", p=tuple(R("position")), dir=tuple(norme(N("position") + .9 * U_C)), piece="SAUMON_LUMIERE_NAV_VERTE", cote="d"),\n'),
('dict(nom="eclat_g", genre="eclat"', 'dict(nom="aile_eclats", genre="eclat"'),
('dict(nom="reconnaissance_g", genre="reconnaissance"', 'dict(nom="aile_reconnaissance", genre="reconnaissance"'),
('def _feux():\n', 'def _feux():\n    """un feu par lampe, au centre de ses diodes ; nom commun aux deux ailes (l\'export ajoute _G ou _D). Feu de position : rouge a gauche, vert a droite, deux entrees de meme nom, chacune sur sa piece"""\n'),
])
