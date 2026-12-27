# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as R
print({k: v[1].round(2).tolist() for k, v in R.CAMS.items()})
for v in R.CAMS:
    if "bel" in v or "des" in v:
        for n, p in {"A ext": (334, 801), "A avant int": (382, 827), "A flanc bas": (393, 824), "A flanc haut": (414, 780), "B ext": (969, 767), "B avant int": (926, 787), "B flanc bas": (923, 786), "B flanc haut": (897, 749)}.items():
            print(v, n, [R.sur_y(v, *p, y).round(3).tolist() for y in (14.40, 14.55)])
