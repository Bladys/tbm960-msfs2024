# Ecrit faits_commandes.md depuis faits_commandes.json (tables et comptes) et textes_md.py (textes). Appel : ecrire_md.py JSON TEXTE_DU_PIM DOSSIER_FIGURES SORTIE_MD
import json
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textes_md as X

fjson, fpim, dfig, sortie = sys.argv[1:5]
J = json.load(open(fjson, encoding="utf-8"))
E = J["elements"]
AVANT = "avant MOD70-0800-00"
APRES = "après MOD70-0800-00"
S = [e for e in E if e["planche"] != AVANT]          # planche a construire
V = [e for e in E if e["planche"] == AVANT]
L = []
w = L.append


def cel(t):
    return str(t).replace("|", "\\|").replace("\n", " ").strip()


def fr(x):
    return str(x).replace(".", ",")


def table(entetes, lignes, droite=()):
    w("| " + " | ".join(entetes) + " |")
    w("|" + "|".join("---:" if i in droite else "---" for i in range(len(entetes))) + "|")
    for l in lignes:
        w("| " + " | ".join(cel(c) for c in l) + " |")
    w("")


def n(liste):
    return sum(e["nombre"] for e in liste)


POSTE = {"1", "2", "3", "4", "5", "6", "7", "8", "12"}
CABINE = {"9", "10", "11", "13", "14"}


def z(e):
    return e["zone"].split(".")[0]


def lieu(e):
    return "Poste" if z(e) in POSTE else "Cabine" if z(e) in CABINE else "Hors poste"


dis = [e for e in S if z(e) == "6" and e["genre"] in ("disjoncteur", "emplacement de disjoncteur vide")]
tot = {
    "lignes": len(S), "pieces": n(S),
    "commandes": n([e for e in S if e["classe"] == "commande"]), "temoins": n([e for e in S if e["classe"] == "témoin"]), "autres": n([e for e in S if e["classe"] == "autre"]),
    "poste": n([e for e in S if lieu(e) == "Poste"]), "cabine": n([e for e in S if lieu(e) == "Cabine"]), "ext": n([e for e in S if lieu(e) == "Hors poste"]),
    "cmd_poste": n([e for e in S if lieu(e) == "Poste" and e["classe"] == "commande"]),
    "anime": n([e for e in S if e["a_animer"]]), "anime_poste": n([e for e in S if e["a_animer"] and lieu(e) == "Poste"]),
    "dis_monte": n([e for e in dis if e["genre"] == "disjoncteur"]), "dis_vide": n([e for e in dis if e["genre"] != "disjoncteur"]),
    "avant": n(V), "gardes": n([e for e in S if e["genre"] == "volet de protection"]),
}
w(X.TETE.format(**tot))

# ---- 3. comptes
w("## 3. Comptes : la base du plan\n")
w("Planche comptée : celle d'après MOD70-0800-00. Les pièces en série sont comptées une par une (12 touches sous un écran = 12). "
  "« À animer » : la pièce bouge. Une commande tactile ne bouge pas : elle n'est donc pas dans cette colonne.\n")
w("### 3.1 Par panneau\n")
zones = list(OrderedDict((e["zone"], 0) for e in S))
lig = []
for k in zones:
    a = [e for e in S if e["zone"] == k]
    lig.append([k, len(a)] + [n([e for e in a if e["classe"] == c]) for c in ("commande", "témoin", "autre")] + [n(a), n([e for e in a if e["a_animer"]])])
lig.append(["**Total**"] + [f"**{sum(l[i] for l in lig)}**" for i in range(1, 7)])
table(["Panneau", "Lignes", "Commandes", "Témoins", "Autres pièces", "Pièces", "À animer"], lig, range(1, 7))
w("« Autres pièces » : lampes, prises, bouches d'air, plaquettes, portes, sièges, emplacements vides.\n")
w("### 3.2 Détail par panneau du poste\n")
pan = OrderedDict()
for e in S:
    if lieu(e) == "Poste" and z(e) not in ("6",):
        pan.setdefault((e["zone"], e["panneau"]), []).append(e)
