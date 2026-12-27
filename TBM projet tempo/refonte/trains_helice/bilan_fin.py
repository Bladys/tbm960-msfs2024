import numpy as np, glob, sys
for q in ("avant", "gauche", "helice"):
    F = sorted(glob.glob("travail/vusf_%s_*.npz" % q)); Z = [np.load(f) for f in F]; vu = np.any([z["vu"][z["mo"]] for z in Z], axis=0); no = Z[0]["no"][Z[0]["mo"]]; assert all((z["no"][z["mo"]] == no).all() for z in Z)
    print("==", q, [(f[13:-4], int(z["fait"])) for f, z in zip(F, Z)], "mesures", len(vu), "jamais vus", int((~vu).sum()), "= %.0f %%" % (100 * (~vu).mean()))
    for m in sorted({n.split("/")[0] for n in np.unique(no)}):
        g = np.char.startswith(no, m + "/"); print("  --", m, int(g.sum()), "jamais vus", int((~vu & g).sum()), "%.0f %%" % (100 * (~vu & g).sum() / g.sum()))
        for n in sorted(np.unique(no[g]), key=lambda n: -(no == n).sum()): h = no == n; print("     %-30s %6d  jamais vus %6d  vus %6d" % (n.split("/")[1], h.sum(), (~vu & h).sum(), (vu & h).sum()))
