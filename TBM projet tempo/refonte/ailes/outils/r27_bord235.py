# -*- coding: utf-8 -*-
"""petite lentille claire dans la fente de l'aileron, vers x 235 : la carte de la peau a un coude a cette abscisse, la corde de 15 mm du bord s'ecartait du trait de .9 mm et le chant n'etait plus reconnu, donc restait blanc. Pas de 4 mm autour du coude, reconnaissance plus large."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_peau.py", textes=[
    ("return np.concatenate([bord_ligne(f, face, xq, 230.0, .6), bord_ligne(f, face, 230.0, x1, 4.0)[1:]])", "return np.concatenate([bord_ligne(f, face, xq, 235.6, .6), bord_ligne(f, face, 235.6, 234.4, .15)[1:], bord_ligne(f, face, 234.4, 230.0, .6)[1:], bord_ligne(f, face, 230.0, x1, 4.0)[1:]])"),
    ("p.center[0] > 199 * .0254 and max(abs(-c.y - float(f(c.x))) for c in q) < .05:", "p.center[0] > 199 * .0254 and max(abs(-c.y - float(f(c.x))) for c in q) < .12:"),
], essai=essai)
