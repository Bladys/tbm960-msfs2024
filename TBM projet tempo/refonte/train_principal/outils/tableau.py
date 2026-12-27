# compare deux comptes de triangles par piece : tableau.py <compte.json> [mini]
import json, sys, re
C = json.load(open(sys.argv[1])); mini = int(sys.argv[2]) if len(sys.argv) > 2 else 200; A = {}
for l in open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/travail/cachees_avant.txt", encoding="utf-8"):
    q = l.split()
    if len(q) >= 6 and q[3].isdigit(): A[re.sub("_G$", "", q[0])] = (int(q[3]), int(q[4]), q[1], q[2])
T = {}
for n, v in sorted(C.items(), key=lambda x: -x[1]["tri"]):
    b = re.sub("_G$", "", n); a = A.get(b, (0, 0, "?", "?")); T.setdefault(a[2], [0, 0, 0]); T[a[2]][0] += v["tri"]; T[a[2]][1] += a[0]; T[a[2]][2] += a[1]
    if v["tri"] >= mini: print("%-26s %-13s %s  maintenant %5d | avant %5d caches %4d  %s" % (b, a[2], a[3], v["tri"], a[0], a[1], v["prop"].get("niv", "")))
for k, v in T.items(): print("%-14s maintenant %6d avant %6d (caches %5d)" % (k, *v))
