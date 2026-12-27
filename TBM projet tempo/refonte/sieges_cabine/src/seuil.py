import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
O = MOI + "images/"; K = regarde((1.75, .10, -5.05), (.55, -.40, -5.45), .16)
S = charge(["FUSELAGE"], scene.OUVERT, lambda a, m: not a.startswith(("IMMAT", "GPU_CABLE", "CABLE_PP", "WINDSHIELD"))); im, Q, X = rend(S, K, 1200, 700, O + "seuil_porte.png", x2=1, cle=(.75, .45, .35), force=.45, expo=1.5, fond=(1, 0, 1))
A = np.asarray(im).astype(int); jaune = (A[..., 0] > A[..., 2] + 45) & (A[..., 0] > 90) & (A[..., 1] > 60) & (A[..., 1] < A[..., 0]); q = Q.reshape(A.shape[:2]); print({(S[k]["noeud"], S[k]["mat"]): int((q[jaune] == k).sum()) for k in np.unique(q[jaune]) if k >= 0}); ys, xs = np.nonzero(jaune & (xs_ := np.indices(q.shape)[0]) .astype(bool)); print("boite", xs.min(), xs.max(), ys.min(), ys.max())
m = (A[..., 0] > 200) & (A[..., 1] < 60) & (A[..., 2] > 200); print("fond visible (jour) :", int(m.sum()))
tri = np.concatenate([s["V"] for s in S]); t = X[..., 0].astype(int).reshape(A.shape[:2]); u, v = X[..., 1].reshape(A.shape[:2]), X[..., 2].reshape(A.shape[:2]); k = [i for i, s in enumerate(S) if s["noeud"] == "FUSELAGE_MESH" and s["mat"] == "TBM960_OUVRANTS"][0]
for nom, (x0, x1, y0, y1) in dict(lisere=(115, 690, 255, 356)).items():
    g = jaune & (q == k); h = np.zeros_like(g); h[y0:y1, x0:x1] = True; g &= h; T0 = t[g]; w = np.c_[1 - u[g] - v[g], u[g], v[g]]; p = np.einsum("pk,pkc->pc", w, tri[T0]); print(nom, "px", g.sum(), "de", p.min(0).round(3), "a", p.max(0).round(3), "triangles", len(np.unique(T0)))
    d = [i for i, s in enumerate(S) if s["noeud"] == "CABINE_MESH"][0]
