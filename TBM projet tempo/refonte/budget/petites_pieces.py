# -*- coding: utf-8 -*-
"""Vis, rivets, ecrous et autres morceaux separes de moins de 3 cm : combien, quels triangles, quels sommets, par module (niveau 0)."""
import sys; sys.argv = sys.argv[:1]; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/budget")
from composants import *
R = {}
for f in sorted(glob.glob(S + "TBM960_*/model/*_LOD0.gltf")):
    m = os.path.basename(f)[7:-10]; d = os.path.basename(os.path.dirname(os.path.dirname(f)))[7:]; j, acc = lit(d) if len(glob.glob(S + "TBM960_%s/model/*_LOD0.gltf" % d)) == 1 else (None, None)
    if j is None or m in ("COCKPIT", "CALES_ZONES"): continue
    mat = [x["name"] for x in j["materials"]]; tot = pt = ps = ns = st = 0
    for n in j["nodes"]:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            if any(z in mat[p["material"]] for z in ("COLLISION", "CLIC", "ETIQUETTES", "Registration")): continue
            P = acc(p["attributes"]["POSITION"]).astype(float); I = acc(p["indices"]).ravel().astype(int).reshape(-1, 3); tot += len(I); st += len(np.unique(I))
            u, inv = np.unique(np.round(P / 5e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel()[I]; e = np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]]]); nc, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2), directed=False)
            U = u * 5e-5; mi = np.full((nc, 3), 9e9); ma = -mi; np.minimum.at(mi, lab, U); np.maximum.at(ma, lab, U); g = (ma - mi).max(1); lt = lab[inv[:, 0]]; c = np.bincount(lt, minlength=nc); petit = (g < .03) & (c > 0)
            ns += int(petit.sum()); q = petit[lt]; pt += int(q.sum()); ps += len(np.unique(I[q]))
    R[m] = (tot, ns, pt, st, ps); print("%-14s %7d triangles | morceaux < 3 cm : %5d, %6d triangles (%4.1f %%), %6d sommets sur %7d (%4.1f %%), %.0f triangles piece" % (m, tot, ns, pt, 100 * pt / tot, ps, st, 100 * ps / st, pt / max(ns, 1)), flush=True)
json.dump(R, open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/budget/petites_pieces.json", "w"))
print("total", [sum(v[k] for v in R.values()) for k in range(5)])
