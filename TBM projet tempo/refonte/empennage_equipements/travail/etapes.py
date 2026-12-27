"""ecrit la liste des etapes de complet.sh"""
import sys, json, os
E, SF, R, PY, ET, I, P, N, PA, CTX, TA, EX, VU = sys.argv[1:14]; V = dict(l.split("=", 1) for l in VU.splitlines() if "=" in l); L = []; py = ["p", PY, "-X", "utf8", "-B"]; T = E + "/projet/texture"
if "c" in ET: L.append(["b", SF + "/construire_fus.py", E, "modules=empennage,equipements", "nom=fus1.blend"])
if "k" in ET: L += [["b?", SF + "/controle_fus.py", E + "/fus1.blend", m] for m in ("empennage", "equipements")]
if "k" in ET: L.append(["b?", SF + "/collisions_fus.py", E + "/fus1.blend", "module=empennage", "min=.04", "etats=gouvernes"])
if "u" in ET: L.append(["b", SF + "/cuire_fus.py", E, "Q"])
if "p" in ET: L += [py + [SF + "/peindre_fus.py", E, T, "Q"], py + [SF + "/etiquettes_fus.py", E, T]]
if "f" in ET: L.append(["b", SF + "/finaliser_fus.py", E, E + "/projet"])
if "r" in ET:
    vs = [n for n in N.split(",") if n in V]; a = ["vue%02d=%s/%s_%s.png;%s" % (k + 2, I, P, n, V[n]) for k, n in enumerate(vs)]
    L.append(["b?", R + "/outils/regarde.py", E + "/projet/TBM960_FUSELAGE.blend", "%s/%s_queue_3m.png" % (I, P), "centre=0,42,-352", "dir=.72,-.30,-.78", "large=190", "focale=26", "passes=" + PA, "taille=" + TA, "contexte=" + CTX, "remplace=empennage,equipements"] + a + EX.split())
json.dump(L, sys.stdout, ensure_ascii=False, indent=0)
