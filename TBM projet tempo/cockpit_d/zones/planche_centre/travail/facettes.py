# -*- coding: utf-8 -*-
"""facettes.py : facettes de ma zone dans le dernier export (outil du socle, importe sans rien ecrire chez lui)."""
import sys, json
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import facettes_jeu as F, lu
d = sys.argv[1] if len(sys.argv) > 1 else "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu"; P = lu.charge(d); R = F.tout(P, ("planche_centre",), None, 3.0)
for z, r in R.items():
    print("== %s : %d triangles, carte de normales %s ; sauts > 3 degres : %.2f m tournes vers le pilote (%.2f m partout, pire %.1f) ; cassures : %.2f m ; %.1f m d'aretes douces" % (z, r["triangles"], r["avec_carte"], r["saut_m"], r["saut_m_partout"], r["pire"], r["cassure_m"], r["aretes_m"]))
    for k in ("sauts", "cassures"):
        print("  " + k)
        for e in r[k][:26]: print("    %5d mm, saut %4.1f, pli %4.1f, %3d aretes, vers x %6.1f y %6.1f a %7.1f  %s" % (e["mm"], e["saut"], e["pli"], e["aretes"], *e["place"], e["noeud"]))
