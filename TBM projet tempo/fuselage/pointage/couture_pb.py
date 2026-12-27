"""Couture inferieure du cadre de pare-brise (jonction nez / verriere), relevee sur trois photos et ramenee sur la surface du nez."""
import numpy as np, sys
sys.path.insert(0, "."); sys.path.insert(0, "../src")
import surface_fuselage as S
from calque import sur_surface
L = dict(n330kt=[(2671.8, 1858.5), (2707.5, 1859.4), (2747.8, 1860.3), (2792.5, 1866.1), (2846.1, 1873.7), (2899.8, 1884), (2953.4, 1898.8), (3000.4, 1914.4), (3042.8, 1934.5), (3074.1, 1952.4), (3105.4, 1974.8), (3132.2, 1995.8), (3156.8, 2015.9)],
 oeemh=[(1540.1, 1493), (1566.9, 1498.6), (1593.8, 1505.9), (1618.4, 1516), (1629.5, 1520.5), (1647.4, 1533.4), (1660.8, 1543.9), (1670.9, 1552.9)],
 fhahf554=[(1226.3, 991.4), (1234.3, 998.3), (1242.3, 1004), (1250.3, 1011.4), (1260.6, 1021.1), (1273.1, 1031.4), (1284.6, 1040.6), (1297.1, 1049.1), (1305.1, 1054.9), (1312, 1058.3)])
if __name__ == "__main__":
    for k, P in L.items():
        X = sur_surface(k, P, S.pont); print(k); print("  " + "  ".join("%.1f/%.1f/%.1f" % tuple(x) for x in X))
