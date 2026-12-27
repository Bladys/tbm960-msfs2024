# -*- coding: utf-8 -*-
"""parite.py : chaque composant de l'ancien poste (TBM960_POSTE.xml de la 0.7.0) et l'endroit ou sa fonction se retrouve dans le nouveau XML de la copie. Ecrit integration/parite.md.
Un changement de code que personne n'a relu est signale « A RELIRE » : son empreinte n'est pas dans RELU."""
import collections, difflib, hashlib, html, json, os, re, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); I = ICI + "/.."; sys.path.insert(0, ICI); import lieux; VIEUX = lieux.T + "/avion/projet/model/TBM960_POSTE.xml"; NEUF = lieux.DST + "/model/TBM960_COCKPIT.xml"; I = lieux.RACINE
P = r"\t\t<Component ID=\"([^\"]+)\">(.*?)\n\t\t</Component>\n"; lit = lambda p: open(p, encoding="utf-8").read(); comps = lambda t: dict(re.findall(P, t, re.S))
NEUTRE = re.compile(r"NODE_ID\w*|COMPONENT_ID|IN_BASE_NAME|ANIM_NAME\w*|PART_ID|SOUND_\w+|TOOLTIPS_TITLE\w*|\w+_ANIM_PERCENT|NB_INCREMENT_FOR_FULL_RANGE|ANIM_CODE")


def feuilles(t): t = re.sub(r"<!--.*?-->", "", t, flags=re.S); return [((a + " " + b.strip()) if a == "UseTemplate" else a, re.sub(r"\s+", " ", html.unescape(c)).strip()) for a, b, c in re.findall(r"<(\w+)([^<>]*)>([^<]*)", t) if c.strip() or a == "UseTemplate"]
def utiles(t): return collections.Counter("%s = %s" % f for f in feuilles(t) if not NEUTRE.fullmatch(f[0]))
def ecart(a, b): A, B = utiles(a), utiles(b); d = sorted(["-" + k for k in (A - B)] + ["+" + k for k in (B - A)]); return d, hashlib.md5("\n".join(d).encode()).hexdigest()[:8] if d else ""


