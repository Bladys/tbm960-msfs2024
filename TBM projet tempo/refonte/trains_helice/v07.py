from gros_plan import *
S = net(charge(["TRAIN", "CAPOT", "MOTEUR", "FUSELAGE"], FERME)); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
C = coupe(S, np.array((-.109, -.361, -1.975)), .45)
for nom, u in (("v07_a.png", (.35, .85, -.2)), ("v07_b.png", (.9, -.3, .3))):
    p = np.array((-.100, -.362, -1.945)); o = p + np.array(u) / np.linalg.norm(u) * .30; im, Q, X = rend(C, regarde(o, p, .28), 1000, 760, MOI + "travail/" + nom, soleil=(.5, .7, .1)); noms(C, Q, .02)
tri = np.concatenate([s["V"] for s in C])
# le petit raccord a gauche de l'image v06 : ou est-il, et que touche-t-il ?
from composantes import composantes
L = composantes("TRAIN"); q = [c for c in L if c["noeud"].startswith("TRAIN_PUITS") and np.linalg.norm(c["V"].mean(0) - np.array((-.10, -.362, -1.95))) < .09]
for c in q: print(len(c["T"]), c["V"].min(0).round(3), c["V"].max(0).round(3))
