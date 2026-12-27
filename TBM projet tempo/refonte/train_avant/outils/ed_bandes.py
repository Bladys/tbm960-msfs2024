import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_roue.py", [
('mc = max(1, math.ceil(2 * math.pi * Rm / repet / 10.0)) if typ[il[0]] == "cyl" else 1', 'mc = max(1, math.ceil(2 * math.pi * Rm / repet / BANDE)) if typ[il[0]] == "cyl" else 1'),
('NC = 32                                                     # segments des anneaux', 'BANDE = 5.5                                                 # longueur des bandes de texture (pouces) : plus courtes, elles remplissent mieux la planche\nNC = 32                                                     # segments des anneaux'),
])
