import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import analyse_sol as a
for f in sys.argv[1:]:
    av, d = a.lit(f); print(os.path.basename(f))
    for n, i, j in a.morceaux(d):
        if not n.startswith("finale"): continue
        k = slice(i + (j - i) // 2, j); m = lambda c: float(np.nanmedian(d[c][k])); s = lambda c: float(np.nanstd(d[c][k]))
        print("  ias %.1f  couple %.1f %% (+-%.1f)  regime %.0f tr/min (+-%.0f)  traction %.0f lb  pas %.2f  manette %.3f  assiette %+.2f  vario %.0f  masse %.0f  ng %.1f  puissance %.0f ch" % (m("ias"), m("couple") / 24.42, s("couple") / 24.42, m("np"), s("np"), m("traction"), m("pas"), m("manette"), -m("tangage"), m("vario"), m("masse"), m("ng"), m("couple") * m("np") / 5252))
