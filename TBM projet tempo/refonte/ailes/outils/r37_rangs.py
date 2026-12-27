# -*- coding: utf-8 -*-
"""Tour 5 : rangs de plus sur le dessus du coude du winglet, ou la peau tourne le plus vite : reflets sans pans."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
D = os.path.join(ICI, "..", "..", "atelier", "aile")
remplace(D + "/pieces_aile_saumon.py", [("raies(C, [], -RV[9:12], QC, None, .6, .3, kv); q = lin(241.4", "raies(C, [], -np.array([4.4, 5.4, 6.5, 7.7, 9.0, 10.4, 11.9, 13.6, 15.5]), np.r_[np.arange(235.6, 239.0, .7), np.arange(239.4, 251.2, .42)], None, .5, .3, lambda q: np.interp(q, [242, 247, 252], [1.0, .82, .70])); q = lin(241.4")])
