import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_trappes.py", [
("f1, r1 = 1.15 - .18 * s,", "f1, r1 = 1.15 - .10 * s,"),
("(-47.12, -62.55, .72, N)", "(-47.12, -62.55, .72 if c > 0 else .64, N)"),
])
edite("pieces_train_direction.py", [(".15 if i > 1 else .11, fin=\"visserie\").T(tra(0, 0, .046)", ".10 if i > 1 else .11, fin=\"visserie\").T(tra(0, 0, .046)")])
edite("pieces_train_bas.py", [('(a + .17, .69), (a + .17, ri)], YE, ZE, 26, "alu_brut"', '(a + .17, .69), (a + .17, ri)], YE, ZE, 36, "alu_brut"')])
