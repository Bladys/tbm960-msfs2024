import pickle, sys, numpy as np
R = pickle.load(open("compo_%s.pkl" % sys.argv[1], "rb")); motifs = sys.argv[2].split(","); n = int(sys.argv[3])
for no, ma, g, inv, nt, ar, lo, hi in R:
    if not any(m in no + "/" + ma for m in motifs): continue
    print("==", no, ma, len(g), "t")
    # regroupe les morceaux identiques (meme nombre de triangles, meme taille arrondie)
    cle = {}
    for i in range(len(nt)): cle.setdefault((nt[i], tuple(np.round(np.sort(hi[i] - lo[i]), 2 if (hi[i] - lo[i]).max() > .05 else 3))), []).append(i)
    L = sorted(cle.items(), key=lambda e: -e[0][0] * len(e[1]))[:n]
    for (k, d), I in L: c = (lo[I] + hi[I]) / 2; print("  %5d x %6d t = %6d  taille %s  %.3f m2  x %.2f %.2f  y %.2f %.2f  z %.2f %.2f" % (len(I), k, k * len(I), np.array(d).round(3), ar[I].sum(), lo[I, 0].min(), hi[I, 0].max(), lo[I, 1].min(), hi[I, 1].max(), lo[I, 2].min(), hi[I, 2].max()))