lig = [[k[0].split(". ")[0] + ". " + k[1], n(a), n([e for e in a if e["classe"] == "commande"]), n([e for e in a if e["classe"] == "témoin"]), n([e for e in a if e["a_animer"]])] for k, a in pan.items()]
lig.append(["6. Panneau de disjoncteurs", n([e for e in S if z(e) == "6"]), n([e for e in S if z(e) == "6" and e["classe"] == "commande"]), 0, n([e for e in S if z(e) == "6" and e["a_animer"]])])
lig.sort(key=lambda l: int(l[0].split(".")[0]))
table(["Panneau", "Pièces", "Commandes", "Témoins", "À animer"], lig, range(1, 5))
w("### 3.3 Par genre\n")
g = defaultdict(Counter)
for e in S:
    g[e["genre"]][lieu(e)] += e["nombre"]
lig = [[k, c["Poste"], c["Cabine"], c["Hors poste"], sum(c.values())] for k, c in sorted(g.items(), key=lambda t: -sum(t[1].values()))]
lig.append(["**Total**"] + [f"**{sum(l[i] for l in lig)}**" for i in range(1, 5)])
table(["Genre", "Poste", "Cabine", "Hors poste", "Total"], lig, range(1, 5))
w("Poste = panneaux 1 à 8 et 12. Cabine = panneaux 9, 10, 11, 13 et 14. Hors poste = panneau 15.\n")
w("### 3.4 Par mouvement à animer\n")
g = defaultdict(Counter)
for e in S:
    g[e["mouvement"]][lieu(e)] += e["nombre"]
lig = [[k, c["Poste"], c["Cabine"], c["Hors poste"], sum(c.values())] for k, c in sorted(g.items(), key=lambda t: -sum(t[1].values()))]
table(["Mouvement", "Poste", "Cabine", "Hors poste", "Total"], lig, range(1, 5))
w(f"### 3.5 Pièces de l'ancienne planche ({n(V)}), à ne pas construire\n")
table(["Code", "Panneau", "Gravure", "Genre", "Page pdf"], [[e["code"], e["panneau"], e["gravure"], e["genre"], ", ".join(map(str, e["page"]))] for e in V])

# ---- 4. inventaire
w("## 4. Inventaire, panneau par panneau\n")
w(X.LEGENDE)
for k in zones:
    w(f"### {k}\n")
    if k in X.INTRO:
        w(X.INTRO[k] + "\n")
    if k.startswith("6."):
        a = [e for e in E if e["zone"] == k and e not in dis]
    else:
        a = [e for e in E if e["zone"] == k]
    grp = OrderedDict()
    for e in a:
        grp.setdefault(e["panneau"], []).append(e)
    for p, b in grp.items():
        w(f"**{p}**\n")
        lig = []
        for e in b:
            nom = e["gravure"] + (f" ×{e['nombre']}" if e["nombre"] > 1 else "")
            plus = [x for x in ("ancienne planche" if e["planche"] == AVANT else "nouvelle planche" if e["planche"] == APRES else "", e["option"]) if x]
            if plus:
                nom += " [" + ", ".join(plus) + "]"
            geste = e["mouvement"] + (" : " + e["sens"] if e["sens"] else "")
            cmd = e["fonction"] + (" Bouge ou change seul : " + e["bouge_seul"] + "." if e["bouge_seul"] else "")
            fin = e["source"] + (". " + e["note"] if e["note"] else "")
            lig.append([e["code"], e["repere"], nom, e["genre"], " / ".join(e["positions"]) or "—", e["repos"] or "—", geste, cmd, e["lumiere"] or "—", ", ".join(map(str, e["page"])), fin])
        table(["Code", "Rep.", "Gravure", "Genre", "Positions", "Repos", "Geste", "Commande", "Lumière, CAS", "Pages pdf", "Source et note"], lig)

# ---- 5. disjoncteurs
w(X.DISJ.format(**tot))
par = OrderedDict()
for e in dis:
    par.setdefault(e["panneau"], []).append(e)
