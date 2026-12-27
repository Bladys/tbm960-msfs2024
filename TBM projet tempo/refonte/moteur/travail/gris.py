import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
S = [s for s in charge_pbr(["CAPOT", "MOTEUR"], pose_porte(3.33, 0))]; c = V(20.9, 10.55, 67.5)
for s in S:
    d = np.linalg.norm(s["V"].mean(1) - c, axis=1); k = np.nonzero(d < 2.2 * IN)[0]
    if not len(k): continue
    uv = s["UV"][k].mean(1); a = tex(s["alb"], uv); o = tex(s["orm"], uv); w = np.linalg.norm(np.cross(s["V"][k][:, 1] - s["V"][k][:, 0], s["V"][k][:, 2] - s["V"][k][:, 0]), axis=1); b = a.min(1) > .72
    if b.any(): print(s["noeud"], s["mat"], "faces blanches", b.sum(), "| occlusion 10e/50e/90e centile", np.round(np.percentile(o[b, 0], (10, 50, 90)), 2), "rugosite", np.round(np.median(o[b, 1]), 2), "metal", np.round(np.median(o[b, 2]), 2), "| part de surface avec occlusion < 0,35 : %.0f %%" % (100 * w[b][o[b, 0] < .35].sum() / w[b].sum()))
# image de la carte d'occlusion et de la couleur, vues sur la piece
K = regarde(V(34, 12.5, 62), V(20.7, 10.5, 67.3), .15); T_ = [s for s in S]
def canal(S, i):
    R = []
    for s in S: q = dict(s); R.append(q)
    return R
tri = np.concatenate([s["V"] for s in S]); deb = np.cumsum([0] + [len(s["V"]) for s in S]); X = scene.lance(tri, K, 640, 480, "g"); t = X[..., 0].astype(int); ok = t >= 0; T0 = t[ok]; u, v = X[..., 1][ok], X[..., 2][ok]; w = np.c_[1 - u - v, u, v]; pc = np.searchsorted(deb, T0, "right") - 1; A = np.zeros((480, 640, 3)); O = A.copy(); a_, o_ = np.zeros((len(T0), 3)), np.zeros((len(T0), 3))
for p in np.unique(pc):
    m = pc == p; s = S[p]; uv = np.einsum("pk,pkc->pc", w[m], s["UV"][T0[m] - deb[p]]); a_[m] = tex(s["alb"], uv); o_[m] = tex(s["orm"], uv)
A[ok] = a_; P = [A]
for i in range(3): O = np.zeros((480, 640, 3)); O[ok] = o_[:, i:i + 1]; P.append(O)
cote_a_cote([Image.fromarray((p * 255).astype(np.uint8)) for p in P], 420, "gris_cartes.png", ["couleur", "occlusion", "rugosite", "metal"])
