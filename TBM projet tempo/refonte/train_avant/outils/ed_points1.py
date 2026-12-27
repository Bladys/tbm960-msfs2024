import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('from geo import *\nimport cotes_train as K\n', '''import geo
# Moins de points pour le meme dessin (0,75 par triangle au plus) : un chanfrein a 45 degres reste dans l'ilot de la face qu'il casse et partage ses normales, ponderees par l'aire, au lieu d'en faire une bande a deux aretes vives. L'arete accroche la lumiere comme une arete cassee.
geo.revolution.__defaults__ = geo.revolution.__defaults__[:5] + (62.0,) + geo.revolution.__defaults__[6:]; geo.nettoie.__defaults__ = geo.nettoie.__defaults__[:2] + (50.0,); REGLES = "ilots 62, aretes 50"; _objet = geo.objet
def objet(piece, nom, coll=None, **kw): kw.setdefault("angle", getattr(piece, "angle", 50.0)); return _objet(piece, nom, coll, **kw)
geo.objet = objet
from geo import *
import cotes_train as K
'''),
('objet(p, d["nom"], angle=getattr(p, "angle", 35.0))', 'objet(p, d["nom"], angle=getattr(p, "angle", 50.0))'),
('    h = hashlib.md5()\n', '    h = hashlib.md5(REGLES.encode())\n'),
])