# famille, ancien composant, ce que fait la fonction, nouveaux composants s'ils ont change de nom
F = [
    ("Vol", "VOLANTS", "Volants : roulis et tangage", ["VOLANTS", "VOLANT_D"]), ("Vol", "PALONNIERS", "Palonniers et freins des quatre pédales", ["PALONNIER_GG", "PALONNIER_GD", "PALONNIER_DG", "PALONNIER_DD"]),
    ("Vol", "MASQUE_VOLANT_G", "Clic au pied du volant pilote : le masquer ou le montrer", None), ("Vol", "MASQUE_VOLANT_D", "Même chose, volant de droite", None), ("Vol", "VOLANT_G_VISIBLE", "Volant pilote masqué (aussi par les vues 29 et 32)", None), ("Vol", "VOLANT_D_VISIBLE", "Volant de droite masqué", None),
    ("Vol", "FREIN_SOURIS_GG", "Frein gauche au clic, pédale pilote gauche", None), ("Vol", "FREIN_SOURIS_GD", "Frein droit au clic, pédale pilote droite", None), ("Vol", "FREIN_SOURIS_DG", "Frein gauche au clic, place droite", None), ("Vol", "FREIN_SOURIS_DD", "Frein droit au clic, place droite", None), ("Vol", "FREINS_SOURIS", "Montée progressive du freinage à la souris (0,7 s)", None),
    ("Vol", "COMPENSATEURS_VOLANT_G", "Chapeau du volant pilote : compensateurs de profondeur et de direction", None), ("Vol", "COMPENSATEURS_VOLANT_D", "Chapeau du volant de droite", None), ("Vol", "DISC_VOLANT_G", "AP/TRIM DISC, volant pilote", None), ("Vol", "DISC_VOLANT_D", "AP/TRIM DISC, volant de droite", None),
    ("Vol", "COMPENSATEUR_PROFONDEUR", "Grande molette de profondeur", None), ("Vol", "COMPENSATEUR_AILERONS", "Interrupteur du compensateur d'ailerons", None), ("Vol", "COMPENSATEURS", "Vitesse des compensateurs électriques (20 fois par seconde)", None),
    ("Moteur et hélice", "MANETTE", "Manette des gaz, butée de ralenti et inversion", None), ("Moteur et hélice", "GACHETTE", "Gâchette d'inversion", None), ("Moteur et hélice", "GND_FEATHER_GARDE", "Cache de GND FEATHER", None), ("Moteur et hélice", "GND_FEATHER", "GND FEATHER : hélice en drapeau au sol", None), ("Moteur et hélice", "LEGENDE_GND_FEATHER", "Inscription ON", None),
    ("Moteur et hélice", "CAPOT_MOTEUR", "Cache de ENGINE MODE", None), ("Moteur et hélice", "ENGINE_MODE", "ENGINE MODE : arrêt du moteur", None), ("Moteur et hélice", "DEMARREUR", "STARTER : départ, abandon, ventilation", None), ("Moteur et hélice", "ALLUMAGE", "IGNITION : AUTO ou ON", None), ("Moteur et hélice", "LEGENDE_ALLUMAGE_AUTO", "Inscription AUTO", None), ("Moteur et hélice", "LEGENDE_ALLUMAGE_ON", "Inscription ON", None), ("Moteur et hélice", "AUTO_MOTEUR", "Position des commandes du moteur suivie par le simulateur", None),
    ("Carburant", "SELECTEUR_CARBURANT", "Sélecteur de réservoir, avec le verrou de OFF", None), ("Carburant", "AUX_BP", "AUX BP : pompe électrique", None), ("Carburant", "FUEL_SEL", "FUEL SEL : AUTO ou MAN", None), ("Carburant", "SHIFT", "SHIFT : changer de réservoir", None), ("Carburant", "LEGENDE_FUEL_AUTO", "Inscription AUTO", None), ("Carburant", "LEGENDE_FUEL_MAN", "Inscription MAN", None), ("Carburant", "AUTO_CARBURANT", "Changement automatique (75 s au sol, 300 s en vol) et pompe AUTO", None),
    ("Électricité", "BARRE_SECOURS", "Barre de coupure jaune", None), ("Électricité", "SOURCE", "SOURCE : OFF, BATT, GPU", None), ("Électricité", "GENERATRICE", "GENERATOR : OFF, MAIN, ST-BY", None), ("Électricité", "RESET_MAIN", "Réarmement MAIN", None), ("Électricité", "RESET_STBY", "Réarmement ST-BY", None), ("Électricité", "AP_TRIMS", "AP/TRIMS : OFF, AP OFF, ON", None), ("Électricité", "AUTO_ELECTRICITE", "Réseau suivi par les positions des commandes", None),
    ("Train, volets, freins", "TRAIN", "Levier de train", None), ("Train, volets, freins", "FREIN_PARC", "PARK BRAKE", None), ("Train, volets, freins", "CHECK_DOWN", "CHECK DOWN", None), ("Train, volets, freins", "LIGHT_TEST", "LIGHT TEST", None), ("Train, volets, freins", "TRAIN_SURVEILLANCE", "Temps de sortie du train, mouvement", None), ("Train, volets, freins", "VERTE_N", "Verte avant", None), ("Train, volets, freins", "VERTE_L", "Verte gauche", None), ("Train, volets, freins", "VERTE_R", "Verte droite", None), ("Train, volets, freins", "GEAR_UNSAFE", "Rouge GEAR UNSAFE après 15 s", None), ("Train, volets, freins", "LEVIER_TRAIN", "Lumière du levier pendant la manœuvre", None), ("Train, volets, freins", "VOLETS", "Levier de volets, trois crans", None),
    ("Éclairage", "FEUX_EXT", "Phares : OFF, TAXI, LDG", None), ("Éclairage", "FEUX_NAV", "Feux de navigation", None), ("Éclairage", "FEUX_ECLATS", "Feux à éclats", None), ("Éclairage", "FEUX_PULSE", "PULSE", None), ("Éclairage", "LUM_CABINE", "CABIN", None), ("Éclairage", "LUM_ACCES", "ACCESS", None), ("Éclairage", "LUM_PANNEAU", "PANEL : éclairage de la planche", None), ("Éclairage", "TEST", "TEST des voyants", None), ("Éclairage", "AUTO_FEUX", "Feux et phares suivis par le simulateur", None), ("Éclairage", "AUTO_LENT", "Luminosité des écrans et des voyants selon le jour, allumage AUTO", None),
    ("Alarmes", "MASTER_WARNING", "Bouton MASTER WARNING : acquitter", None), ("Alarmes", "MASTER_CAUTION", "Bouton MASTER CAUTION : acquitter", None), ("Alarmes", "LUEUR_WARNING", "Rouge clignotant tant que non acquitté", None), ("Alarmes", "LUEUR_CAUTION", "Ambre fixe tant que non acquitté", None), ("Alarmes", "ALARMES", "Calcul des alarmes et du klaxon de train (détail plus bas)", None),
    ("Écrans et divers", "ECRAN_G", "Allumage de l'écran pilote", None), ("Écrans et divers", "ECRAN_C", "Allumage de l'écran central", None), ("Écrans et divers", "ECRAN_D", "Allumage de l'écran de droite", None), ("Écrans et divers", "PARE_SOLEIL_G", "Pare-soleil pilote", None), ("Écrans et divers", "PARE_SOLEIL_D", "Pare-soleil de droite", None), ("Écrans et divers", "POSTE_VIBRATION", "Vibration de la planche", ["POSTE_VIBRATION_X", "POSTE_VIBRATION_Y"]), ("Écrans et divers", "CONFIG", "Réglages communs du fichier", None)]
