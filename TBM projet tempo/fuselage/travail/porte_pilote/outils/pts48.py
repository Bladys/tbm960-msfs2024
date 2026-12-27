from pts25 import *
P0 = np.array([22.72, 6.0, -132.5])
for v in np.eye(3) * .5: print("px par in :", ((p980(P0 + v) - p980(P0 - v))[0]).round(1), "n330", ((p330(P0 + v) - p330(P0 - v))[0]).round(1))
for a in ((22.87, 5.97, -132.40), (22.72, 5.93, -132.70)):
    for l in (0, 5.35): print(a, l, p980(np.array(a) + (0, l, 0)).round(1))
