# Coins de la table ouverte de N960MR, par recoupement des photos M3 et M4 (pixels des photos d'origine, 1000 x 667)
import json, sys, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
C = {k: np.array(v, float) for k, v in json.load(open(K.W + "mr_cam.json")).items() if isinstance(v, list) and len(v) == 11}
def tri(obs, p0=(-14., 9.3, -205.)):
    f = lambda p: np.concatenate([K.proj(C[k], p[None])[0][0] - np.array(uv, float) for k, uv in obs.items()])
    r = least_squares(f, p0); return r.x, np.abs(r.fun).max()
PT = {"pli, bout paroi": {"M4": (498, 300), "M3": (501, 257)}, "pli, bout couloir": {"M4": (501.5, 363.5), "M3": (420.5, 286)},
      "coin couloir avant": {"M4": (351, 360), "M3": (357, 262)}, "coin couloir arriere": {"M4": (653, 363), "M3": (503, 319)},
      "coin paroi arriere": {"M4": (607, 309), "M3": (568, 285)}, "coin paroi avant": {"M4": (395, 302), "M3": (438, 240)}}
if __name__ == "__main__":
    for n, o in PT.items():
        p, e = tri(o); print("%-22s x %6.1f  y %5.2f  a %7.1f   ecart max %.1f px" % (n, *p, e))
    def surY(k, uv, y): c = C[k]; d = K.rayon(c, np.array(uv, float))[0]; return c[:3] + d * ((y - c[1]) / d[1])
    for y in (9.2, 9.6):
        print("plan y", y)
        for k, L in {"M4": {"bord paroi av": (440, 301), "echancrure debut": (505, 300.5), "echancrure fond": (532, 305.5), "bord paroi ar": (580, 307), "bord couloir av": (400, 363), "bord couloir ar": (620, 365), "tablette bord": (440, 299), "anneau bas": (533, 303)},
                     "M3": {"bord paroi av": (470, 248.5), "echancrure debut": (504, 258), "echancrure fond": (520, 266.5), "bord paroi ar": (550, 277.5), "bord couloir av": (390, 275.5), "bord couloir ar": (470, 306)}}.items():
            print("  ", k, {n: surY(k, uv, y).round(1)[[0, 2]].tolist() for n, uv in L.items()})
    # bascule du panneau : sur M4, x ou la largeur vue vaut la largeur mesuree sur F-HAHF (11,75 in)
    from scipy.optimize import brentq
    def surX(k, uv, x): c = C[k]; d = K.rayon(c, np.array(uv, float))[0]; return c[:3] + d * ((x - c[0]) / d[0])
    print("camera M4", C["M4"][:3].round(1))
    for L in (11.55, 11.75, 11.95):
        r = []
        for n, g, dr in (("haut", (388.3, 372.2), (514.3, 371.7)), ("bouche de pochette", (394.2, 414.2), (511.5, 414.2)), ("bas", (400., 458.5), (510.8, 457.3))):
            f = lambda x: abs(surX("M4", g, x)[2] - surX("M4", dr, x)[2]) - L
            x = brentq(f, -30, -5); q = (surX("M4", g, x) + surX("M4", dr, x)) / 2; r.append(q); print("  largeur %.2f  %-20s x %.1f  y %.1f  a %.1f" % (L, n, *q))
        print("     angle avec la verticale : %.0f deg" % np.degrees(np.arctan2(r[0][0] - r[2][0], r[0][1] - r[2][1])))
