# quelles pieces montrent leur dos ?  envers.py <avant|forme>   rayons depuis les yeux des quatre passagers et deux vues de pres : premiere face touchee, vue de dos ou non, par piece
import json, sys, numpy as np
E = sys.argv[1]; P, NO, MA = [], [], []
if E.startswith("export:"):                                # modele exporte (faces cachees deja otees), par matiere
    import os; d = E[7:]; j = json.load(open(d, encoding="utf-8")); bb = open(d[:-4] + "bin", "rb").read(); T_ = {5126: "f4", 5123: "u2", 5125: "u4", 5121: "u1", 5122: "i2"}
    def acc(i, n): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype(T_[a["componentType"]]); st = v.get("byteStride", t.itemsize * n); o = v.get("byteOffset", 0) + a.get("byteOffset", 0); return np.ndarray((a["count"], n), t, bb, o, (st, t.itemsize))
    for me in j["meshes"]:
        for p in me["primitives"]:
            X = acc(p["attributes"]["POSITION"], 3).astype(np.float32); I = acc(p["indices"], 1)[:, 0].astype(int); q = p.get("extras", {}).get("ASOBO_primitive", {}); a = q.get("StartIndex", 0); I = I[a:a + 3 * q.get("PrimitiveCount", len(I) // 3)].reshape(-1, 3) + q.get("BaseVertexIndex", 0); P.append(X[I]); NO += [j["materials"][p["material"]]["name"]] * len(I)
for m in () if E.startswith("export:") else ("sieges", "cabine_meubles", "escalier"): Z = np.load("refonte/porte6/atelier_mobilier/fus/%s_%s.npz" % (E, m)); K = json.loads(str(Z["K"])); P.append(Z["P"].astype(np.float32)); NO += [K[i]["noeud"] + "/" + K[i]["mat"] for i in Z["I"]]
P = np.concatenate(P); NO = np.array(NO); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a2 = np.linalg.norm(n, axis=1); L = {}
yeux = [((.30, .47, -4.35), (.27, -.03, -5.85)), ((-.30, .47, -4.35), (-.27, -.03, -5.85)), ((.02, .5, -5.0), (.33, -.05, -4.45)), ((-.02, .5, -5.0), (-.33, -.05, -4.45)), ((.25, .52, -5.75), (.0, -.3, -4.9)), ((-.25, .52, -5.75), (.45, -.1, -5.0)), ((.1, .25, -5.35), (.35, -.02, -5.87)), ((.15, .2, -4.0 - .95), (.40, -.03, -4.45))]
W, H = 480, 320
for o, c in yeux:
    o, c = np.array(o, float), np.array(c, float); f = (c - o) / np.linalg.norm(c - o); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); q = P - o; x, y, z = q @ r, q @ u, q @ f; ok = (z > .03).all(1); fo = W / 2 / .75; sx, sy = W / 2 + fo * x[ok] / z[ok], H / 2 - fo * y[ok] / z[ok]; iz = 1 / z[ok]; id_ = np.where(ok)[0]; Zb = np.zeros((H, W)); I = -np.ones((H, W), int)
    b = np.stack([np.floor(sx.min(1)), np.ceil(sx.max(1)), np.floor(sy.min(1)), np.ceil(sy.max(1))], 1).clip([0, 0, 0, 0], [W, W, H, H]).astype(int); go = (b[:, 1] > b[:, 0]) & (b[:, 3] > b[:, 2])
    for t in np.where(go)[0]:
        X, Y = np.meshgrid(np.arange(b[t, 0], b[t, 1]) + .5, np.arange(b[t, 2], b[t, 3]) + .5); X0, X1, X2 = sx[t]; Y0, Y1, Y2 = sy[t]; d = (X1 - X0) * (Y2 - Y0) - (X2 - X0) * (Y1 - Y0)
        if abs(d) < 1e-9: continue
        w1 = ((X - X0) * (Y2 - Y0) - (X2 - X0) * (Y - Y0)) / d; w2 = ((X1 - X0) * (Y - Y0) - (X - X0) * (Y1 - Y0)) / d; w0 = 1 - w1 - w2; z_ = w0 * iz[t, 0] + w1 * iz[t, 1] + w2 * iz[t, 2]; s = np.s_[b[t, 2]:b[t, 3], b[t, 0]:b[t, 1]]; k = (w0 >= 0) & (w1 >= 0) & (w2 >= 0) & (z_ > Zb[s]); Zb[s] = np.where(k, z_, Zb[s]); I[s] = np.where(k, id_[t], I[s])
    v = I[I >= 0]; dos = ((o - P[v, 0]) * n[v]).sum(1) < 0
    if "-ou" in sys.argv:
        for w in np.unique(NO[v[dos]]): z = v[dos & (NO[v] == w)]; print("   oeil", np.round(o, 2), w, len(z), "de", np.round(P[z].reshape(-1, 3).min(0), 3), "a", np.round(P[z].reshape(-1, 3).max(0), 3))
    noms, inv = np.unique(NO[v], return_inverse=True); vu, do = np.bincount(inv), np.bincount(inv, dos)
    for a, b_, c_ in zip(noms, vu, do): e = L.setdefault(a, [0, 0]); e[0] += b_; e[1] += int(c_)
tot = sum(e[0] for e in L.values()); print("points vus", tot, "; de dos", sum(e[1] for e in L.values()))
for k, e in sorted(L.items(), key=lambda t: -t[1][1])[:14]:
    if e[1]: print("  %-52s vus %6d  de dos %6d  (%.1f %%)" % (k, *e, 100 * e[1] / e[0]))
