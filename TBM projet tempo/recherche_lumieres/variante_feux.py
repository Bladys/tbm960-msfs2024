# -*- coding: utf-8 -*-
"""variante_feux.py <dossier du paquet compile, AVANT installation> [essai] : aile GAUCHE, les feux passent d'un noeud vide a une position ecrite (methode de la plupart des avions releves) ; l'aile droite garde ses noeuds.
Un seul lancement du jeu dit laquelle eclaire. Repere des positions : pieds, (long, droite +, haut) ; long = z du modele - 1,10 m (verifie sur les roues). Rotation : 1re valeur vers le bas, 3e vers la gauche.
Remet aussi la taille du fichier dans layout.json. « essai » : montre sans ecrire."""
import glob, json, os, re, sys
D = sys.argv[1]; E = "essai" in sys.argv; PO = {"PhareAtterrissageGauche": ((-15.04, -19.84, .33), (3, 0, -2)), "PhareRoulageGauche": ((-15.04, -19.84, .33), (5, 0, -2)), "FeuNavigationGauche": ((-15.25, -20.16, .37), (-9, 0, 56)), "FeuEclatsGauche": ((-15.32, -20.26, .38), (-8, 0, 52))}
F = glob.glob(D + "/**/TBM960_Aile_Gauche/config/systems.cfg", recursive=True); assert len(F) == 1, F
t = open(F[0], encoding="utf-8").read(); n = 0
for k, (p, r) in PO.items():
    t, c = re.subn(r"(Name:%s .*?)#LocalPosition:\S+ #LocalRotation:\S+ (#EffectFile:\S+) #Node:\S+" % k, lambda m: "%s#LocalPosition:%g,%g,%g #LocalRotation:%g,%g,%g %s" % (m.group(1), *p, *r, m.group(2)), t); n += c
print("\n".join(l for l in t.splitlines() if l.startswith("lightdef"))); assert n == 4, n
if not E:
    open(F[0], "w", encoding="utf-8", newline="\n").write(t); L = os.path.join(D, "layout.json"); J = json.load(open(L, encoding="utf-8")); q = os.path.relpath(F[0], D).replace("\\", "/").lower(); e = [x for x in J["content"] if x["path"].lower() == q]; assert len(e) == 1, q
    e[0]["size"] = os.path.getsize(F[0]); json.dump(J, open(L, "w", encoding="utf-8", newline="\n"), indent=2); print("POSE")
