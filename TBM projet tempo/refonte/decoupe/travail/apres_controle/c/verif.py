import json, gc
from libre import *
from campagne import ETATS, ret, dedans_objet
POSTE = lambda: lod("POSTE", 0, PK + "/attachments/Rays/TBM960_Poste/model")
for etat in ("ferme", "ouvert"):
    bad = json.load(open("yeux_%s.json" % etat))
    dd, dh = atteignable(etat)
    ref = Scene(refg(), ETATS[etat]); refp = Scene(refg() + [POSTE()], ETATS[etat]); newp = Scene(newg() + [POSTE()], ETATS[etat])
    ret2 = np.zeros(len(refp.X), bool); ret2[:len(ret)] = ret
    assert len(ref.X) == len(ret)
    cache = {}; out = []
    for _, lab, e, d, c, nd, mt, pt in bad:
        k = tuple(e)
        if k not in cache: cache[k] = (ou(dd, e) or ou(dh, e))
        if not cache[k]: continue
        zm, ir = render(refp, e, d, 1.0, 560, 560, mask=ret2); zn, _ = render(newp, e, d, 1.0, 560, 560, mask=~newp.blend)
        h = holes(zm, zn, .002)
        if h.sum() > 4:
            ids, cnt = np.unique(ir[h], return_counts=True); j = ids[np.argmax(cnt)]
            out.append((lab, e, d, int(h.sum()), ref.X[j].mean(0).round(3).tolist()))
    print(etat, "places des yeux atteignables :", sum(cache.values()), "/", len(cache), "; vues trouees avec le poste :", len(out))
    for o in sorted(out, key=lambda o: -o[3]): print("    ", o)
    json.dump(out, open("yeuxv_%s.json" % etat, "w"))
    del dd, dh, ref, refp, newp; gc.collect()
