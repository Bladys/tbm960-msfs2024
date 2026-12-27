import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_corps.py", [('def reunit(nom, *L, lisse=35.0):', 'def reunit(nom, *L, lisse=50.0):'), ('def d(p, nom, libelle, ref, ecl=(0, 0, 0), lisse=35.0, **k)', 'def d(p, nom, libelle, ref, ecl=(0, 0, 0), lisse=50.0, **k)')])
edite("pieces_train_soute.py", [('d = lambda p, nom, lib, ref, ecl, angle=35.0, **k', 'd = lambda p, nom, lib, ref, ecl, angle=50.0, **k')])
edite("pieces_train_roue.py", [('k.pop("angle", 35.0)', 'k.pop("angle", 50.0)')])
edite("pieces_train_verin.py", [('def fini(p, nom, angle=44):', 'def fini(p, nom, angle=50):'), ('"%s_%02d" % (nom, i), angle=getattr(p, "angle", 44))', '"%s_%02d" % (nom, i), angle=getattr(p, "angle", 50))'), ('def perce(o, trous, angle=40):', 'def perce(o, trous, angle=50):')])
