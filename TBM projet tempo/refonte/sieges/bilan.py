# -*- coding: utf-8 -*-
"""Triangles par piece et par rangee.   python bilan.py <releve.npz>"""
import sys, json, numpy as np
A = np.load(sys.argv[1]); R = dict(MI=0, AR=0, C=0); tot = 0; print(str(A["ppi"]))
for k, o in enumerate(json.loads(str(A["index"]))):
    T = A["o%dV" % k][A["o%dT" % k]].mean(1); n = len(T); c = "CENTRAL" in o["nom"] or "EMBOUT" in o["nom"]; ar = T[:, 2] < -200.5; mi = 0 if c else int((~ar).sum()); r = 0 if c else n - mi
    if o["nom"] == "CABINE_SURPIQURES_PASSAGERS": pass
    R["MI"] += mi; R["AR"] += r; R["C"] += n * c; tot += n; print("| %s | %s | %d | %d intermédiaires, %d arrière%s |" % (o["nom"], o["atlas"] + (" " + o["detail"] if o["detail"] else "") + (" jumeau" if o["jumeau"] else ""), n, mi, r, ", %d central" % n if c else ""))
print(R, tot)
