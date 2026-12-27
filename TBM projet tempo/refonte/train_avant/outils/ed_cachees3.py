import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('for tour in range(2): v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu = vu | (v >= 2)', 'for tour in range(2): v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu = vu | (v >= 3) | ((v >= 2) & (h >= O_MIN))'),
("pour que l'atlas les empile encore. Ensuite un trou isole d'une surface gardee est rebouche et un triangle garde sans voisin est retire.", "pour que l'atlas les empile encore. Ensuite un trou d'une surface gardee est rebouche (triangle un peu visible entre deux voisins gardes, ou entoure de trois) et un triangle garde sans voisin est retire."),
])
