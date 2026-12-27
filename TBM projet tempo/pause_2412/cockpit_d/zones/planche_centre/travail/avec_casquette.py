# -*- coding: utf-8 -*-
"""avec_casquette.py : ma zone et la casquette de la zone coque (surfaces de coque/travail/nappes.npz, lecture seule) : croisements avec la structure, vues du coin."""
import sys, types, json, numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
import essai as ES, construit as CN, repere as R
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz"); I = json.loads(z["info"].tobytes().decode()); K = [k for k, n in enumerate(I) if n["noeud"] == "COQ_CASQUETTE" and "%d_b_v" % k in z.files]; print("nappes casquette", K, [I[k]["ile"] for k in K])
CN.HAUTES = False; CN.construit(); L = [o for o in ES.OBJ if o.ou == "BAS"]
v, f, m = [], [], []
for k in K:
    V, Q = z["%d_b_v" % k], z["%d_b_q" % k]; n0 = sum(len(q) for q in v); v.append(V); f += [tuple(int(i) + n0 for i in (q if len(set(q.tolist())) == 4 else dict.fromkeys(q.tolist()))) for q in Q]
C = types.SimpleNamespace(v=np.concatenate(v), f=f, m=["noir_mat"] * len(f), uv=None); ES.MA.F["casq"] = ((96, 82, 60),) + tuple(ES.MA.F["noir_mat"][1:]); C.m = ["casq"] * len(f); co = ES.Obj("COQ_CASQUETTE", C, np.eye(4), "VOISIN")
# croisements structure / casquette : segments contre triangles
def tri(o):
    V = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]; return np.array([(V[g[0]], V[g[k]], V[g[k + 1]]) for g in o.piece.f for k in range(1, len(g) - 1)])
def croise(A, B):
    """nombre d'aretes de A qui percent un triangle de B, et de B qui percent un triangle de A"""
    def un(A, B):
        S0 = np.concatenate([A[:, 0], A[:, 1], A[:, 2]]); S1 = np.concatenate([A[:, 1], A[:, 2], A[:, 0]]); r = []
        for i in range(0, len(S0), 400):
            o = S0[i:i + 400, None]; d = S1[i:i + 400, None] - o; e1, e2 = (B[:, 1] - B[:, 0])[None], (B[:, 2] - B[:, 0])[None]; p = np.cross(d, e2); det = (e1 * p).sum(-1); ok = np.abs(det) > 1e-12; iv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - B[None, :, 0]; u = (s * p).sum(-1) * iv; q = np.cross(s, e1); w = (d * q).sum(-1) * iv; t = (e2 * q).sum(-1) * iv; h = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-6) & (t < 1 - 1e-6); ii, jj = np.nonzero(h); r += [(S0[i + a] + t[a, b] * (S1[i + a] - S0[i + a])) for a, b in zip(ii, jj)]
        return r
    return un(A, B) + un(B, A)
TC = tri(co)
for o in L:
    if o.name.startswith(("PLANCHE_", "DRO_012", "CEN_001_FIXE", "GAU_005", "CEN_GMC711", "GAU_007")) and not o.name.endswith(("_LUM", "_VERRE")):
        T = tri(o); T = T[(T[:, :, 1].max(1) > 16.5)]
        if len(T):
            X = croise(T, TC)
            if X: X = np.array(X); print("%-26s %3d croisements, de %s a %s" % (o.name, len(X), np.round(X.min(0), 2).tolist(), np.round(X.max(0), 2).tolist()))
            else: print("%-26s aucun croisement" % o.name)
V = [o for o in L if ES.noir(o)] + [co]; d = ES.ICI + "../travail/images/"
if "vues" in sys.argv:
    for n, o, c in (("bas_g", (14.0, 15.0, -128.0), 18.8), ("bas_d", (-14.0, 15.0, -128.0), -18.8), ("bas_c", (6.0, 13.0, -131.0), 18.8), ("bas_p", (18.0, 13.0, -127.0), 18.8)): ES.rend(V, o, (c, 18.1, -112.8), 11, d + "k_%s.jpg" % n, taille=(900, 570))
    from PIL import Image; I_ = [Image.open(d + "k_%s.jpg" % n) for n in ("bas_g", "bas_d", "bas_c", "bas_p")]; W = Image.new("RGB", (1800, 1140)); [W.paste(i, (900 * (k % 2), 570 * (k // 2))) for k, i in enumerate(I_)]; W.save(d + "k_bas.jpg", quality=92)
if "yeux" in sys.argv:
    from PIL import Image; T_ = []; n = 0
    for c in (18.8, -18.8):
        for i, dl in enumerate([(0, 0, 0), (0, -7.9, 0), (0, 0, 7.9), (0, -7.9, 7.9)]):
            for s in (1, -1):
                o = (s * 11.4 + dl[0], 25.2 + dl[1], -135 + dl[2]); f = d + "y_%d.jpg" % n; n += 1; ES.rend(V, o, (c, 18.0, -112.8), 9, f, taille=(450, 285)); T_.append(f)
    W = Image.new("RGB", (1800, 1140)); [W.paste(Image.open(f), (450 * (k % 4), 285 * (k // 4))) for k, f in enumerate(T_)]; W.save(d + "k_yeux.jpg", quality=92)
