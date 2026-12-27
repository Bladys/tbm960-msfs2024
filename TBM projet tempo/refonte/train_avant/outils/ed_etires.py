import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_bas.py", [('"UNION"); jette(v); nettoie(o); deplie(o); return o\n\n\ndef boulon_essieu():', '"UNION"); jette(v); nettoie(o); deplie(o, 20.0); return o\n\n\ndef boulon_essieu():')])
edite("pieces_train_direction.py", [('ob = objet(revolution(prof, n, "train_blanc", ferme=True, fins=["alu_brut"] + ["train_blanc"] * 6)', 'ob = objet(revolution(prof, n, "train_blanc", ferme=True, seuil=35.0, fins=["alu_brut"] + ["train_blanc"] * 6)')])
