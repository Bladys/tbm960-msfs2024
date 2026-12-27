"""Lecture seule : joue lampes.regles() du cockpit sur les reglages de la copie de travail, en gardant les ecritures en memoire."""
import sys, os
sys.dont_write_bytecode = True; T = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")).replace("\\", "/"); sys.path.insert(0, T + "/cockpit_d/integration/outils"); os.chdir(T)
import lampes
W = {}; O = T + "/refonte/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez"
n = lampes.regles(lambda p: W.get(p) or open(p, encoding="utf-8").read(), lambda p, t: W.__setitem__(p, t), lambda a, b: None, O, "MOD"); print("lampes gardees :", n)
for p, t in W.items():
    if "Rays" in p: print("\n" + p.split("/attachments/")[-1]); print("\n".join(l[:230] for l in t.splitlines() if "lightdef" in l and ("CABINE" in l or "Atterrissage" in l)))
