# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/budget")
from faces_cachees import *
import collections
S = [s for s in scene("ferme")]
def un(module, fichiers):
    q = [s for s in S if s["module"] == module]; V = np.concatenate([s["V"] for s in q]); vu = np.zeros(len(V), bool); part = []
    for f in fichiers:
        p = TR + f + "_" + module + ".npy"
        if os.path.exists(p): x = np.load(p); vu |= x; part.append((f, x.mean()))
    a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; mat = np.concatenate([np.full(len(s["V"]), s["mat"]) for s in q]); no = np.concatenate([np.full(len(s["V"]), s["noeud"]) for s in q])
    print("== %s : %d triangles, vus %.1f %%, jamais vus %d (%.1f %%), aire cachee %.1f sur %.1f m2 | %s" % (module, len(V), 100 * vu.mean(), (~vu).sum(), 100 * (~vu).mean(), a[~vu].sum(), a.sum(), part))
    for m in np.unique(mat): k = mat == m; print("     %-24s %7d t dont %7d cachees (%.0f %%) ; %6.2f m2 dont %6.2f cachees" % (m, k.sum(), (k & ~vu).sum(), 100 * (k & ~vu).sum() / k.sum(), a[k].sum(), a[k & ~vu].sum()))
    c = collections.Counter(no[~vu].tolist()); t = collections.Counter(no.tolist())
    for n, x in c.most_common(26): print("        %-32s %7d cachees sur %7d" % (n, x, t[n]))
    return vu
for m, f in (("FUSELAGE", ["vu_fuite_ouvert", "vu_fuite_ferme", "vu_dedans_ferme", "vu_dedans_ouvert"]), ("AILE_GAUCHE", ["vu_fuite_ouvert"]), ("TRAIN", ["vu_fuite_ouvert"]), ("TRAIN_GAUCHE", ["vu_fuite_ouvert"]), ("CAPOT", ["vu_fuite_ouvert"]), ("HELICE", ["vu_fuite_ouvert"])):
    if len(sys.argv) < 2 or m in sys.argv[1:]: un(m, f)
