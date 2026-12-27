import sys; sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0]); from base_cm import *
import geo
def t(p): return sum(len(f) - 2 for f in p.f)
Q = np.eye(4)
print("rivet", t(PA.rivet(.1)), "omega 15", t(PA._omega((0, 0), (15, 0))), "passages", t(PA._traversees()), "liaison", t(PA._tube_de_liaison(Q)), "coupleur", t(PA._coupleur()))
for r, g in ((.4, "g"), (.19, "c"), (.5, "r")): print(g, t(PA._bague_passage(r, g)))
