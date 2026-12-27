import sys, json, gc
from libre import *
from campagne import cameras, ETATS
for etat in sys.argv[1:]:
    d = json.load(open("camp_%s.json" % etat)); C = cameras(np.random.default_rng(100 + list(ETATS).index(etat)), 230)
    dd, dh = atteignable(etat)
    bad = [(lab, k, c) for lab, k, c in d["res"] if c > 4]
    good = []
    for lab, k, c in bad:
        e = C[k][1]
        a, b = ou(dd, e), ou(dh, e)
        if a or b: good.append((lab, k, c, "cabine" if a else "", "dehors" if b else ""))
    print(etat, "vues trouees", len(bad), "dont oeil a une place atteignable", len(good), "cabine relie au dehors", bool((dd & dh).any()))
    for x in sorted(good, key=lambda x: -x[2]): print("    ", x, np.round(C[x[1]][1], 3).tolist())
    json.dump([x[:3] for x in good], open("bon_%s.json" % etat, "w"))
    del dd, dh; gc.collect()
