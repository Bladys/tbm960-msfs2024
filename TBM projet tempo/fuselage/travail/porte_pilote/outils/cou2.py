import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cou1 import *
CV = T.serre(Q.V0, .15, .15); LV = T.longueur(CV); WV = T._dehors(CV); TV = float(LV[-1])
for sv in np.arange(0, TV, 1.5):
    i = int(np.abs(LV[:len(CV)] - sv).argmin()); q0, w0 = CV[i], WV[i]; P0 = K.point(q0[None])[0]; r = []
    for ww in (-.2, .2, .5, .6, .7, .8, .9, 1.0, 1.1, 1.2, 1.4, 1.7, 2.0):
        o = K.point((q0 + ww * w0)[None], -6.0)[0]; e = K.point((q0 + ww * w0)[None], 0.0)[0]; d = (e - o) / 6.0; c = ray(o, d, Z["VITRE_PILOTE_CADRE_INT:v"], Z["VITRE_PILOTE_CADRE_INT:t"]); g = ray(o, d, Z["PP_GARNITURE_HAUT:v"], Z["PP_GARNITURE_HAUT:t"]); r.append("%.1f:%s/%s" % (ww, "  -  " if np.isnan(c) else "%.2f" % (c - 6), "  -  " if np.isnan(g) else "%.2f" % (g - 6)))
    print("sv %.1f y %.1f a %.1f |" % (sv, P0[1], P0[2]), " ".join(r))
