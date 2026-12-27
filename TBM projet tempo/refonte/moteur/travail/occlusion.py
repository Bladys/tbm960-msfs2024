import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
S = charge_pbr(["CAPOT", "MOTEUR"], pose_porte(3.33, 3.33)); g = np.load(TR + "vus_tout.npz")
S2 = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); vus = {}; i_ = {}
for i, s in enumerate(S2): i_.setdefault((s["noeud"], s["mat"]), []).append(g["nv"][g["deb"][i]:g["deb"][i + 1]] > 0)
print("part de la surface VUE dont l'occlusion est presque noire (< 0,25) ; mediane"); tot = [0, 0]
for s in S:
    if not s["orm"]: continue
    w = np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1) / 2 / IN ** 2; o = np.mean([tex(s["orm"], np.einsum("k,pkc->pc", np.array(b), s["UV"]))[:, 0] for b in ((.34, .33, .33), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6))], 0); v = i_.get((s["noeud"], s["mat"]), [None])[0]
    if v is None or len(v) != len(w): print("?", s["noeud"], s["mat"]); continue
    a, b = (w * v).sum(), (w * v * (o < .25)).sum(); tot[0] += a; tot[1] += b; k = np.argsort(o[v]) if v.any() else []; c = np.cumsum(w[v][k]) if v.any() else [0]; print("%-26s %-12s surface vue %6.0f in2, dont noire %5.0f (%2.0f %%), mediane %.2f" % (s["noeud"], s["mat"][7:], a, b, 100 * b / max(a, 1e-9), o[v][k][np.searchsorted(c, c[-1] / 2)] if v.any() else 0))
print("total %.0f in2 vues, %.0f presque noires (%.0f %%)" % (tot[0], tot[1], 100 * tot[1] / tot[0]))
def carte(K, W, H):
    tri = np.concatenate([s["V"] for s in S]); deb = np.cumsum([0] + [len(s["V"]) for s in S]); X = scene.lance(tri, K, W, H, "o"); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; u, v = X[..., 1][ok], X[..., 2][ok]; w = np.c_[1 - u - v, u, v]; pc = np.searchsorted(deb, T0, "right") - 1; o = np.ones(len(T0))
    for p in np.unique(pc):
        m = pc == p; s = S[p]
        if s["orm"]: o[m] = tex(s["orm"], np.einsum("pk,pkc->pc", w[m], s["UV"][T0[m] - deb[p]]))[:, 0]
    I = np.zeros((H, W, 3)); I[...] = (.4, .6, .8); I[ok] = o[:, None]; I[ok] = np.where((o < .25)[:, None], np.array([.95, .15, .1]) * (.5 + o[:, None]), I[ok]); return Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8))
A = carte(regarde(V(66, 12, 50), V(12, 1, 51), .40), 1000, 760); B = carte(regarde(V(-66, 12, 50), V(-12, 1, 51), .40), 1000, 760); cote_a_cote([A, B], 620, "occlusion.png", ["occlusion cuite, cote gauche (rouge : presque noire, < 0,25)", "cote droit"])
