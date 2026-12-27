# -*- coding: utf-8 -*-
"""Grand calage + place du fuselage : les cinq photos, les appareils etalons, les points libres et les vitres du modele (repere H) ; t = passage H -> P"""
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix, hstack, vstack, csr_matrix
import grand as GR
from grand import *
from repere import PIX, bord_vitre, h2p, p2h, dist, PIV
import incruste as I
def contour(nom, k):
    L = bord_vitre(nom); return L[k]
V = {("F", "VITRE_HUBLOT_" + n): (q, 12.) for n, q in PIX.items()}
V[("D", "VITRE_DROITE")] = ([(4998, 612), (4870, 662), (4742, 752), (4670, 823), (4537, 995), (4470, 1095), (4320, 1290), (4220, 1423), (4103, 1573), (3990, 1700), (3975, 1753), (3987, 1812), (4020, 1903), (4070, 2020), (4120, 2083), (4220, 2100), (4470, 2150), (4737, 2200), (4998, 2247)], 12.)
V[("D", "VITRE_PILOTE")] = ([(638, 1624), (760, 1727), (874, 1820), (905, 1860), (903, 1924), (874, 2003), (824, 2074), (774, 2100), (531, 2141), (246, 2191), (3, 2233)], 12.)
V[("E", "VITRE_DROITE")] = ([(6716, 672), (6138, 710), (5871, 737), (5693, 772), (5493, 910), (5227, 1106), (4804, 1432), (4616, 1577)], 20.)
V[("A", "VITRE_DROITE")] = ([(5460, 1277), (5346, 1371), (5217, 1471), (5160, 1524), (5143, 1574), (5150, 1653), (5174, 1746), (5246, 2003), (5296, 2067), (5431, 2117), (5603, 2189), (5817, 2267), (5991, 2331)], 12.)
CT = {}
for (im, nom) in V:
    if nom not in CT: CT[nom] = bord_vitre(nom)[0]
class Sys2(GR.Sys):
    def __init__(s, cams="DEABF", clefs=None):
        super().__init__(cams); s.K = [k for k in V if clefs is None or k in clefs]; s.nv = sum(len(V[k][0]) for k in s.K)
    def res2(s, v, brut=False):
        n = s.nt + 3 * len(s.lib); r1 = s.res(v[:n]); t = v[n:]; w = s.dep(v[:n]); o = []
        for k in s.K: o.append(dist(V[k][0], proj(w[k[0]], h2p(t, CT[k[1]]))) / (1 if brut else V[k][1]))
        if brut: return {k: x for k, x in zip(s.K, o)}
        return np.r_[r1, np.arctan(np.concatenate(o).ravel() / 3) * 3, t[1] / .02, t[2] / .02, t[3] / .3]
    def creux2(s, n1):
        J = s.creux(n1).tocsr(); n = s.nt + 3 * len(s.lib); A = lil_matrix((2 * s.nv + 3, n + 6), dtype=np.int8); i = 0
        for k in s.K:
            m = 2 * len(V[k][0]); c = s.cams.index(k[0]) * 11; A[i:i + m, c:c + 11] = 1; A[i:i + m, n:] = 1; i += m
        A[i:, n:] = 1; J = hstack([J, csr_matrix((J.shape[0], 6), dtype=np.int8)]); return vstack([J, A.tocsr()]).tolil()
def charge_v(s, f="grand.json"):
    w = json.load(open(f)); v = [np.ravel(w[k]) for k in s.cams] + [np.ravel(w[k]) for k, _ in STRUCT]; return np.concatenate(v + [np.ravel(w["pts"][k]) for k in s.lib]), w
def solve(clefs=None, t0=None, dit=True):
    s = Sys2(clefs=clefs); v0, w0 = charge_v(s); t0 = np.load("repere_F.npy")[11:] if t0 is None else t0; v = np.r_[v0, t0]; n1 = len(s.res(v0)); J = s.creux2(n1)
    xs = np.maximum(np.abs(v), 1e-2); q = least_squares(s.res2, v, jac_sparsity=J, x_scale="jac", max_nfev=60, tr_solver="lsmr"); v = q.x; n = s.nt + 3 * len(s.lib); t = v[n:]
    H = (q.jac.T @ q.jac).toarray(); C = np.linalg.pinv(H); sd = np.sqrt(np.diag(C)); r = s.res(v[:n], True); b = s.res2(v, True)
    print("cout %.1f nfev %d | rms" % (q.cost, q.nfev), {k: round(float(np.sqrt((r[s.im == k] ** 2).mean())), 2) for k in s.cams}, "| vitres", {k[0] + ":" + k[1][6:]: round(float(np.sqrt((x ** 2).sum(1).mean())), 1) for k, x in b.items()})
    print("   t : inclinaison %.2f+/-%.2f lacet %.2f roulis %.2f | dx %.2f dy %.2f+/-%.2f da %.2f+/-%.2f" % (np.degrees(t[0]), np.degrees(sd[n]), *np.degrees(t[1:3]), t[3], t[4], sd[n + 4], t[5], sd[n + 5]), flush=True); return s, v, sd, n
if __name__ == "__main__":
    s, v, sd, n = solve(); w = s.dep(v[:n]); o = {k: np.asarray(w[k]).tolist() for k in list(s.cams) + [k for k, _ in STRUCT]}; o["pts"] = {k: v[s.nt + 3 * i:s.nt + 3 * i + 3].tolist() for i, k in enumerate(s.lib)}; o["sdp"] = {k: sd[s.nt + 3 * i:s.nt + 3 * i + 3].tolist() for i, k in enumerate(s.lib)}; o["t"] = v[n:].tolist(); o["sdt"] = sd[n:].tolist(); json.dump(o, open("grand2.json", "w"), indent=0)
    K = list(V)
    for nom, cl in (("sans F", [k for k in K if k[0] != "F"]), ("F seule", [k for k in K if k[0] == "F"]), ("D seule", [k for k in K if k[0] == "D"])): print(nom); solve(cl, v[n:])
