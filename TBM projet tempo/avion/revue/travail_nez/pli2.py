import numpy as np, sys
from gl import G
g = G("TBM960_CAPOT_LOD0.gltf"); I = .0254
P_, N_, F_, U_ = [], [], [], []; o = 0
for m in g.j["meshes"][:2]:
    for p in m["primitives"]:
        a = p["attributes"]; P = g.acc(a["POSITION"]) / I; N = g.acc(a["NORMAL"]).astype(float); N /= np.linalg.norm(N, axis=1)[:, None]; F = g.acc(p["indices"]).reshape(-1, 3).astype(int); P_.append(P); N_.append(N); F_.append(F + o); U_.append(g.acc(a["TEXCOORD_0"])); o += len(P)
P, N, F, U = map(np.concatenate, (P_, N_, F_, U_)); print(P.shape, F.shape)
for c in (1, -1):
  for a in (-26.0, -44.5, -53.85, -62.85, -68.0):
    m = (np.abs(P[:, 2] - a) < 1.6) & (P[:, 0] * c > 12) & (P[:, 1] > -17.2) & (P[:, 1] < -11.4) & (N[:, 0] * c > .3); i = np.nonzero(m)[0]; i = i[np.argsort(-P[i, 1])]
    print("cote", c, "a", a, "sommets", len(i)); print("   " + " ".join("%.2f(x%.2f,a%.1f):%.0f" % (P[k, 1], P[k, 0] * c, P[k, 2], np.degrees(np.arctan2(N[k, 1], N[k, 0] * c))) for k in i)[:1700])
print("=== rang V sans filtre")
for c in (1, -1):
  for a in (-20.0, -26.0, -34.0, -44.5, -53.85, -62.85, -68.8, -72.5):
    m = (np.abs(P[:, 2] - a) < 1.6) & (P[:, 0] * c > 12) & (P[:, 1] > -14.31) & (P[:, 1] < -13.95) if a < -33 else (np.abs(P[:, 2] - a) < 1.3) & (P[:, 0] * c > 12) & (N[:, 0] * c <= .3) & (P[:, 1] > -14.4) & (P[:, 1] < -11.3)
    i = np.nonzero(m)[0]; print("cote", c, "a", a, " ".join("(%.2f %.2f %.1f) n %.2f %.2f %.2f uv %.4f %.4f |" % (*P[k], N[k, 0] * c, N[k, 1], N[k, 2], *U[k]) for k in i[:9]))
