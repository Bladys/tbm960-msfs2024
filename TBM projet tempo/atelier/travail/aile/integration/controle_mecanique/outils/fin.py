# mouvement fin : croisements entre groupes differents touchant mes cinq modules, qui n'existent dans aucun des etats deja connus ; compare au nombre de couples au repos
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; P = [p for p in lit(A[0], COTE) if not p["nom"].startswith("ETIQ")]
E = [("train", dict(train=round(v, 3))) for v in np.arange(0, 1.0001, .02)] + [("train+roue", dict(train=round(v, 3), roue=.37)) for v in np.arange(0, 1.0001, .1)] + [("amorti", dict(amorti=round(v, 3))) for v in np.arange(0, 1.0001, .05)] + [("roue", dict(amorti=.8, roue=round(v, 3))) for v in np.arange(0, 1, .05)] + [("ail", dict(aileron=float(v), tab=t)) for v in np.arange(-20, 15.1, 2.5) for t in (-14, 0, 14)]
R = {}
for nom, et in E:
    pose(P, **et); LO = np.array([p["c"].min(0) for p in P]); HI = np.array([p["c"].max(0) for p in P])
    for i, p in enumerate(P):
        k = np.nonzero(((LO[i + 1:] <= HI[i]) & (HI[i + 1:] >= LO[i])).all(1))[0] + i + 1
        for j in k:
            r = P[j]
            if p["os"] == r["os"] or not (p["mod"] in MIENS or r["mod"] in MIENS): continue
            o = arbre(p).overlap(arbre(r))
            if o: R.setdefault((p["nom"], r["nom"]), []).append((nom, et, len(o)))
print("etats", len(E))
for (a, b), v in sorted(R.items(), key=lambda z: -max(q[2] for q in z[1])):
    w = max(v, key=lambda q: q[2]); print("%-28s x %-28s %3d etats, %4d couples au pire (%s) ; familles %s" % (a, b, len(v), w[2], ",".join("%s=%s" % q for q in w[1].items()), sorted({q[0] for q in v})))
