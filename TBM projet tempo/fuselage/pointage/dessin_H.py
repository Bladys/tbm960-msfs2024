"""Plan officiel 700B (vue de cote) ramene dans le repere H par les lignes de la photo d'usine."""
import numpy as np, sys
sys.path.insert(0, ".")
from scipy.optimize import least_squares
from lignes_usine import vers, TOIT, VENTRE, arm
bras = lambda x: 2.275 + (x - 549.5) / 212.8
a_de = lambda b: 43.25 - b / .0254
DT = np.array([(740, 1037.5), (860, 1007.5), (940, 969.5), (1020, 941.5), (1100, 929.5), (1180, 927.5), (1300, 931.5), (1420, 937.5), (1540, 943.5), (1620, 946.5), (1700, 949.5), (1820, 955.5), (1940, 961.5), (2060, 969.5), (2180, 975.5), (2220, 979.5)])
DB = np.array([(500, 1257.5), (620, 1267.5), (740, 1271.5), (860, 1273.5), (980, 1275.5), (1100, 1277.5), (1180, 1281.5), (1380, 1281.5), (1460, 1277.5), (1540, 1269.5), (1620, 1257.5), (1700, 1241.5), (1780, 1225.5), (1860, 1207.5), (1940, 1185.5), (2020, 1163.5), (2100, 1139.5), (2180, 1115.5), (2260, 1093.5), (2340, 1069.5), (2420, 1045.5), (2460, 1033.5)])
def enH(D, v): a = a_de(bras(D[:, 0]) + v[3]); return a, v[0] - D[:, 1] * v[1] + v[2] * (a + 150)
def res(v, tout=False):
    e = []
    for D, L, bornes in ((DT, TOIT, [(-318, -140)]), (DB, VENTRE, [(-300, -92), (-365, -318)])):
        P = vers(np.array(L, float), 0); a, y = enH(D, v); o = np.argsort(a)
        for b0, b1 in bornes:
            m = (P[:, 2] > b0) & (P[:, 2] < b1); e.append(P[m, 1] - np.interp(P[m, 2], a[o], y[o]))
    return e if tout else np.concatenate(e + [[(v[1] - .185) / .01, v[3] / .03]])
r = least_squares(res, [230, .185, -.027, 0], loss="soft_l1", f_scale=.4, x_scale=[10, .01, .01, .02]); v = r.x
if __name__ == "__main__":
    print("po/px %.4f (%.1f px/m)  pente %.4f (%.2f deg)  decalage bras %.3f m" % (v[1], 39.37 / v[1], v[2], np.degrees(np.arctan(v[2])), v[3]))
    for n, e in zip(("toit", "ventre", "ventre queue"), res(v, True)): print(n, np.round(e, 2))
    for n, D in (("toit", DT), ("ventre", DB)): a, y = enH(D, v); print(n, "  ".join("%.1f/%.2f" % t for t in zip(a, y)))
    # reperes du dessin : hublots, porte cabine, derive
    for n, x, y in (("hublots haut", 1160, 983), ("hublots bas", 1160, 1060), ("hublots haut ar", 1460, 983), ("hublots bas ar", 1460, 1060), ("porte cabine haut av", 1369, 953), ("bas ar", 1608, 1238), ("soute haut av", 716, 1094), ("soute bas ar", 806, 1204), ("derive bout av", 2318, 561.5), ("gouverne bout ar", 2485, 561.5), ("sol av", 549.5, 1465.5), ("sol ar", 1169.5, 1465.5), ("cone", 181, 1117)):
        a, yy = enH(np.array([(x, y)], float), v); print("  %-22s a %.1f y %.1f (bras %.3f)" % (n, a[0], yy[0], arm(a[0])))
