S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("np.where((P[:, 1] > 17.0) & (P[:, 2] > -141.5), REL(P)[2] + 2.6, 9.0), 0)]","np.where((P[:, 1] > 17.0) & (P[:, 2] > -141.5) & (fond_pm(qv(P)[0]) < .01), REL(P)[2] + 2.6, 9.0), 0)]")
r("np.where(np.abs(bosse_pm(P, REL(P))) > .01, .85,","np.where(np.abs(bosse_pm(P, REL(P))) > .01, .70,")
i=t.index("    for c in range(3): j = I[F_[:, c]]; u = np.nonzero(f & (j >= 0))[0]"); j=t.index("\n    return N_.reshape(-1, 3) @ R.T",i)
t=t[:j]+'''
    k = np.nonzero((V[:, 1] > 15.6) & (V[:, 2] > -140.5) & (r[2] < -1.25) & (np.abs(f_haut(V, 1)) < .012))[0]; J = np.full(len(V), -1); J[k] = np.arange(len(k)); G = np.stack([f_haut(V[k] + e, 1) - f_haut(V[k] - e, 1) for e in np.eye(3) * .035], 1); G = _n2(G)          # montant oblique et prise de main : pente exacte de la surface, que la reduction ne froisse pas
    for c in range(3): j = J[F_[:, c]]; u = np.nonzero(j >= 0)[0]; g = G[j[u]]; w = lisse_((N_[u, c] * g).sum(1), .80, .94)[:, None]; N_[u, c] = _n2(N_[u, c] * (1 - w) + g * w)'''+t[j:]
open(f,"w",encoding="utf-8",newline="\n").write(t)
f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/outils/coin.py"; t=open(f,encoding="utf-8").read()
r("n_ += 1; vu += not ok","n_ += 1; vu += not ok; (lieux.append((P[t] * np.array(w)[:, None]).sum(0)) if not ok else None)")
r("        E = hb(oe) * IN; r = []","        E = hb(oe) * IN; r = []; lieux = []")
r('            r.append("gaches vues %d / %d points" % (vu, n_))','            r.append("gaches vues %d / %d points %s" % (vu, n_, "" if not lieux else "entre %s et %s, milieu %s" % tuple(np.round(q, 2).tolist() for q in (np.min(lieux, 0), np.max(lieux, 0), np.median(lieux, 0)))))')
r("p = Vector((P[t[0]] * (1 - u) + P[t[1]] * u * (1 - v) + P[t[2]] * u * v).tolist()) * IN;","p = P[t[0]] * (1 - u) + P[t[1]] * u * (1 - v) + P[t[2]] * u * v; A_ = DE.ARC_PULL if 'PULL' in et.name else DE.ARC_HOLD if 'HOLD' in et.name else None\n                if A_ is not None and not dans(A_, p): continue          # le decalque est un rectangle transparent : seul l'arc compte\n                p = Vector(p.tolist()) * IN;")
r('            r.append("%s cachee','            n_ = max(n_, 1); r.append("%s cachee')
r("for t in F_[rg.choice(len(F_), 500,","for t in F_[rg.choice(len(F_), 1500,")
r('if "rayons" in O: ','''def dans(A_, p):
    """point p (Blender ou H) sur l'arc de l'etiquette A_ : ses axes sont retrouves par la distance a son centre"""
    q = REPH(p); r_, t_ = math.hypot(q[1] - A_["c"][1], q[2] - A_["c"][0]), math.degrees(math.atan2(q[1] - A_["c"][1], q[2] - A_["c"][0])); return A_["r"][0] <= r_ <= A_["r"][1] and A_["t"][0] <= t_ <= A_["t"][1]


if "rayons" in O: ''')
open(f,"w",encoding="utf-8",newline="\n").write(t)
