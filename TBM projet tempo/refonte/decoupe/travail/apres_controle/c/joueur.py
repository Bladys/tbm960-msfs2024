# places realistes d'un joueur, a 4 cm au moins de toute face : tete du pilote et du copilote, passagers, allee, et dehors devant les portes
import json, sys, gc
from libre import *
from zoom import scenes
from campagne import ETATS
def places(etat):
    r = np.random.default_rng(3); L = []
    for x in (.32, -.32):
        L.append(("siege_pilote" if x > 0 else "siege_copilote", (x, .566, -3.619)))
        for _ in range(14): L.append(("tete_" + ("pil" if x > 0 else "cop"), (x + r.uniform(-.2,.2), .566 + r.uniform(-.15,.1), -3.619 + r.uniform(-.25,.2))))
    for _ in range(36): L.append(("cabine", (r.uniform(-.35,.35), r.uniform(.3,.65), r.uniform(-6.4,-4.0))))
    if etat != "ferme":
        for lab, z0, z1, s in (("porte_pil", -3.7, -2.8, 1), ("porte_cab", -6.1, -5.0, 1), ("soute", -2.5, -1.7, 1), ("issue", -5.0, -4.2, -1)):
            for _ in range(12): L.append(("dehors_" + lab, (s * r.uniform(.85,2.0), r.uniform(-.1,.9), r.uniform(z0,z1))))
    return L
def dirs(lab, e):
    if lab.startswith("dehors"):
        z = dict(porte_pil=-3.25, porte_cab=-5.5, soute=-2.1, issue=-4.6)[lab[7:]]; s = 1 if e[0] > 0 else -1
        c = np.array((s * .55, .15, z)); return [(c - e + np.array(o), .55) for o in ((0,0,0), (0,-.25,.25), (0,.25,-.25))]
    return [(d, 1.0) for d in ((0,-.15,1), (1,-.5,0), (-1,-.5,0), (.3,-.6,-1), (.02,-1,.1), (0,.2,-1), (1,.3,.3), (-1,.3,.3))]
for etat in sys.argv[1:]:
    r_, n_, rm = scenes(etat)
    dd, dh = atteignable(etat)
    occ = grille(Scene(refg(), ETATS[etat]))
    for it in range(3):
        g = occ.copy()
        for ax in range(3):
            for d in (1, -1): g |= np.roll(occ, d, ax)
        occ = g
    out = []; nv = 0; npl = 0; t0 = time.time() if "time" in dir() else None
    for lab, e in places(etat):
        e = np.array(e)
        if ou(occ, e) or not (ou(dd, e) or ou(dh, e)): continue
        npl += 1
        for d, tan in dirs(lab, e):
            zm, ir = render(r_, e, d, tan, 640, 640, mask=rm)
            nv += 1
            if not np.isfinite(zm).any(): continue
            zn, _ = render(n_, e, d, tan, 640, 640, mask=~n_.blend)
            h = holes(zm, zn, .002); c = int(h.sum())
            if c <= 4: continue
            sky = int((h & ~np.isfinite(zn)).sum())
            ids, cnt = np.unique(ir[h], return_counts=True); j = ids[np.argmax(cnt)]
            out.append(dict(etat=etat, lab=lab, eye=[round(float(v),3) for v in e], look=[round(float(v),3) for v in d], tan=tan, px=c, ciel=sky, noeud=str(r_.node[j]), pt=r_.X[j].mean(0).round(3).tolist()))
    json.dump(out, open("joueur_%s.json" % etat, "w"))
    import collections
    print(etat, "places", npl, "vues", nv, "trouees", len(out), "avec ciel > 4 px", sum(1 for o in out if o["ciel"] > 4))
    print("   par lieu (vues avec ciel):", collections.Counter(o["lab"] for o in out if o["ciel"] > 4))
    for o in sorted(out, key=lambda o: -o["ciel"])[:14]: print("   ", o["lab"], o["eye"], "px", o["px"], "ciel", o["ciel"], o["noeud"], o["pt"], flush=True)
    del dd, dh, occ, g; gc.collect()
