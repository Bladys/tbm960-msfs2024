import pickle, numpy as np
F = pickle.load(open("fuite_ferme.pkl", "rb")); O = pickle.load(open("fuite_ouvert.pkl", "rb")); V = np.load("dedans.npy"); kf, ko = F["k"].sum(1), O["k"].sum(1); C = F["C"]; A = F["A"]; pc = F["pieces"]; M = F["M"]
fus = np.array([p[0] == "FUSELAGE" for p in pc])[M]; ded = np.zeros(len(M), bool); assert fus.sum() == len(V); ded[fus] = V > 0
vf = (kf > 0) | (C > 0); vo = (ko > 0) & ~vf; vd = ded & ~vf & ~vo; ja = ~vf & ~vo & ~vd; cl = np.where(vf, 0, np.where(vo, 1, np.where(vd, 2, 3)))
if __name__ == "__main__":
    print("FUSELAGE : dehors ferme | dehors ouvert seulement | dedans seulement | jamais   (triangles ; m2)")
    T = {}
    for i, (m, no, ma) in enumerate(pc):
        if m != "FUSELAGE": continue
        g = M == i; k = ma.replace("TBM960_", ""); T.setdefault(k, np.zeros((2, 4))); T[k] += [np.bincount(cl[g], minlength=4), np.bincount(cl[g], A[g], minlength=4)]
    s = 0
    for k, v in sorted(T.items(), key=lambda e: -e[1][0].sum()): s = s + v; print("%-24s %7d %7d %7d %7d  | %6.2f %6.2f %6.2f %6.2f" % ((k,) + tuple(v[0]) + tuple(v[1])))
    print("%-24s %7d %7d %7d %7d  | %6.2f %6.2f %6.2f %6.2f" % (("TOTAL",) + tuple(s[0]) + tuple(s[1])))
    # par noeud, les triangles jamais vus
    N = {}
    for i, (m, no, ma) in enumerate(pc):
        if m in ("FUSELAGE", "CAPOT", "AILE_GAUCHE"): g = M == i; N.setdefault((m, no, ma.replace("TBM960_", "")), [0, 0]); N[(m, no, ma.replace("TBM960_", ""))][0] += int((cl[g] == 3).sum()); N[(m, no, ma.replace("TBM960_", ""))][1] += int(g.sum())
    print("jamais vus, par noeud :")
    for k, v in sorted(N.items(), key=lambda e: -e[1][0])[:32]: print("   %6d sur %6d  %s" % (v[0], v[1], " / ".join(k)))
