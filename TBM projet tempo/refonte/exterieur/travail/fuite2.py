import pickle, numpy as np
F = pickle.load(open("fuite_ferme.pkl", "rb")); O = pickle.load(open("fuite_ouvert.pkl", "rb")); np.set_printoptions(suppress=True)
assert (F["M"] == O["M"]).all(); kf, ko = F["k"].sum(1), O["k"].sum(1); dec = F["C"] == 1; vit = F["C"] == 2; n = sum(F["n"]); A = F["A"]; pc = F["pieces"]; M = F["M"]
vf = (kf > 0) | dec | vit; vo = (ko > 0) & ~vf; ja = ~vf & ~vo
T = {}
for i, (m, no, ma) in enumerate(pc):
    if m not in ("FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE"): continue
    g = M == i; T.setdefault((m, ma.replace("TBM960_", "")), np.zeros(6)); T[(m, ma.replace("TBM960_", ""))] += [vf[g].sum(), vo[g].sum(), ja[g].sum(), A[g & vf].sum(), A[g & vo].sum(), A[g & ja].sum()]
print("%-13s %-22s | triangles : vus ferme, vus ouvert, jamais | aire m2 : ferme, ouvert, jamais" % ("module", "matiere"))
for m in ("FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE"):
    s = np.zeros(6)
    for (a, b), v in sorted(T.items(), key=lambda e: -e[1][:3].sum()):
        if a == m: s += v; print("%-13s %-22s | %7d %7d %7d | %7.2f %7.2f %7.2f" % ((a, b) + tuple(v)))
    print("%-13s %-22s | %7d %7d %7d | %7.2f %7.2f %7.2f   total %d" % ((m, "TOTAL") + tuple(s) + (s[:3].sum(),)))
