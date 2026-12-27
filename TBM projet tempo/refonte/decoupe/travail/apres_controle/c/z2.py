import json
from zoom import *
A = json.load(open("agrege.json"))
def trouve(etat, eye):
    for o in A:
        if o["etat"] == etat and np.allclose(o["eye"], eye, atol=.002): return (etat, o["eye"], o["look"], o["tan"])
L = [trouve("ouvert", (0.623,-0.2,-2.464)), trouve("a70", (-0.351,-0.196,-3.771)), trouve("a55", (0.071,0.724,-3.082)), trouve("a10", (0.246,-0.13,-3.031)), trouve("a70", (0.58,-0.013,-2.167)), trouve("ouvert", (-0.459,0.597,-4.48)), trouve("a90", (0.488,0.327,-3.197))]
zoome(L, "autres.png")
