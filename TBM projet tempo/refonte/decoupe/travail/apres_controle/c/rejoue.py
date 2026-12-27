# rejoue, sur le paquet tel qu'il est, toutes les vues ou le controleur avait trouve une face absente : joueur_*.json (places de joueur) et agrege.json (toutes places). python rejoue.py <nom>
import json, sys, collections
from zoom import *
V = collections.defaultdict(list)
for f, q in (("joueur_ferme", "joueur"), ("joueur_ouvert", "joueur"), ("joueur_a40", "joueur"), ("agrege", "toutes")):
    for o in json.load(open(f + ".json")): V[o["etat"]].append((q, o))
T = collections.Counter(); R = []
for e in V:
    r, n, rm = scenes(e)
    for q, o in V[e]:
        zm, ir = render(r, o["eye"], o["look"], o["tan"], 640, 640, mask=rm); zn, _ = render(n, o["eye"], o["look"], o["tan"], 640, 640, mask=~n.blend); h = holes(zm, zn, .002); c = int(h.sum()); s = int((h & ~np.isfinite(zn)).sum()); T[q, "vues"] += 1; T[q, "avant"] += o["px"]; T[q, "avant ciel"] += o["ciel"]; T[q, "apres"] += c; T[q, "apres ciel"] += s; T[q, "vues encore trouees (> 4 pixels)"] += c > 4
        R.append(dict(o, quoi=q, px2=c, ciel2=s))
    print(e, len(V[e]), "vues rejouees", flush=True)
for k, v in sorted(T.items()): print("REJOUE", *k, ":", v)
for o in sorted(R, key=lambda o: -o["px2"])[:15]:
    if o["px2"] > 4: print("   ", o["quoi"], o["etat"], o["lab"], o["eye"], "avant", o["px"], o["ciel"], "apres", o["px2"], o["ciel2"], o["noeud"], o["pt"])
json.dump(R, open("rejoue_%s.json" % sys.argv[1], "w"))
