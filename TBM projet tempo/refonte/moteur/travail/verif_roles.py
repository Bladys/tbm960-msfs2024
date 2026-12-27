import pickle, numpy as np, sys
TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"; sys.path.insert(0, TR)
import inventaire_final as F
a = {(x["no"], x["bout"]): x for x in pickle.load(open(TR + "bouts2.pkl", "rb"))}; b = {(x["no"], 0 if x["bout"] == 0 else 1): x for x in pickle.load(open(TR + "bouts.pkl", "rb"))}
for n in sorted(F.D):
    if n in range(8, 36) or n in range(113, 122) or n > 225: continue
    r = []
    for i in (0, 1):
        x, y = a.get((n, i)), b.get((n, i)); r.append("?" if x is None else "%s d%.2f %s" % (y["voisin"] if y else "", float(np.min(y["dmin"])) if y else 9, "" if x["gros"] in (None, y["voisin"] if y else None) else "gros=" + str(x["gros"])))
    print("n%d | %s > %s || %s >> %s" % (n, F.D[n][1][:38], F.D[n][2][:38], r[0], r[1]))
