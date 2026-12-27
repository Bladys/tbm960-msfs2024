# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as R
A = dict(ext1=(310, 715), ext2=(320, 752), ext3=(330, 790), coin_ext=(336, 808), av1=(350, 816), av2=(365, 824), coin_int=(383, 831), fl1=(388, 820), fl2=(393, 805), fl3=(400, 790), fl4=(410, 780), t1=(425, 774), t2=(450, 772), t3=(470, 778))
B = dict(ext1=(977, 700), ext2=(970, 735), coin_ext=(969, 765), av1=(960, 770), av2=(950, 777), av3=(940, 782), av4=(930, 786), coin_int=(921, 787), fl1=(918, 782), fl2=(910, 770), fl3=(900, 757), fl4=(893, 745), t1=(885, 741), t2=(870, 739))
for y in (14.40, 14.55):
    for n, L in (("A", A), ("B", B)):
        print("Y", y, n, " ".join("%s(%.2f,%.2f)" % (k, *R.sur_y("D", *p, y)[[0, 2]]) for k, p in L.items()))
# angle des flancs et des faces avant
for n, a, b in (("A flanc", A["coin_int"], A["fl3"]), ("A avant", A["coin_ext"], A["coin_int"]), ("B flanc", B["coin_int"], B["fl3"]), ("B avant", B["coin_ext"], B["coin_int"])):
    p, q = R.sur_y("D", *a, 14.4), R.sur_y("D", *b, 14.4); d = q - p; print(n, "direction X,Z", d[[0, 2]].round(3), "angle avec Z %.1f" % np.degrees(np.arctan2(abs(d[0]), abs(d[2]))))
s, c = np.sin(np.radians(28)), np.cos(np.radians(28)); w = .315
for n, L in (("A", A), ("B", B)):
    print(n, "ecart au plan de contact 28 :", {k: round(float(abs(R.sur_y("D", *p, 14.4)[0]) * c - R.sur_y("D", *p, 14.4)[2] * s - w), 3) for k, p in L.items()})
