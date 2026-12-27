import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
D = np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/" + sys.argv[1])
import cotes_fuselage as F, mouv_fus_porte_cabine as MV, tolerie as T
k, C = F.contour("cabine"); C = np.r_[C, C[:1]]; C = T.au_long(C, np.linspace(0, T.longueur(C)[-1], 2400)); P = k.point(C)
for a0 in (-203.0, -215.0, -225.0):
    h = P[np.abs(P[:, 2] - a0) < .15]; top = h[h[:, 1] > 20][:, 1].max(); x = h[h[:, 1] > 20][:, 0].mean(); lo = h[h[:, 1] < 0][:, 1].min(); E, t, n, l = MV.seuil(a0); hi = E[0] + l[0] * t[0]; m = .5 * (hi[1] + E[0][1])
    q = np.concatenate([D["v_" + str(nm)] for nm in D["noms"] if str(nm) in ("PC_JOINT", "PC_BANDE", "PC_HABILLAGE_HAUT")]); w = q[(np.abs(q[:, 2] - a0) < 1.0) & (q[:, 1] > 20)]; print("a %.1f  peau haut y %.2f (x %.1f) bas %.2f ; dessous joint/habillage haut y %.2f ; tole interieur %.2f milieu %.2f exterieur %.2f ; hauteur peau-milieu %.2f in %.3f m, joint-milieu %.3f m, joint-interieur %.3f m" % (a0, top, x, lo, w[:, 1].min(), hi[1], m, E[0][1], top - m, (top - m) * .0254, (w[:, 1].min() - m) * .0254, (w[:, 1].min() - hi[1]) * .0254))
for nm in D["noms"]:
    nm = str(nm)
    if nm.startswith("ESC_MARCHE") or nm in ("ESC_LIMONS",): v = D["v_" + nm]; print(nm, "y min %.2f  x max %.2f" % (v[:, 1].min(), v[:, 0].max()))
