import json, numpy as np
from scipy.optimize import least_squares
from repere import *
from duo2 import modele
import grand as GR
w = json.load(open("grand.json")); W = {k: np.array(v) for k, v in w.items() if k not in ("pts", "sdp", "sd")}
S = GR.Sys("DEABF"); sel = [o for o in S.tot if o[1] == "F"]; P3 = np.array([w["pts"][o[0]] if o[0] in w["pts"] else modele(o[0], W) for o in sel]); q = np.array([o[2] for o in sel]); sg = np.array([o[3] for o in sel])
# les points du plafonnier dependent de F : on les ecarte ici
g = np.array([not o[0].startswith("pl_") for o in sel]); P3, q, sg = P3[g], q[g], sg[g]
C = {n: bord_vitre("VITRE_HUBLOT_" + n)[0] for n in PIX}
def res(v, brut=False, noms=PIX, sw=6., prior=.02):
    c, t = v[:11], v[11:]; r1 = (proj(c, P3) - q) / sg[:, None]; r2 = {n: dist(PIX[n], proj(c, h2p(t, C[n]))) for n in noms}
    if brut: return r1, r2
    # distance normale au contour : norme signee
    d = np.concatenate([np.linalg.norm(x, axis=1) for x in r2.values()]); r2v = np.concatenate([x for x in r2.values()]) / sw
    return np.r_[np.arctan(r1.ravel() / 3) * 3, (np.arctan(r2v / 4) * 4).ravel(), (c[6] - 3360) / 60, (c[7] - 2240) / 25, (c[8] - 3360) / 25, c[9] / .03, c[10] / .02, t[1] / prior, t[2] / prior, t[3] / .3]
def fit(noms, prior=.02):
    v0 = np.r_[W["F"], -.12, 0, 0, 0, 0, 0]; b = None
    for r0 in (-.15, 0, .15):
        v0[11] = r0; s = least_squares(lambda v: res(v, noms=noms, prior=prior), v0, x_scale=[1, 1, 1, .01, .01, .01, 30, 30, 30, .02, .02, .01, .01, .01, .3, .3, .3], max_nfev=500)
        if b is None or s.cost < b.cost: b = s
    r1, r2 = res(b.x, True, noms); J = b.jac; sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)))
    print("%-18s cout %.1f inclinaison %.2f deg +/- %.2f ; lacet %.2f, roulis %.2f ; dx %.2f dy %.2f+/-%.2f da %.2f+/-%.2f | planche rms %.2f sigma ;" % (",".join(noms), b.cost, np.degrees(b.x[11]), np.degrees(sd[11]), *np.degrees(b.x[12:14]), b.x[14], b.x[15], sd[15], b.x[16], sd[16], np.sqrt((r1 ** 2).mean())), {n: "%.1f px" % np.sqrt((np.linalg.norm(x, axis=1) ** 2).mean()) for n, x in r2.items()}); return b
if __name__ == "__main__":
    b = fit(list(PIX)); print("F", b.x[:11].round(3).tolist())
    for n in (["F1", "R1"], ["F2", "R2"], ["F1", "F2"], ["R1", "R2"]): fit(n)
    fit(list(PIX), .002)
    np.save("repere_F.npy", b.x)
