# -*- coding: utf-8 -*-
"""Tableaux avant / apres du compte rendu, en Markdown.   python tableaux.py <bilan apres.json> [mesures.json avant=nom apres=nom] [controle_pieces.json] [controle_trous.json] [controle_niveaux.json]"""
import sys, os, json
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = lambda x, n=2: (("%%.%df" % n) % x).replace(".", ","); M = lambda n: "{:,}".format(int(n)).replace(",", " ")
F = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); a, b = json.load(open(os.path.join(D, "avant", "bilan_avant.json"), encoding="utf-8")), json.load(open(F[0], encoding="utf-8")); P = [("MOTEUR", "moteur"), ("ALENTOUR", "alentour"), ("CAPOT_INT", "dedans du capot"), ("CAPOT", "peau du capot")]
print("| Planche | Taille couleur / COMP / relief | Remplie | Pixels partagés avec une pièce éloignée | Finesse vue, px/mm (peu fin, milieu, fin) | Surface vue presque noire (ombre < 0,05) | Ombre la plus noire | Ombre médiane |\n|---|---|---|---|---|---|---|---|")
for k, n in P:
    x, y = a[k], b[k]; t = lambda d: " / ".join(str(d["tailles"][s]) for s in ("ALBD", "COMP", "NORM")); print("| %s | %s → %s | %s → %s %% | %s → %s %% | %s → %s | %s → %s %% | %s → %s | %s → %s |" % (n, t(x), t(y), V(x["rempli"], 0), V(y["rempli"], 0), V(x["partages"], 1), V(y["partages"], 1), " ; ".join(V(q) for q in x["px_mm"]), " ; ".join(V(q) for q in y["px_mm"]), V(x["sombre_005"]), V(y["sombre_005"]), V(x["ao_min"], 3), V(y["ao_min"], 3), V(x["ao_median"]), V(y["ao_median"])))
print("\nFaces vues de dos : %s → %s %% des pixels.\n" % (V(a["dos_pour_cent"], 1), V(b["dos_pour_cent"], 1)))
print("| Modèle, niveau | Triangles | Part du niveau 0 | Sommets | Sommets par triangle | Plus gros maillage | Dont copie du puits de train |\n|---|---|---|---|---|---|---|"); R = {}
for x, y in zip(a["niveaux"], b["niveaux"]):
    k = x["modele"]; r = lambda d, q: 100. * (d["triangles"] - d.get("puits", 0)) / R[k][q]
    if x["niveau"] == 0: R[k] = [d["triangles"] - d.get("puits", 0) for d in (x, y)]
    print("| %s %d | %s → %s | %s → %s %% | %s → %s | %s → %s | %s → %s | %s |" % (k, x["niveau"], M(x["triangles"]), M(y["triangles"]), V(r(x, 0), 0), V(r(y, 1), 0), M(x["sommets"]), M(y["sommets"]), V(x["sommets"] / x["triangles"]), V(y["sommets"] / y["triangles"]), M(x["plus_gros"][0]), M(y["plus_gros"][0]), "%s → %s" % (M(x["puits"]), M(y["puits"])) if x.get("puits") or y.get("puits") else "-"))
if len(F) > 1:
    m = json.load(open(F[1], encoding="utf-8")); u, v = O.get("avant", "avant"), O.get("apres", "apres"); e = lambda d, r: sum(abs(p - q) for p, q in zip(d["rvb"], r["rvb"])) / 3; T = []; f = lambda d: "(%d, %d, %d) ; %s" % (*[round(q) for q in d["rvb"]], V(d["contraste"])) if d else "-"
    print("\n| Zone | Vrai avion (rouge, vert, bleu ; contraste) | Avant | Après | Écart avant → après |\n|---|---|---|---|---|")
    for n, d in m.items():
        if "vrai" not in d or v not in d: continue
        x, r = d.get(u), d["vrai"]
        if not d.get(v): continue
        print("| %s | %s | %s | %s | %s → %s |" % (n, f(r), f(x), f(d[v]), V(e(x, r), 0) if x else "-", V(e(d[v], r), 0)))
        if x: T.append((e(x, r), e(d[v], r), abs(x["contraste"] - r["contraste"]), abs(d[v]["contraste"] - r["contraste"])))
    if T: n = len(T); print("\nÉcart moyen sur %d zones : %s → %s niveaux sur 255 ; écart de contraste : %s → %s." % (n, V(sum(t[0] for t in T) / n, 1), V(sum(t[1] for t in T) / n, 1), V(sum(t[2] for t in T) / n), V(sum(t[3] for t in T) / n)))
