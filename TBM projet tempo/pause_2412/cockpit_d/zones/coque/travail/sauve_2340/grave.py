# -*- coding: utf-8 -*-
"""grave.py (dans Blender) : textes et dessins de la coque (lettres.json) vers sortie/gravures.json et les mailles CKP_GRAVURES."""
from monte import *
import gravures as G
def lot():
    J = json.load(open(W + "lettres.json", encoding="utf-8")); g = G.Lot("coque")
    for e in J["lettres"]: g.texte(np.array(e["M"], float), 0, 0, e["t"], e["h"], style=e["style"], couleur=e["couleur"], nuit=False, noeud=e["noeud"], etroit=e.get("etroit", 1.0))
    for e in J["dessins"]: g.dessin(np.array(e["M"], float), 0, 0, e["traces"], noeud=e["noeud"], nuit=False)
    return g
def pose_tout(): g = lot(); g.ecrit(); return g.pose()
