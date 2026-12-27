"""levre et pente du cadre de vitrage autour de la glace, et nouvelle table (s_v, wi, pw) de ma paroi"""
import io, contextlib, re
with contextlib.redirect_stdout(io.StringIO()):
    from cou1 import *
t = open("blocs_av/50_relief.py", encoding="utf8").read(); g = {}
for n in ("PUITS_AV", "PUITS"): exec(re.search(r"^%s = \[.*?\]" % n, t, re.M).group(0), g)
PU, PA = np.array(g["PUITS"]), np.array(g["PUITS_AV"])
CV = T.serre(Q.V0, .15, .15); LV = T.longueur(CV); WV = T._dehors(CV); TV = float(LV[-1]); PV = K.point(CV)
def cadre_d(i, ww):
    o = K.point((CV[i] + ww * WV[i])[None], -6.0)[0]; e = K.point((CV[i] + ww * WV[i])[None], 0.0)[0]; d = (e - o) / 6.0; return ray(o, d, Z["VITRE_PILOTE_CADRE_INT:v"], Z["VITRE_PILOTE_CADRE_INT:t"]) - 6
if __name__ == "__main__":
    print("tour", TV); R = []
    for sv in np.arange(0, TV, 1.4):
        i = int(np.abs(LV[:len(CV)] - sv).argmin()); an = np.degrees(np.arctan2(WV[i, 0], WV[i, 1])); y = PV[i, 1]; av = np.interp(an, [-88.0, -50.0, 62.0, 84.0], [0.0, 1.0, 1.0, 0.0]); wo, po = ((1 - av) * np.interp(an, PU[:, 0], PU[:, k]) + av * np.interp(y, PA[:, 0], PA[:, k]) for k in (1, 2))
        ws = np.arange(-2.2, .75, .05); ds = np.array([cadre_d(i, v) for v in ws]); k = np.nonzero(ds < -1.38)[0]; wl = ws[k[0]] if len(k) else np.nan; dl = np.nanmax(ds); Dc = -3.30; wc = wo + po * (-2.6 - Dc); pw = (wc - wl) / (-1.38 - Dc); wi = wl + pw * (2.6 - 1.38)
        m = [(-2.6 - (v - wi) / pw) - q for v, q in zip(ws, ds) if v >= wl and v < .62 and not np.isnan(q)]; R.append((sv, wi, pw, wl, wc, max(m)))
        print("sv %5.1f an %6.1f y %5.2f a %7.2f | vieux %.2f %.2f | levre w %.2f crete w %.2f | nouveau wi %.3f pw %.3f | ma paroi - cadre : max %.3f min %.3f" % (sv, an, y, PV[i, 2], wo, po, wl, wc, wi, pw, max(m), min(m)))
    np.save("tabv.npy", np.array(R))
