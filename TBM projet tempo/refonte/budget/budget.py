# -*- coding: utf-8 -*-
"""Budget de la refonte : aujourd'hui (mesure dans le paquet installe) et cible, par zone. Ecrit budget.json et budget.txt. Mo = million d'octets, mipmaps compris."""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
N = json.load(open(ICI + "/niveaux.json", encoding="utf-8")); X = json.load(open(ICI + "/textures.json", encoding="utf-8"))["installe"]
bpp = dict(c=4, C=8, m=4, M=8, n=8, e=4, a=8)          # c couleur BC1, C couleur BC7 (peinte ou avec opacite), m COMP BC1, M COMP BC7 (+QUALITYHIGH), n normale BC5, e lumineux BC1, a etiquette BC3
def mo(t, k): return t * t * bpp[k] / 8 * 4 / 3 / 1e6
def jeu(s, q=(1, 1)):                                    # « C4 M2 n4 » : lettre + cote en milliers de pixels ; q = facteur (couleur, autres) du reglage du jeu
    r = 0
    for w in s.split():
        n, w = (int(w.split("*")[0]), w.split("*")[1]) if "*" in w else (1, w); t = {"4": 4096, "2": 2048, "1": 1024, "h": 512}[w[1]]; r += n * mo(t * (q[0] if w[0] in "cCa" else q[1]), w[0])
    return r
tri = lambda *L: sum(N["TBM960_" + m][0]["matieres"].get(p + n, [0])[0] for m, n in L for p in ("TBM960_", "CKP_", "")) if L else 0
def auj(*P): return sum(v["octets"] for k, v in X.items() if k.startswith("attachments") and any(k.split("/")[-1].startswith(p) for p in P)) / 1e6
S_PASS = 13528                                            # quatre sieges passagers : 4 dossiers x 1 900 et 4 assises (2 x 1 596, 2 x 1 368), mesures par composants.py
Z = [   # zone, triangles aujourd'hui, Mo aujourd'hui, triangles vises, jeux vises, matieres visees, module vise
 ("Fuselage avant", tri(("FUSELAGE", "FUSELAGE_AV")), auj("TBM960_FUSELAGE_AV"), 45000, "C4 M2 n4", 1, "FUSELAGE"),
 ("Fuselage arriere", tri(("FUSELAGE", "FUSELAGE_AR")), auj("TBM960_FUSELAGE_AR"), 55000, "C4 M2 n4", 1, "FUSELAGE"),
 ("Vitrages, feux, etiquettes, immatriculation", N["TBM960_FUSELAGE"][0]["tri"] - tri(*[("FUSELAGE", k) for k in ("FUSELAGE_AV", "FUSELAGE_AR", "EMPENNAGE", "OUVRANTS", "CABINE")]), auj("TBM960_ETIQUETTES", "TBM960_AILE_ETIQUETTES", "TBM960_HUBLOTS"), 15000, "a4", 9, "FUSELAGE"),
 ("Empennage", tri(("FUSELAGE", "EMPENNAGE")), auj("TBM960_EMPENNAGE"), 65000, "C4 m2 n2", 1, "EMPENNAGE"),
 ("Portes, escalier, tranches, cadres", tri(("FUSELAGE", "OUVRANTS")), auj("TBM960_OUVRANTS"), 175000, "C4 M2 n4", 1, "PORTES"),
 ("Cabine sans les sieges", tri(("FUSELAGE", "CABINE")) - S_PASS, auj("TBM960_CABINE"), 70000, "c4 m2 n4", 1, "CABINE"),
 ("Sieges passagers (4)", S_PASS, 0, 100000, "c4 M2 n4", 1, "CABINE"),
 ("Cockpit et ses 2 sieges", N["TBM960_COCKPIT"][0]["tri"], auj("CKP_"), 230000, "7*c4 7*m2 4*n4 3*n2 a4 e4 c1 e1", 16, "COCKPIT"),
 ("Capot (dehors et dedans)", N["TBM960_CAPOT"][0]["tri"], auj("TBM960_CAPOT"), 85000, "C4 M2 n4 c2 m2 n2", 2, "CAPOT"),
 ("Moteur et son entourage", N["TBM960_MOTEUR"][0]["tri"], auj("TBM960_MOTEUR", "TBM960_ALENTOUR", "TBM960_GAUFRE", "TBM960_TAMIS"), 225000, "2*c4 2*m2 2*n4 ch mh nh ah mh nh", 4, "MOTEUR"),
 ("Helice et cone", N["TBM960_HELICE"][0]["tri"], auj("TBM960_HELICE", "TBM960_CONE"), 65000, "c4 m2 n2 C2 M2 n2", 4, "HELICE"),
 ("Ailes (peaux, 2 ailes)", tri(("AILE_GAUCHE", "AILE"), ("AILE_GAUCHE", "VOILURE"), ("AILE_DROITE", "AILE"), ("AILE_DROITE", "VOILURE")), auj("TBM960_AILE_ALBD", "TBM960_AILE_COMP", "TBM960_AILE_NORM", "TBM960_VOILURE"), 95000, "2*C4 2*m2 2*n2", 4, "AILE_x"),
 ("Volets et mecanismes (2 ailes)", tri(("AILE_GAUCHE", "MECANISME_AILE"), ("AILE_DROITE", "MECANISME_AILE")), auj("TBM960_MECANISME_AILE"), 85000, "c4 m2 n2", 1, "AILE_x"),
 ("Jambes de train (3)", tri(("TRAIN", "TRAIN"), ("TRAIN", "LIGHTS"), ("TRAIN_GAUCHE", "TRAIN_PRINCIPAL"), ("TRAIN_DROIT", "TRAIN_PRINCIPAL")) - 2 * 14512, auj("TBM960_TRAIN_"), 150000, "c4 m2 n4", 2, "TRAIN, TRAIN_x"),
 ("Roues (3)", tri(("TRAIN", "ROUE")) + 2 * 14512, auj("TBM960_ROUE"), 50000, "c2 m2 n2", 1, "TRAIN, TRAIN_x"),
 ("Logements et trappes de train", tri(("TRAIN", "SOUTE"), ("AILE_GAUCHE", "TRAIN_PRINCIPAL"), ("AILE_DROITE", "TRAIN_PRINCIPAL")), auj("TBM960_SOUTE"), 60000, "c4 m2 n2", 1, "TRAIN, AILE_x"),
 ("Groupe de parc", N["TBM960_GROUPE_PARC"][0]["tri"], auj("TBM960_GPU"), 50000, "c4 m2 n2 a2 e1", 6, "GROUPE_PARC"),
 ("Cales (3)", sum(N["TBM960_CALES_" + k][0]["tri"] for k in ("AVANT", "GAUCHE", "DROITE")), auj("TBM960_CALES"), 12000, "c1 m1 n1 a1", 2, "CALES_x"),
 ("Tablette", N["TBM960_TABLETTE"][0]["tri"], auj("TBM960_TABLETTE"), 17000, "C2 m1 n1", 2, "TABLETTE"),
 ("Commun : vis et rivets en decalcomanie", 0, 0, 0, "a2 m2 n2", 1, "tous"),
 ("Commun : 4 cartes de detail (cuir, moquette, peau d'orange, brosse)", 0, 0, 0, "4*n1 4*m1", 0, "tous")]
