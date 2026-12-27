import json, gc
from zoom import *
from campagne import cameras, ETATS
out = []
for etat in ETATS:
    bon = json.load(open("bon_%s.json" % etat)); C = cameras(np.random.default_rng(100 + list(ETATS).index(etat)), 230)
    vues = []
    for lab, k, c in bon:
        e = np.array(C[k][1], float)
        if lab in ("cabine",) and e[2] > -2.9: continue      # derriere la planche de bord : pas une place de joueur
        vues.append((lab, e, C[k][2], C[k][3]))
    if etat in ("ferme", "ouvert"):
        for lab, e, d, c, pt in json.load(open("yeuxv_%s.json" % etat)): vues.append((lab, np.array(e), d, 1.0))
    for lab, e, d, tan in vues:
        r, n, rm = scenes(etat)
        zm, ir = render(r, e, d, tan, 700, 700, mask=rm); zn, _ = render(n, e, d, tan, 700, 700, mask=~n.blend)
        h = holes(zm, zn, .002); c = int(h.sum())
        if c <= 4: continue
        sky = int((h & ~np.isfinite(zn)).sum())
        ids, cnt = np.unique(ir[h], return_counts=True); j = ids[np.argmax(cnt)]
        out.append(dict(etat=etat, lab=lab, eye=[round(float(v),3) for v in e], look=[round(float(v),3) for v in d], tan=tan, px=c, ciel=sky, noeud=str(r.node[j]), mat=str(r.mat[j]), pt=r.X[j].mean(0).round(3).tolist()))
    print(etat, len(vues), "vues ;", sum(1 for o in out if o["etat"] == etat), "trouees ;", sum(1 for o in out if o["etat"] == etat and o["ciel"] > 4), "avec du ciel", flush=True)
json.dump(out, open("agrege.json", "w"))
print("--- par ciel")
for o in sorted(out, key=lambda o: -o["ciel"])[:30]: print(o["etat"], o["lab"], o["eye"], "px", o["px"], "ciel", o["ciel"], o["noeud"], o["mat"], o["pt"])
print("--- par px")
for o in sorted(out, key=lambda o: -o["px"])[:25]: print(o["etat"], o["lab"], o["eye"], "px", o["px"], "ciel", o["ciel"], o["noeud"], o["mat"], o["pt"])
