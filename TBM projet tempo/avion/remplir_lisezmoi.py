# Remplit LISEZMOI_modele.md avec les chiffres lus dans les fichiers du projet.
#   d'abord : python budget_triangles.py <projet>/model json=<projet>/budget.json
#   python -X utf8 remplir_lisezmoi.py <projet> <modele.md> <sortie.md> "<phrase etat du paquet>" [tige]
import json, os, re, sys
from PIL import Image

J, MOD, SOR, ETAT = sys.argv[1:5]; TIGE = sys.argv[5] if len(sys.argv) > 5 else "65 mm, avion posé"
esp = lambda n: f"{n:,}".replace(",", " ")
virg = lambda x: ("%g" % float(x)).replace(".", ",")
M = [("Hélice (les deux versions)", "HELICE"), ("Capot", "CAPOT"), ("Moteur", "MOTEUR"), ("Train avant", "TRAIN"), ("Fuselage", "FUSELAGE"), ("Aile gauche", "AILE_GAUCHE"), ("Aile droite", "AILE_DROITE"), ("Train principal gauche", "TRAIN_GAUCHE"), ("Train principal droit", "TRAIN_DROIT"), ("Poste de pilotage simple", "POSTE"), ("Groupe de parc, sur demande", "GROUPE_PARC"), ("Cales d'une roue, sur demande", "CALES_AVANT")]
DEMANDE = ("GROUPE_PARC", "CALES_AVANT")      # affiches seulement quand on les appelle : hors du total de l'avion


M = [x for x in M if x[1] != "POSTE" or os.path.exists(os.path.join(J, "model", "TBM960_POSTE.xml"))]


def gltf(f): return json.load(open(os.path.join(J, "model", f), encoding="utf-8"))


