import pickle, numpy as np
from rendu import *
R = pickle.load(open(W + "compo_FUSELAGE.pkl", "rb")); S = Scene(["FUSELAGE"], FERME, q=64, livree=None)
def gros(noeud, mat, boite=None, rang=0):
    for no, ma, g, inv, nt, ar, lo, hi in R:
        if no == noeud and mat in ma: o = np.argsort(-ar); k = o[rang]; X = S.P[S.M == [i for i, p in enumerate(S.pieces) if p["noeud"] == no and p["mat"] == ma][0]][inv == k].reshape(-1, 3); return X
def coin(X, d): return X[np.argmax(X @ np.array(d, float))].round(4)
G = gros("QUEUE_DIRECTION_MESH", "EMPENNAGE"); print("gouverne", G.min(0).round(3), G.max(0).round(3)); print("  haut arriere", coin(G, (0, 1, -1)), "bas arriere", coin(G, (0, -1, -.3)), "haut avant corne", coin(G, (0, 1, .5)), "bas avant", coin(G, (0, -1, .5)))
P = gros("QUEUE_PROFONDEUR_G_MESH", "EMPENNAGE"); print("profondeur G", P.min(0).round(3), P.max(0).round(3)); print("  bout arriere", coin(P, (1, 0, -1)), coin(P, (.3, 0, -1)), "bout avant", coin(P, (1, 0, 1)), "pied arriere", coin(P, (-1, 0, -1)))
B = [k for k in range(8)]
for rang in range(8):
    X = gros("FUSELAGE_MESH", "EMPENNAGE", rang=rang); print("empennage fixe", rang, len(X) // 3, X.min(0).round(3), X.max(0).round(3))
