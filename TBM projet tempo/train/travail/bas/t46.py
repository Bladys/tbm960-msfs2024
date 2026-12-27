import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
import cotes_train as K
def loc(P, c, b, g):
    M = K.etat(1.0, c, b, 0.); h = np.linalg.inv(M[g] @ K.T2H @ T.LOC.get(g, np.eye(4))) @ K.T2H @ np.array([*P, 1.0]); return np.round(h[:3], 3).tolist()
for P, c in (((-.61, 12.96, 3.46), 2.3), ((.45, 11.80, 6.65), 0.0), ((.39, 12.58, 6.83), 1.3)): print(P, c, "compas haut (x,s,w)", loc(P, c, 0, "COMPAS_HAUT"), "compas bas", loc(P, c, 0, "COMPAS_BAS"))
for P, c in (((1.44, 10.39, 2.39), 1.6), ((1.45, 11.0, 2.35), 2.3)): print(P, c, "bas", loc(P, c, 0, "COMPAS_BAS"), "coulissant T", loc(P, c, 0, "COULISSANT"))