for p, b in par.items():
    w(f"**{p}**\n")
    lig = []
    for e in b:
        fonc, _, bar = e["fonction"].rpartition(" — barre ")
        if e["gravure"] == "(sans gravure)":
            etat = "trou sans gravure"
        elif "à monter" in e["note"]:
            etat = "dessiné vide, à monter [E]"
        elif e["genre"] == "disjoncteur":
            etat = "monté" + (", option" if e["option"] else "")
        else:
            etat = "vide, option"
        lig.append([e["repere"].split("-")[1], e["gravure"], bar, fonc or "Réserve", etat, f"{fr(e['position_relative']['x_pct'])} ; {fr(e['position_relative']['y_pct'])}", ", ".join(str(q) for q in e["page"] if q not in (798, 653))])
    table(["Place", "Gravure", "Barre", "Protège", "Sur la figure", "x ; y (%)", "Pages pdf"], lig)
bar = defaultdict(Counter)
for e in dis:
    b = e["fonction"].rpartition(" — barre ")[2]
    bar[b]["places"] += 1
    bar[b]["gravés"] += e["gravure"] != "(sans gravure)"
    bar[b]["à monter"] += e["genre"] == "disjoncteur"
w("**Bilan par barre**\n")
lig = [[b, bar[b]["places"], bar[b]["gravés"], bar[b]["à monter"]] for b in ("ESS BUS 1", "ESS BUS 2", "BUS 1", "BUS 2", "BUS 3", "BATT BUS")]
lig.append(["**Total**"] + [f"**{sum(l[i] for l in lig)}**" for i in (1, 2, 3)])
table(["Barre", "Places", "Gravées", "Disjoncteurs à monter"], lig, (1, 2, 3))
w(X.DISJ_FIN)

# ---- 6 a 13
w(X.SUITE)
w("**Positions mesurées**, en % de la largeur et de la hauteur du cadre, depuis le coin haut gauche.\n")
cad = {c["panneau"].split(" (")[0]: c for c in J["cadres_mesures"]}
lig = []
for p, titre in (("EXT LIGHTS", "EXT LIGHTS"), ("INT LIGHTS", "INT LIGHTS"), ("ELECTRIC POWER", "ELECTRIC POWER"), ("ENGINE / FUEL", "ENGINE / FUEL"), ("Panneau latéral gauche", "Panneau latéral gauche"),
                 ("DE ICE SYSTEM", "DE ICE SYSTEM"), ("LANDING GEAR", "LANDING GEAR"), ("PARK BRAKE", "PARK BRAKE"), ("PRESSURIZATION", "PRESSURIZATION et ECS"), ("ECS", "PRESSURIZATION et ECS"), ("AFCS (commande du pilote automatique)", "AFCS")):
    c = cad[titre]
    d = c.get("cadre_pt")
    dim = f"{fr(d[0])} × {fr(d[1])} pt" if d else f"{c['cadre_px'][0]} × {c['cadre_px'][1]} px"
    pts = " ; ".join(f"{e['gravure']} : {fr(e['position_relative']['x_pct'])} / {fr(e['position_relative']['y_pct'])}" for e in S if e["panneau"] == p and e["position_relative"])
    lig.append([p, f"{c['figure']} (p. {c['page']})", dim, pts])
table(["Panneau", "Figure", "Cadre", "Élément : x / y"], lig)
w(X.FIN)

# ---- 14. images
brut = open(fpim, encoding="utf-8", errors="replace").read()
m = re.split(r"===== pdf page (\d+) =====", brut)
P = {int(m[i]): m[i + 1] for i in range(1, len(m), 2)}
w("## 14. Images de référence rendues à 300 points par pouce\n")
w(f"Dossier : `{dfig}`. Format 1655 × 2480 px, soit 397 × 595 points PDF (1 point = 4,17 px). Chaque image a été ouverte et regardée.\n")
lig = []
for f in sorted(os.listdir(dfig)):
    p = int(re.search(r"(\d+)", f).group(1))
    t = re.findall(r"^(?:Figure|Key to Figure)\s+[\dA-Z.]+.*$", P[p], re.M)
    t = " ; ".join(x.strip() for x in t) if t else "Plaquettes de la section 2.9" if p < 100 else "Tableau de voyants"
    q = re.findall(r"Page\s+(\d+A?\.\d+\.\d+)", P[p])
    lig.append([f, q[-1] if q else "—", t])
table(["Image", "Page du manuel", "Contenu"], lig)
w(X.SOURCES)

with open(sortie, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(L).rstrip() + "\n")
print(tot)
print(len(L), "blocs ;", os.path.getsize(sortie), "octets")
