# -*- coding: utf-8 -*-
"""exporte.py : calcule toutes les nappes et les ecrit dans nappes.npz (formes basse et haute), que Blender relit (monte.py)."""
import sys, json, os, time, numpy as np
sys.dont_write_bytecode = True
import haut, bas, porte, conges, casquette, petits, noyau
def tout():
    haut.tout(); bas.tout(); porte.tout(); conges.tout(); casquette.tout(); petits.tout(); conges.joints()
    for m in ("details", "etiquettes"):
        if os.path.exists(noyau.__file__.replace("noyau.py", m + ".py")): __import__(m).tout()
def ecrit(f="nappes.npz"):
    o, I = {}, []
    for k, n in enumerate(noyau.NAPPES):
        h = getattr(n, "haut_seul", False); d = dict(noeud=n.noeud, ile=n.ile, sym=n.sym or "", ech=n.ech, haut_seul=bool(h), bas_seul=bool(getattr(n, "bas_seul", False)), boucle=bool(n.boucle)); noms = [] 
        for cle, hte in (("b", False), ("h", True)):
            if cle == "b" and h: continue
            if cle == "h" and (n.sym or d["bas_seul"]): continue
            v, q = n.maille(hte); m = n.finitions(hte)
            for c in np.unique(m):
                if str(c) not in noms: noms.append(str(c))
            o["%d_%s_v" % (k, cle)] = v.astype(np.float64 if cle == "b" else np.float32); o["%d_%s_q" % (k, cle)] = q.astype(np.int32); o["%d_%s_m" % (k, cle)] = np.array([noms.index(str(c)) for c in m], np.int16); o["%d_%s_g" % (k, cle)] = np.array((0, 0))
        d["fin"] = noms; I.append(d)
    o["info"] = np.frombuffer(json.dumps(I).encode(), np.uint8); np.savez_compressed(f + ".neuf.npz", **o); os.replace(f + ".neuf.npz", f); nb = sum(len(v) for k, v in o.items() if k.endswith("b_q")); nh = sum(len(v) for k, v in o.items() if k.endswith("h_q")); print("ecrit", f, len(I), "nappes ;", 2 * nb, "triangles bas ;", nh, "quadrangles hauts ;", os.path.getsize(f) // 1024, "Ko")
if __name__ == "__main__":
    t = time.time(); tout(); json.dump(dict(PS={k: np.asarray(v, float).tolist() for k, v in petits.PS.items()}, BO={k: {a: np.asarray(b, float).tolist() for a, b in v.items()} for k, v in petits.BO.items()}, CP={k: ({a: np.asarray(b, float).tolist() for a, b in v.items()} if isinstance(v, dict) else v) for k, v in petits.CP.items()}, EX={k: np.asarray(v, float).tolist() for k, v in petits.EX.items()}), open("pivots.json", "w"), indent=1); D_ = __import__("details"); json.dump(dict(lettres=D_.LET, dessins=D_.DES), open("lettres.json", "w")); ecrit(); print("%.0f s" % (time.time() - t))
