# trajet du guignol de l'aileron et de la bielle poussante dans le plan de la nervure de fermeture (repere local de la nervure : X vers l'avant < 0 ? voir plan_bout), pour dessiner la niche
import sys, math; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
C = G.plan_bout("saumon"); print("plan_bout :", [np.round(np.asarray(v, float), 4).tolist() if not callable(v) else v for v in (C if isinstance(C, (tuple, list)) else [C])])
print("AILERON_E", G.AILERON_E, "AILERON_I", G.AILERON_I)