def triangles(j, i=None):
    N = j["nodes"]
    if i is None: return sum(triangles(j, r) for r in j["scenes"][0]["nodes"])
    n = N[i]; t = 0
    if "mesh" in n: t = sum(j["accessors"][p["indices"]]["count"] // 3 for p in j["meshes"][n["mesh"]]["primitives"])
    return t + sum(triangles(j, c) for c in n.get("children", []))


def sommets(j):
    return sum(j["accessors"][a]["count"] for a in {p["attributes"]["POSITION"] for m in j.get("meshes", []) for p in m["primitives"]})


def bilan():
    """phrase tiree de budget.json (budget_triangles.py) : ce que le simulateur affiche au plus, selon la place de la camera"""
    f = os.path.join(J, "budget.json"); B = json.load(open(f, encoding="utf-8")); assert os.path.getmtime(f) >= max(os.path.getmtime(os.path.join(J, "model", x)) for x in os.listdir(os.path.join(J, "model")) if x.endswith(".xml")), "budget.json plus ancien que les modeles"
    k = lambda n: esp(int(round(n, -3))); F, O, G = B["ferme"], B["ouvert"], B.get("parc", B["ouvert"]); t = f"d'après un calcul sur {k(F['places'])} places de caméra autour de l'avion, le modèle en affiche moins de {k(F['moitie'])} pour la moitié d'entre elles, et moins de {k(F['p95'])} pour 95 %."
    return t + (f" Le conseil n'est dépassé que tout près de l'avion, surtout sous le nez : {k(F['plus'])} au plus capot fermé, {k(O['plus'])} capot ouvert, {k(G['plus'])} avec le groupe de parc et les cales." if G["plus"] > 1.5e6 else f" Au plus : {k(F['plus'])} capot fermé, {k(O['plus'])} capot ouvert, {k(G['plus'])} avec le groupe de parc et les cales.")


T, large, tot0, cache, puits, loin = [], 0, 0, 0, 0, 0
for nom, m in M:
    x = open(os.path.join(J, "model", f"TBM960_{m}.xml"), encoding="utf-8").read(); L = []
    for l in re.findall(r"<LOD\s+([^>]*?)/?>", x):
        f = re.search(r'ModelFile="([^"]+)"', l).group(1); s = re.search(r'minSize="([^"]+)"', l, re.I); j = gltf(f); t = triangles(j); L.append((t, s.group(1) if s else "0"))
        if len(L) == 1:
            if m not in DEMANDE: tot0 += t
            if m == "MOTEUR": cache, puits = (triangles(j, next(i for i, n in enumerate(j["nodes"]) if n["name"] == q)) for q in ("COMPARTIMENT_MOTEUR", "MOTEUR_PUITS"))
    T.append((nom, L)); large = max(large, len(L)); loin += 0 if m in DEMANDE else sommets(j)
tab = ["| Modèle | " + " | ".join(str(i) for i in range(large)) + " |", "|" + "---|" * (large + 1)]
for nom, L in T: tab.append(f"| {nom} | " + " | ".join([f"{esp(t)} ({virg(s)})" for t, s in L] + [""] * (large - len(L))) + " |")

taille = lambda n: " / ".join(dict.fromkeys(str(Image.open(os.path.join(J, "texture", f"TBM960_{n}_{k}.png")).size[0]) for k in ("ALBD", "COMP", "NORM") if os.path.exists(os.path.join(J, "texture", f"TBM960_{n}_{k}.png"))))
j = gltf("TBM960_FUSELAGE_LOD0.gltf"); noms = {n["name"] for n in j["nodes"]}
groupes = [("porte de cabine", ["PORTE_CABINE", "ESCALIER", "RAMPE"]), ("porte pilote et marchepied", ["PORTE_PILOTE", "MP_HAUT", "MP_BAS"]), ("coffre", ["PORTE_SOUTE"]), ("prise de parc", ["GPU_TRAPPE", "GPU_CABLE"]), ("issue de secours", ["ISSUE"]), ("oxygène", ["KARMAN_PORTE_OXY"]),
           ("gouvernes", ["QUEUE_DIRECTION", "QUEUE_PROFONDEUR_G", "QUEUE_PROFONDEUR_D"]), ("compensateurs", ["QUEUE_TAB_DIR", "QUEUE_TAB_PROF_G", "QUEUE_TAB_PROF_D"]), ("immatriculation", ["IMMAT_G", "IMMAT_D"])]
for _, l in groupes:
    for n in l: assert n in noms, n
anim = json.load(open(os.path.join(J, "fuselage.json"), encoding="utf-8"))["animations"]; assert {a["name"] for a in j["animations"]} == set(anim), "animations differentes"
R = {"ETAT_PAQUET": ETAT, "TIGE": TIGE, "SOMMETS_LOIN": esp(round(loin, -2)), "TABLE_LOD": "\n".join(tab),
     "BILAN_LOD": bilan(),
     "NOEUDS_FUSELAGE": ", ".join(", ".join(f"`{n}`" for n in l) + f" ({g})" for g, l in groupes), "ANIMATIONS_FUSELAGE": ", ".join(f"`{a}`" for a in anim)}
for n in ("FUSELAGE_AV", "FUSELAGE_AR", "EMPENNAGE", "OUVRANTS", "CABINE", "ETIQUETTES", "AILE", "VOILURE", "MECANISME_AILE", "TRAIN_PRINCIPAL", "AILE_ETIQUETTES"): R["T_" + n] = taille(n)
t = open(MOD, encoding="utf-8").read().replace("\r\n", "\n")
for k, v in R.items():
    assert "{{" + k + "}}" in t, k; t = t.replace("{{" + k + "}}", v)
reste = re.findall(r"\{\{[^}]*\}\}", t); assert not reste, reste
open(SOR, "w", encoding="utf-8", newline="\n").write(t); print("ecrit", SOR, len(t.splitlines()), "lignes"); print("\n".join(tab)); print(R["BILAN_LOD"]); print({k: v for k, v in R.items() if k.startswith("T_")})
