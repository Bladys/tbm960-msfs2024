import sys, json, time
from raster import *
from campagne import ETATS, ret
def places():
    r = np.random.default_rng(7); out = []
    for x in (.32, -.32):
        out.append(("poste", (x, .566, -3.619)))
        for _ in range(6): out.append(("poste_tete", (x + r.uniform(-.22,.22), .566 + r.uniform(-.2,.12), -3.619 + r.uniform(-.3,.3))))
    for z in (-4.35, -5.0, -5.7, -6.2):
        for x in (.25, -.25, 0): out.append(("passager", (x, .45, z)))
    return out
DIRS = [(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(.02,1,0),(.02,-1,0),(1,-.7,1),(-1,-.7,1),(1,-.7,-1),(-1,-.7,-1),(1,.6,1),(-1,.6,-1)]
tot = {}
for etat in sys.argv[1:]:
    ref = Scene(refg(), ETATS[etat]); new = Scene(newg(), ETATS[etat]); bad = []
    t0 = time.time()
    for k, (lab, e) in enumerate(places()):
        for d in DIRS:
            zm, ir = render(ref, e, d, 1.0, 560, 560, mask=ret)
            if not np.isfinite(zm).any(): continue
            zn, _ = render(new, e, d, 1.0, 560, 560, mask=~new.blend)
            h = holes(zm, zn, .002); c = int(h.sum())
            if c > 4:
                ids, cnt = np.unique(ir[h], return_counts=True); j = ids[np.argmax(cnt)]
                bad.append((etat, lab, [round(float(v),3) for v in e], d, c, str(ref.node[j]), str(ref.mat[j]), ref.X[j].mean(0).round(3).tolist()))
    print(etat, "vues depuis les sieges :", len(places()) * len(DIRS), "trouees (> 4 px) :", len(bad), "%.0f s" % (time.time()-t0), flush=True)
    for b in sorted(bad, key=lambda b: -b[4])[:25]: print("   ", b)
    json.dump(bad, open("yeux_%s.json" % etat, "w"))
