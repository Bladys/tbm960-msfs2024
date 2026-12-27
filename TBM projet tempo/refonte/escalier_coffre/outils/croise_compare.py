import json, sys
a, b = (json.load(open(f)) for f in sys.argv[1:3])      # avant, neuf
def r(e): k = max(e, key=lambda s: e[s][0]); return "%5d a %-13s en %-24s %2d etats (%s)" % (e[k][0], k, e[k][1], len(e), ", ".join(list(e)[:4]))
print("== NOUVEAUX (absents avant)")
for k in sorted(set(b) - set(a), key=lambda k: -max(v[0] for v in b[k].values())): print("%-62s %s" % (k, r(b[k])))
print("== COMMUNS (avant -> neuf), etats en plus")
for k in sorted(set(b) & set(a)):
    p = [s for s in b[k] if s not in a[k]]; print("%-62s %s%s" % (k, r(b[k]), "   ETATS EN PLUS : " + ", ".join(p) if p else ""))
print("== DISPARUS", len(set(a) - set(b)))
for k in sorted(set(a) - set(b)): print("  ", k, r(a[k]))
