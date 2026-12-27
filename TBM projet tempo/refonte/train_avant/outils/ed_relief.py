import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_direction.py", [
('return fusionne("DIR_LEVIER_GALET_G" if s > 0 else "DIR_LEVIER_GALET_D", o, relief(s))', 'return fusionne("DIR_LEVIER_GALET_G" if s > 0 else "DIR_LEVIER_GALET_D", o)          # la reference en relief est sur le dessus, contre le plafond du puits : personne ne la voit, relief(s) la garde pour la fiche'),
])
