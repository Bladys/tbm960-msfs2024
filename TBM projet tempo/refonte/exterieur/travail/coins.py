"""coins remarquables de notre modele, en metres (niveau 0)"""
from rendu import *
import pickle
S = Scene(["FUSELAGE"], FERME, q=64)
def V(noeud, mat=None, boite=None):
    g = np.array([p["noeud"].startswith(noeud) and (mat is None or mat in p["mat"]) for p in S.pieces])[S.M]; X = S.P[g].reshape(-1, 3)
    if boite is not None: lo, hi = np.array(boite).T; X = X[((X >= lo) & (X <= hi)).all(1)]
    return X
def coin(X, d): return X[np.argmax(X @ np.array(d, float))].round(4)
R = V("QUEUE_DIRECTION"); print("gouverne : haut arriere", coin(R, (0, 1, -1)), "bas arriere", coin(R, (0, -1, -1)), "haut avant", coin(R, (0, 1, .4)), "bas avant", coin(R, (0, -1, 1)))
F = V("FUSELAGE_MESH", "EMPENNAGE", ((-.2, .2), (.7, 2.6), (-10, -6))); print("derive : haut avant", coin(F, (0, 1, .6)), coin(F, (0, 1, .2)))
for n in ("QUEUE_PROFONDEUR_G", "QUEUE_PROFONDEUR_D"):
    s = 1 if n.endswith("G") else -1; P = V(n); print(n, "bout arriere", coin(P, (s, 0, -1)), "bout avant", coin(P, (s, 0, .6)), "pied arriere", coin(P, (-s, 0, -1)))
T_ = V("QUEUE_TAB_DIR"); print("tab dir : haut avant", coin(T_, (0, 1, 1)), "haut arr", coin(T_, (0, 1, -1)), "bas avant", coin(T_, (0, -1, 1)))
C = V("FUSELAGE_MESH", "EMPENNAGE", ((-.3, .3), (-.3, .8), (-11, -9))); print("cone : bout", coin(C, (0, 0, -1)), coin(C, (0, 1, -1)))
S2 = V("FUSELAGE_MESH", "EMPENNAGE", ((.2, 2.6), (.3, .9), (-9.9, -8.8))); print("stab G : emplanture BA", coin(S2, (-1, 0, 3)), "bout BA", coin(S2, (1, 0, 1)))
E = V("FUSELAGE_MESH", "ETIQUETTES"); c = np.unique(E.round(3), axis=0)
E_ = [(p["noeud"], p["mat"]) for p in S.pieces if "ETIQUETTES" in p["mat"]]; g = np.array([p["noeud"] == "FUSELAGE_MESH" and "ETIQUETTES" in p["mat"] for p in S.pieces])[S.M]
from compo import composantes
P = S.P[g]; cc, t, n = composantes(P); 
for k in np.unique(cc): q = P[cc == k].reshape(-1, 3); print("   etiquette", (cc == k).sum(), q.min(0).round(3), q.max(0).round(3))
for n in ("VITRE_PILOTE", "VITRE_DROITE", "VITRE_PB_G", "VITRE_PB_D", "VITRE_HUBLOT_F1", "VITRE_HUBLOT_F2", "VITRE_HUBLOT_R2", "VITRE_HUBLOT_F3"):
    X = V(n); print(n, X.min(0).round(3), X.max(0).round(3), "coins AV-B", coin(X, (0, -1, 1)), "AV-H", coin(X, (0, 1, 1)), "AR-B", coin(X, (0, -1, -1)), "AR-H", coin(X, (0, 1, -1)))
