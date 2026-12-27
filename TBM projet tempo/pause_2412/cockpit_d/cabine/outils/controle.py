# Controle des livrables : JSON, noms du modele, chevauchements, images et sources, nombres communs au texte et au JSON
import json, os, re, glob, numpy as np
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/"; Z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/interieur.npz"); MOD = {k[:-2] for k in Z.files if k.endswith("|v")}
J = json.load(open(R + "faits_cabine.json", encoding="utf-8")); D = {o["nom"]: o for o in J}; pb = 0
def dire(ok, t):
    global pb; pb += not ok; print(("ok   " if ok else "ERREUR ") + t)
C = ("nom", "statut", "x_in", "y_in", "a_in", "bras_centre_in", "dim_mm", "matiere", "mouvement", "source", "marque", "confiance")
dire(len(D) == len(J), f"{len(J)} pieces, noms uniques"); dire(all(k in o for o in J for k in C), "champs obligatoires presents"); dire(all(o[k][0] <= o[k][1] for o in J for k in ("x_in", "y_in", "a_in")), "bornes dans l'ordre")
dire(all(o["statut"] in ("existe", "a_refaire", "a_deplacer", "nouveau", "option") and o["confiance"] in ("haute", "moyenne", "basse") and o["marque"] in ("[D]", "[P]", "[M]", "[E]") for o in J), "statuts, marques et confiances connus")
nl = sum(1 for l in open(R + "faits_cabine.json", encoding="utf-8") if l.startswith("{")); dire(nl == len(J), f"un objet par ligne ({nl})")
m = [o["remplace"] for o in J if "remplace" in o and o["remplace"] not in MOD]; dire(not m, f"pieces remplacees presentes dans le modele {m}")
a = [o["nom"] for o in J if o["statut"] == "existe" and not (any(m.startswith(o["modele"][:-1]) for m in MOD) if o.get("modele", "").endswith("*") else o.get("modele", o["nom"]) in MOD)]; dire(not a, f"pieces existantes retrouvees dans le modele {a}")
def croise(u, v):
    u, v = D[u], D[v]; return min(min(u[k][1], v[k][1]) - max(u[k][0], v[k][0]) for k in ("x_in", "y_in", "a_in"))
for u, v in [("CABINE_SIEGE_INT_D_ASSISE", "CABINE_SIEGE_INT_G_ASSISE"), ("CABINE_SIEGE_INT_D_DOSSIER", "CABINE_SIEGE_INT_D_ACCOUDOIR"), ("CABINE_SIEGE_AR_D_DOSSIER", "CABINE_SIEGE_AR_ACCOUDOIR_CENTRAL"), ("CABINE_SIEGE_AR_D_ASSISE", "CABINE_SIEGE_INT_D_ASSISE"), ("CABINE_TABLE_BATTANT_AR", "CABINE_GOBELET_D"),
             ("CABINE_TABLE_BATTANT_AV", "CABINE_SIEGE_INT_D_ASSISE"), ("CABINE_TABLE_BATTANT_AR", "CABINE_SIEGE_AR_D_ASSISE"), ("CABINE_TABLE_BATTANT_AV", "CABINE_TABLE_BATTANT_AR"), ("CABINE_SIEGE_INT_D_ASSISE", "CABINE_ACCOUDOIR_PAROI_INT_D"), ("CABINE_SIEGE_AR_D_ASSISE", "CABINE_ACCOUDOIR_PAROI_AR_D"), ("CABINE_POCHETTE_BOUT_AR", "CABINE_POCHETTE_MILIEU"), ("CABINE_TRAPPE_OXYGENE_D", "CABINE_BOUCHE_LISEUSE_D2")]:
    c = croise(u, v); dire(c <= .15, f"{u[7:]} / {v[7:]} : " + ("libres" if c <= 0 else f"se touchent de {c * 25.4:.0f} mm"))
for n in ("CABINE_BOUCHE_LISEUSE_G1", "CABINE_BOUCHE_LISEUSE_G2", "CABINE_PORTE_CASQUE_AR_G"):   # le bord du disque reste dans le panneau de plafond
    o = D[n]; b = sum(o["x_in"]) / 2 + o["dim_mm"]["diametre"] / 50.8; l = float(np.interp(-sum(o["a_in"]) / 2, [170.9, 184., 217., 231., 240.], [9.4, 9.4, 9.0, 8.4, 8.0])); dire(b <= l + .1, f"{n} : bord a x {b:.2f}, panneau a {l:.2f}")
I = {os.path.basename(f) for f in glob.glob(R + "images/*")}; S = open(R + "sources.md", encoding="utf-8").read(); cit = set(re.findall(r"`(\d\d_[a-z0-9_]+\.jpg)`", S))
dire(len(I) <= 30, f"{len(I)} images"); dire(I == cit, f"images et sources identiques {I ^ cit}"); dire(not any("930" in i for i in I), "aucune image du 930")
dire(all(abs(43.25 - sum(o["a_in"]) / 2 - o["bras_centre_in"]) < .06 for o in J), "bras calcules justes"); dire(abs(D["CABINE_FILET_SEPARATION"]["bras_centre_in"] - 289.53) < .5, "bras du filet egal a celui du manuel")
Q = open(R + "questions.md", encoding="utf-8").read() + open(R + "faits_cabine.md", encoding="utf-8").read(); v = [i for i in re.findall(r"images/(\d\d_[a-z0-9_]+\.jpg)", Q) if i not in I]; dire(not v, f"images citees dans les textes presentes {v}")
F = open(R + "faits_cabine.md", encoding="utf-8").read(); fr = lambda x: (f"{x:g}").replace("-", "−").replace(".", ",")
for n, k in [("CABINE_ECRAN_CONFORT", "a_in"), ("CABINE_TABLE_PANNEAU", "a_in"), ("CABINE_TABLE_BATTANT_AR", "a_in"), ("CABINE_ACCOUDOIR_PAROI_INT_D", "a_in"), ("CABINE_ACCOUDOIR_PAROI_AR_D", "a_in"), ("CABINE_GOBELET_G", "a_in"), ("CABINE_TRAPPE_OXYGENE_D", "a_in"), ("CABINE_TRAPPE_OXYGENE_G", "a_in"), ("CABINE_TABLETTE_FIXE_D", "a_in")]:
    x = [fr(t) for t in D[n][k]]; dire(all(t in F for t in x), f"{n} : {x} aussi dans le texte")
lignes = F.split("\n"); t = [i for i, l in enumerate(lignes, 1) if l.startswith("|") and i < len(lignes) and lignes[i].startswith("|") and l.count("|") != lignes[i].count("|")]; dire(not t, f"tableaux reguliers {t}")
print("\n%d probleme(s)" % pb)
