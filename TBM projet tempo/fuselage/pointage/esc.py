import sys, numpy as np
sys.path[:0] = [".", "../src"]
from calque import proj, rayon, calque
from cab import H
def tri(*obs):
    A = np.zeros((3, 3)); b = np.zeros(3)
    for ph, p in obs:
        o, d = rayon(ph, [p]); d = d[0]; M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    X = np.linalg.solve(A, b); e = [np.round(proj(ph, X)[0] - p, 1).tolist() for ph, p in obs]; return X, e
F, N = "fhahf651", "n960dh"
P = dict(
 nez_av=((2241.3, 1469.5), (2401.6, 1625.6)), nez_ar=((2333.2, 1468.7), (2480.0, 1624.8)), bas_ar_av=((2208.9, 1480.4), (2356.0, 1637.6)), bas_av=((2241.0, 1486.5), (2399.2, 1643.5)),
 barre_av=((2221.4, 1472.6), (2376.5, 1629.6)), barre_ar=((2317.8, 1464.0), (2458.0, 1619.2)), contre_bav=((2216.7, 1433.3), (2364.0, 1588.0)), contre_bar=((2306.8, 1433.3), (2444.8, 1589.9)), contre_hav=((2210.7, 1405.4), (2360.8, 1561.6)),
 axe_av=((2200.3, 1451.0), (2347.0, 1604.8)), axe_ar=((2299.0, 1450.1), (2436.0, 1604.8)), inter_av=((2209.0, 1393.0), (2356.0, 1541.6)), inter_ar=((2300.0, 1391.0), (2434.4, 1542.4)))
if __name__ == "__main__":
    for n, (a, b) in P.items():
        X, e = tri((F, a), (N, b)); print("%-11s" % n, np.round(X, 1), e)
    print("portes -> H :"); 
    for n, p in dict(nez_av=(6.141, 1.15, -1.723), nez_ar=(6.475, 1.10, -1.717), bout_av=(6.112, .971, -1.610), bout_ar=(6.489, .914, -1.631), inter=(6.29, .89, -1.474), charn=(6.26, .535, -1.26), contre_trou=(6.276, .844, -1.578), axe_av=(6.09, .92, -1.664), rot0=(6.06, .665, -1.25)).items(): print("%-11s" % n, np.round(H([p])[0], 1))
