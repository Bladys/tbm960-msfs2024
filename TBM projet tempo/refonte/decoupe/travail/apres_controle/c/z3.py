import json
from zoom import *
A = json.load(open("agrege.json"))
L = []
for c in [(-0.351,-0.196,-3.771), (0.246,-0.13,-3.031), (0.347,-0.018,-4.314), (-0.319,-0.028,-3.851)]:
    o = next(o for o in A if np.allclose(o["eye"], c, atol=.002)); L.append(("ferme", o["eye"], o["look"], 1.0))
zoome(L, "preuve_bas.png")
