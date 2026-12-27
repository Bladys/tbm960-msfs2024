import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
from atelier import *
import assemble as AS, livraison as LI
vide(); Z, D_ = AS.reunit()
for z, O in Z.items():
    L = [t for k, t in D_ if k == z] + LI.defauts(z, O); print("== %s : %d defaut(s)" % (z, len(L)), flush=True); [print("   -", t[:420]) for t in L]; ecrit_json(os.path.join(AS.SORTIE, "livraison_%s.json" % z), L)
print("=== redresse", flush=True); vus = set()
for O in Z.values():
    for o in O:
        if o.data.name in vus or not len(o.data.polygons): continue
        vus.add(o.data.name); a = float((ecarts_normales(o.data)[0] < .2).mean())
        if a > 0: k = redresse(o); b = float((ecarts_normales(o.data)[0] < .2).mean()); a > .005 and print("%-24s %5.1f %% -> %5.1f %% (%d coins, vives %s)" % (o.name, 100 * a, 100 * b, k, "custom_normal" in o.data.attributes))
