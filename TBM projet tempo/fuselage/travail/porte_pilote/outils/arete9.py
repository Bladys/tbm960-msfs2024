"""arete paroi / face : rayons des trois photos coupes a la profondeur de la face"""
from croise4 import *
def coupe3(c, px, dv):
    o, r = rcam(c, px); L = float(np.linalg.norm(np.array([22, 10, -130.]) - o)); t = np.arange(L - 35, L + 35, .02); P = o + t[:, None] * r; d = REL(P)[2] - dv; k = np.nonzero((d[:-1] * d[1:] <= 0) & (P[:-1, 0] > 14.3) & (P[:-1, 0] < 27))[0]
    return None if not len(k) else P[k[0]]
if __name__ == "__main__":
    print("==== arete face/paroi a d fixe")
    for nom, c, L in (("t980", "980", TA + [(462, 291), (490, 375)]), ("ho", "ho", HA_)):
        for px in dens(L, 14):
            o = []
            for dv in (-3.1, -3.3, -3.5):
                P = coupe3(c, px, dv)
                if P is None: o.append("--"); continue
                R = REL(P[None])[:, 0]; o.append("d %.1f: s_v %.1f w %.2f" % (dv, sv(P[None])[0], R[4]))
            print(nom, np.round(px), " | ".join(o), "" if P is None else P.round(1))
