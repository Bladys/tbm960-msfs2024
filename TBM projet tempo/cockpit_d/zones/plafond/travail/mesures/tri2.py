"""Triangulation de la bande haute entre 07b (avion de 2025) et F-HAHF, cameras calees chacune sur la plaque."""
import sys, io, contextlib, runpy, math, numpy as np
MD = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"; sys.path.insert(0, MD); sys.argv = ["x"]
b = io.StringIO()
with contextlib.redirect_stdout(b):
    import bande2 as B2; H = runpy.run_path(MD + "haf2.py", run_name="h")
from bande07b import PT0, TT, q, proj, PL, W
from scipy.optimize import least_squares
rod, cam2 = H["rod"], H["cam2"]
# camera F-HAHF recalee sur la plaque seule, avec les places de colonnes et de rangees de 07ab
p = np.load(W + "cam07ab.npy"); cb = p[7:14]; hT = p[14]
sans = [n for n, _, _ in H["PT"] if n.startswith(("b ", "S2", "e "))]; qh, c = H["cale"](H["PT"], sans=sans, n=40); X = np.array([a[1] for a in H["PT"] if a[0] not in sans]); Z = np.array([a[2] for a in H["PT"] if a[0] not in sans], float); print("F-HAHF plaque seule : ecart type %.2f px" % (cam2(qh, X) - Z).std(), qh.round(2).tolist()); np.save(MD + "haf3.npy", qh)
# rayons dans le repere de la plaque (mm)
def loc(P): d = (np.asarray(P, float) - np.array(PL.o)) * 25.4; return np.array([d @ PL.u, d @ PL.v, d @ PL.n])
def pH(X): X = np.asarray(X, float); return np.array(PL.p(*X))
def tri(z7, zh):
    f = lambda x: np.r_[proj(cb, pH(x)[None])[0] - q(*z7), (cam2(qh, x) - zh)[0] / 2.0]; s = least_squares(f, [50, 125, 0]); return s.x, s.fun
P_ = dict(haut_d=(PT0["cadre_haut_droit"], (635, 378)), bas_d=(PT0["cadre_bas_droit"], (612.4, 460)), S2_haut=(PT0["sep_haut"], (460, 367)), S2_bas=(PT0["sep_bas"], (444.4, 423)), tete_LDG=(TT["LDG"], (486, 369)), tete_RUD=(TT["RUD"], (407.4, 354)))
R_ = {}
for k, (a, z) in P_.items(): x, r = tri(a, np.array(z)); R_[k] = x; print("%-9s plaque u %.1f v %.1f n %.1f   reste %s" % (k, *x, np.round(r, 1)))
d = R_["haut_d"] - R_["bas_d"]; print("montant droit : longueur %.1f, inclinaison sur la plaque %.1f deg" % (np.linalg.norm(d), math.degrees(math.atan2(-d[2], d[1]))))
d = R_["S2_haut"] - R_["S2_bas"]; print("separation : longueur %.1f, inclinaison %.1f deg" % (np.linalg.norm(d), math.degrees(math.atan2(-d[2], d[1]))))
print("camera 07b (plaque)", loc(cb[:3]).round(0), " F-HAHF", qh[:3].round(0))
