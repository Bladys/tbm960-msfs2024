import json
from rendu import *
S = charge(scene.MODULES)
K = vers((4.6, .5, -3.4), (.55, -.15, -3.9), champ=.42)
im, Q = rend(S, K, 1300, 760, ICI + "v_ensemble.png", soleil=(.8, .6, .1), force=1.2); noms(S, Q, .01)