RELU = json.load(open(ICI + "/parite_relu.json", encoding="utf-8")) if os.path.exists(ICI + "/parite_relu.json") else {}


def bits(t, var):
    """{valeur du bit: condition} lues dans le composant ALARMES"""
    c = html.unescape(re.sub(r"<!--.*?-->", "", comps(t)["ALARMES"], flags=re.S)); return re.sub(r"\s+", " ", c)


if __name__ == "__main__":
    v, n = lit(VIEUX), lit(NEUF); A, B = comps(v), comps(n); assert {f[1] for f in F} == set(A), (set(A) ^ {f[1] for f in F}); L, bilan, relire, manque = [], collections.Counter(), [], []
    noeud = lambda c: next((x for k, x in feuilles(B[c]) if k in ("NODE_ID", "IN_BASE_NAME", "ANIM_NAME")), "")
    for fam, a, quoi, vers in F:
        C = vers or [a]; la = [c for c in C if c in B]
        if len(la) < len(C): etat = "**manque : %s**" % ", ".join(c for c in C if c not in B); bilan["manque"] += 1; manque.append((a, quoi))
        elif vers: etat = "repris sous d'autres noms" + (" ; " + RELU[a][1] if a in RELU else ""); bilan["repris"] += 1
        else:
            d, h = ecart(A[a], B[a])
            if not d: etat = "repris à l'identique"; bilan["identique"] += 1
            elif RELU.get(a, [""])[0] == h: etat = "repris, " + RELU[a][1]; bilan["repris"] += 1
            else: etat = "**À RELIRE**"; bilan["a relire"] += 1; relire.append((a, h, d))
        L.append((fam, a, quoi, ", ".join(la), ", ".join(dict.fromkeys(noeud(c) for c in la if noeud(c))), etat))
    if "relire" in sys.argv:
        for a, h, d in relire: print("====", a, h); [print("   ", x[:int(sys.argv[2]) if len(sys.argv) > 2 else 400]) for x in d]
        print(dict(bilan)); sys.exit()
    ecrits = lambda t: set(re.findall(r"\(&gt;L:1:(TBM960_\w+)", t)) | set(re.findall(r"\(>L:1:(TBM960_\w+)", t)); perdues = sorted(ecrits(v) - ecrits(n)); W = {}
    for d, _, X in os.walk(lieux.AVION + "/paquet/PackageSources"):
        for f in X:
            if f.endswith((".xml", ".js", ".cfg", ".html")) and f != "TBM960_POSTE.xml":
                t = lit(d + "/" + f) if not f.endswith(".cfg") else open(d + "/" + f, encoding="utf-8", errors="replace").read()
                for x in ecrits(v):
                    if re.search(r"\b%s\b" % x, t): W.setdefault(x, set()).add(f)
    memes = lambda k: bits(v, k) == bits(n, k); s = lit(ICI + "/parite_texte.md"); tab = []
    for fam in dict.fromkeys(f[0] for f in F): tab += ["", "### " + fam, "", "| Ancien composant | Fonction | Nouveau | Nœud | État |", "|---|---|---|---|---|"] + ["| `%s` | %s | %s | %s | %s |" % (a, q, "`%s`" % c if c and c != a else ("même nom" if c else "—"), "`%s`" % no.replace(", ", "`, `") if no else "—", e) for f, a, q, c, no, e in L if f == fam]
    s = s.replace("{{BILAN}}", "%d composants dans l'ancien poste : %d repris à l'identique, %d repris avec un changement relu, %d à relire, %d qui manquent" % (len(F), bilan["identique"], bilan["repris"], bilan["a relire"], bilan["manque"])).replace("{{DATE}}", time.strftime("%d/%m/%Y %H h %M")).replace("{{TABLE}}", "\n".join(tab).strip())
    s = s.replace("{{ALARMES}}", "Le calcul est **le même, mot pour mot**, que dans la 0.7.0 (comparaison automatique)." if memes("ALARMES") else "**Le calcul a changé : à relire.**").replace("{{PERDUES}}", ", ".join("`%s`" % x for x in perdues) or "aucune").replace("{{PARTAGEES}}", "\n".join("| `%s` | %s | %s |" % (x, ", ".join(sorted(f)), "oui" if x not in perdues else "**non**") for x, f in sorted(W.items())))
    s = s.replace("{{MANQUE}}", "\n".join("- `%s` : %s." % m for m in manque) or "- Rien.")
    open(I + "/parite.md.neuf", "w", encoding="utf-8", newline="\n").write(s); os.replace(I + "/parite.md.neuf", I + "/parite.md"); print("parite.md :", dict(bilan), "; a relire :", [a for a, _, _ in relire], "; manque :", [m[0] for m in manque], "; variables plus ecrites :", perdues)