Q = dict(ultra=(1, 1), high=(1, .5), medium=(.5, .5), low=(.5, .25)); T = [0] * 5; L = ["zone | triangles auj. | Mo auj. | triangles vises | jeux vises | Mo vises | matieres"]
for z in Z:
    m = jeu(z[4]); L.append("%-66s | %7d | %6.1f | %7d | %-34s | %6.1f | %2d" % (z[0], z[1], z[2], z[3], z[4], m, z[5])); T = [a + b for a, b in zip(T, (z[1], z[2], z[3], m, z[5]))]
L.append("TOTAL %d | %.1f | %d | %.1f | %d" % tuple(T))
L.append("cible selon le reglage du jeu (textures) : " + ", ".join("%s %.0f Mo" % (k, sum(jeu(z[4], q) for z in Z)) for k, q in Q.items()))
B = {k: v for k, v in X.items() if k.startswith("attachments")}; L.append("aujourd'hui selon le reglage du jeu : " + ", ".join("%s %.0f Mo" % (k, sum(v["octets"] * (q[0] if "_ALBD" in n else q[1]) ** 2 for n, v in B.items()) / 1e6) for k, q in Q.items()))
P = [z for z in Z if "*" in z[4] or "4" in z[4]]; L.append("tout en 4K plein (couleur, COMP, normale) : %.0f Mo" % sum(jeu(z[4].replace("M2", "M4").replace("m2", "m4").replace("n2", "n4").replace("c2", "c4").replace("C2", "C4").replace("a2", "a4")) for z in Z))
E = {}
for z in Z: E.setdefault(z[6], [0, 0]); E[z[6]][0] += z[3]; E[z[6]][1] += jeu(z[4])
L.append("par module vise : " + ", ".join("%s %d t %.0f Mo" % (k, *v) for k, v in E.items()))
from mesure_jeu import distance; from mesure_modeles import courbe
for nom, t, R in (("FUSELAGE", 115000, 5.24), ("EMPENNAGE", 65000, 3.4), ("PORTES", 175000, 3.0), ("CABINE", 170000, 1.9), ("MOTEUR", 225000, 2.3), ("CAPOT", 85000, 1.26)):
    for r in (.75, 1.0): v = int(t * r); c = [courbe(v, i) for i in range(3)]; L.append("%-10s %6d t, %.2f sommet par triangle = %6d sommets : seuil U/H/M %3.0f %3.0f %3.0f %%, niveau 0 jusqu'a %4.1f / %4.1f / %4.1f m" % (nom, t, r, v, *c, *[distance(R, q) for q in c]))
json.dump(dict(zones=[dict(zone=z[0], tri_auj=z[1], mo_auj=round(z[2], 1), tri_vise=z[3], jeux=z[4], mo_vise=round(jeu(z[4]), 1), matieres=z[5], module=z[6]) for z in Z], total=T), open(ICI + "/budget.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(ICI + "/budget.txt", "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
