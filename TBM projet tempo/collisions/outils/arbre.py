# -*- coding: utf-8 -*-
"""Arbre d'un modele : noeuds, animations, etendue en pouces. Usage : arbre.py NOM [profondeur] [animation=secondes ...]"""
import sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/allege")
import numpy as np
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"


def arbre(nom, prof=9, temps=None):
    m = Modele(f"{D}/{nom}.gltf"); j = m.j; anim = {}
    for a in j.get("animations", []):
        for c in a["channels"]: anim.setdefault(c["target"]["node"], set()).add(a["name"])
    W = m.mondes(temps); par = {}
    for n, cle, ma, X, I in m.morceaux(temps):
        par.setdefault(cle[0], []).append((X / .0254, len(I), ma.get("name", "?").replace("TBM960_", "")))
    print("=====", nom, temps or "", "animations:", [(a["name"], round(float(max(m.lit(s["input"]).max() for s in a["samplers"])), 2)) for a in j.get("animations", [])])

    def va(i, d):
        n = j["nodes"][i]; s = ""
        if i in par:
            X = np.concatenate([x[0] for x in par[i]]); lo, hi = X.min(0), X.max(0)
            s = f" tri={sum(x[1] for x in par[i])} x[{lo[0]:.0f},{hi[0]:.0f}] y[{lo[1]:.0f},{hi[1]:.0f}] a[{lo[2]:.0f},{hi[2]:.0f}] {'/'.join(sorted({x[2] for x in par[i]}))[:70]}"
        else:
            p = W[i][:3, 3] / .0254; s = f" @({p[0]:.1f},{p[1]:.1f},{p[2]:.1f})"
        if d <= prof: print("  " * d + n["name"] + (f" <{','.join(sorted(anim[i]))}>" if i in anim else "") + (" PEAU" if "skin" in n else "") + s)
        for c in n.get("children", []): va(c, d + 1)
    for r in j["scenes"][0]["nodes"]: va(r, 0)


if __name__ == "__main__":
    t = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:] if "=" in a}
    p = [int(a) for a in sys.argv[2:] if a.isdigit()]
    arbre(sys.argv[1], p[0] if p else 9, t or None)
