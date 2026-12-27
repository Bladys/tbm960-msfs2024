# Assemble faits_msfs_technique.md et faits_msfs_technique.json à partir des parties, de l'attribution et du relevé du kit.
import json, glob, re, collections, datetime
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/"
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
a = json.load(open(R + "brouillon/attribution.json", encoding="utf-8"))
kit = json.load(open(R + "kit/gabarits_du_kit.json", encoding="utf-8"))["Asobo_EX1"]
elts = json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]
c = {e["code"]: e for e in elts}
court = lambda g: g.replace("ASOBO_CT_", "").replace("ASOBO_IT_HANDLING_", "").replace("ASOBO_GT_", "").replace("ASOBO_", "").replace("_Template", "")

# jeux de positions : POS_0 en bas ou à gauche, puis en montant ou vers la droite
JEUX = [
 ("TBM_OFF_ON_Settings", ["OFF", "ON"], "SUP-003 SUP-004 SUP-005 SUP-007 SUP-008 GAU-003 GAU-012 GAU-018 GAU-020 GAU-021 GAU-022 GAU-023 GAU-024 CEN-046 CON-008 SIE-022 EXT-014", "sert aussi aux disjoncteurs : ON = tiré"),
 ("TBM_ON_OFF_Settings", ["ON", "OFF"], "SUP-035", "**sens inversé sur l'avion** : ON en bas"),
 ("TBM_DEPLOY_STBY_Settings", ["DEPLOY", "STBY"], "SUP-033", "sens inversé : DEPLOY en bas ; sous garde"),
 ("TBM_ISOLE_NORMAL_Settings", ["ISOLE", "NORMAL"], "SUP-011", "barre de coupure ; ramène SOURCE et GENERATOR à OFF"),
 ("TBM_OFF_BATT_GPU_Settings", ["OFF", "BATT", "GPU"], "SUP-012", ""),
 ("TBM_OFF_MAIN_STBY_Settings", ["OFF", "MAIN", "STBY"], "SUP-013", "cran vers STBY : tirer pour déverrouiller"),
 ("TBM_OFF_RUN_Settings", ["OFF", "RUN"], "SUP-014", "sous garde"),
 ("TBM_AUTO_ON_Settings", ["AUTO", "ON"], "SUP-016", "poussoir lumineux"),
 ("TBM_OFF_ON_AUTO_Settings", ["OFF", "ON", "AUTO"], "SUP-017", "AUTO en haut, ON au milieu"),
 ("TBM_AUTO_MAN_Settings", ["AUTO", "MAN"], "SUP-018 GAU-019", "poussoir lumineux"),
 ("TBM_OFF_ABORT_Settings", ["OFF", "ON_ABORT"], "SUP-020", "ON_ABORT revient tout seul : POS_ON_ABORT_MOMENTARY_RELEASE_TARGET = OFF"),
 ("TBM_OFF_APOFF_ON_Settings", ["OFF", "AP_OFF", "ON"], "SUP-021", ""),
 ("TBM_OFF_TAXI_LDG_Settings", ["OFF", "TAXI", "LDG"], "SUP-002", "rotacteur ; du bas gauche au haut gauche"),
 ("TBM_NORMAL_SECOURS_Settings", ["NORMAL", "SECOURS"], "GAU-001 DRO-004 DRO-006 DRO-007 SOL-003", "poussoir, ou tirette tirée = SECOURS"),
 ("TBM_MICRO_MASQUE_Settings", ["MICRO", "MASQUE"], "GAU-016", "sous volet"),
 ("TBM_FMS_MAN_Settings", ["FMS", "MAN"], "CEN-027", "couronne ; FMS à gauche"),
 ("TBM_NORM_DUMP_Settings", ["NORM", "DUMP"], "CEN-040", "sous garde"),
 ("TBM_OFFRST_AUTO_Settings", ["OFF_RST", "AUTO"], "CEN-042", "cran entre les deux"),
 ("TBM_VENTILATION_Settings", ["OFF", "AUTO", "V1", "V2", "V3", "V4"], "CEN-043", "angles inégaux (180, 249, 304, 358, 51, 120 degrés) : POS_…_ANIM_PERCENT"),
 ("TBM_CABINE_POSTE_Settings", ["CABINE", "POSTE"], "CEN-045", ""),
 ("TBM_L_R_OFF_Settings", ["L", "R", "OFF"], "CON-010", "angles -64, +64 et 180 degrés ; cran vers OFF ; tourne tout seul en AUTO"),
 ("TBM_L_NEUTRE_R_Settings", ["L", "NEUTRE", "R"], "CON-007", "rappel au centre des deux côtés"),
 ("TBM_NORM_EMER_Settings", ["NORM", "EMER"], "DIS-001", "NORM à gauche ; sous garde"),
 ("TBM_LOW_OFF_HI_Settings", ["LOW", "OFF", "HI"], "SIE-001", "six exemplaires : IE_NAME_UID"),
 ("TBM_ARM_ON_Settings", ["ARM_OFF", "ON"], "SUP-022 EXT-016", "sens haut et bas à vérifier sur photo"),
 ("TBM_NORMAL_100_Settings", ["N", "PUR_100"], "SIE-017", "masque d'équipage"),
 ("TBM_NORMAL_URGENCE_Settings", ["NORMAL", "EMERGENCY"], "SIE-018", "masque d'équipage"),
]
# réglages du kit qui apportent déjà leurs positions : train (UP, DOWN), frein de parc (RELEASED, ON), volets, sortie (OFF, ON)
faits_par_kit = {"GAU-029", "GAU-033", "CON-005", "POR-011"}
connus = {x["code"] for x in a["commandes"]}
for n, p, l, r in JEUX:
    for k in l.split():
        assert k in connus, (n, k)
couverts = {k for j in JEUX for k in j[2].split()} | faits_par_kit
reste = [x["code"] for x in a["commandes"] if court(x["gabarit"]) in ("Switch", "Toggleable_Button", "Knob") and x["code"] not in couverts and "avant" not in (x["planche"] or "") and x["niveau"] != "decor"]
print("commandes à positions sans jeu :", reste)

# tableau d'attribution
NOMS = [("TBM960_Plafond", "Panneau du haut et plafond"), ("TBM960_Planche", "Planche"), ("TBM960_Avionique", "Écrans et leurs cadres"), ("TBM960_Console", "Console et plancher"),
        ("TBM960_Disjoncteurs", "Tableau de droite, hors disjoncteurs"), ("TBM960_Volants", "Volants et palonniers"), ("TBM960_Cabine", "Sièges, masques, portes côté intérieur"),
        ("TBM960_Fuselage (hors poste)", "Hors du poste"), ("TBM960_Fuselage (déjà fait)", "Déjà fait dans le module extérieur")]
niv = collections.Counter(x["niveau"] for x in a["commandes"])
SENS = [("kit", "réglage du kit, prêt à l'emploi"), ("kit+maison", "réglage du kit, plus un peu de logique à nous"), ("G3000", "commande de l'avionique officielle"), ("maison", "logique entièrement à nous"),
        ("decor", "pièce mobile sans système derrière"), ("fait", "ouvrant déjà animé dans le module extérieur")]
t = ["**%d commandes et %d disjoncteurs**, plus %d disjoncteurs d'option (emplacements vides sur la figure du manuel).\n" % (len(a["commandes"]), len(a["disjoncteurs"]), len(a["disjoncteurs_en_option"])),
     "| Niveau | Nombre | Sens |", "|---|---|---|"]
t += ["| %s | %d | %s |" % (k, niv[k], s) for k, s in SENS]
assert sum(niv.values()) == sum(niv[k] for k, _ in SENS)
t += ["\nDans les tableaux, le gabarit est abrégé : `Switch` = `ASOBO_CT_Switch_Template`, `Add_Cover_Helper` = `ASOBO_Add_Cover_Helper`, etc. Les réglages gardent leur nom entier. « avant MOD » = planche d'avant MOD70-0800-00, à ne pas construire.\n"]
cel = lambda s: str(s).replace("|", "/").replace("\n", " ")
for m, titre in NOMS:
    l = [x for x in a["commandes"] if x["module"] == m]
    if not l: continue
    reels = [x for x in l if x["niveau"] != "decor"]
    dec = [x for x in l if x["niveau"] == "decor"]
    t.append("\n**%s** — `%s`, %d commandes\n" % (titre, m.split(" ")[0], len(l)))
    if reels:
        t += ["| Code | Gravure | Gabarit | Réglage du kit | Événement ou variable | Niveau |", "|---|---|---|---|---|---|"]
        for x in reels:
            g = x["gravure"] + (" ×%s" % x["nombre"] if x["nombre"] not in (1, "1", None) else "") + (" (avant MOD)" if "avant" in (x["planche"] or "") else "")
            t.append("| %s | %s | %s | %s | %s | %s |" % (x["code"], cel(g), court(x["gabarit"]), "`%s`" % x["reglage_du_kit"] if x["reglage_du_kit"] else "—", cel(x["evenement_ou_variable"]), x["niveau"]))
    if dec:
        g = collections.OrderedDict()
        for x in dec: g.setdefault(court(x["gabarit"]), []).append(x["code"])
        t.append("\nDécor animé : " + " ; ".join("%s : %s" % (k, ", ".join(v)) for k, v in g.items()) + ".")
b = collections.OrderedDict()
for d in a["disjoncteurs"]: b.setdefault(d["barre"], []).append(d)
t += ["\n**Disjoncteurs** — `ASOBO_CT_Toggleable_Button_Template`, réglage `ASOBO_Line_Breaker_Settings_Config`, `LINE_ID` = `'Ligne_<NOM>'_n`\n", "| Barre | Nombre | Ceux dont le circuit agit tout seul dans le simulateur |", "|---|---|---|"]
for k, l in b.items():
    nat = ["%s (`%s`)" % (d["gravure"], d["type_de_circuit_propose"].replace("CIRCUIT_", "")) for d in l if d["effet_natif"] == "oui"]
    t.append("| %s | %d | %s |" % (k, len(l), " ; ".join(nat) or "la barre entière" if k.startswith("ESS BUS 1 et") or not nat else " ; ".join(nat)))
t += ["\nLes types de circuit sont proposés. [E] Les autres disjoncteurs coupent un circuit que nos comportements, `panel.xml` ou nos programmes doivent lire.\n",
      "### 2.15 Jeux de positions à écrire\n", "Règle du kit : la première position est en bas ou à gauche. [D:mb-poste] Positions relevées dans `faits_commandes.md`. [CO]\n", "| Nom proposé | POS_0, POS_1… | Commandes | À savoir |", "|---|---|---|---|"]
for n, p, l, r in JEUX: t.append("| `%s` | %s | %s | %s |" % (n, ", ".join(p), ", ".join(l.split()), r))
t.append("\n%d jeux à écrire. Le train, le frein de parc, les volets et la poignée de sortie prennent les positions de leur réglage du kit : `UP` et `DOWN`, `RELEASED` et `ON`, crans des volets, `OFF` et `ON`. [K]" % len(JEUX))
tab = "\n".join(t)

parts = [open(p, encoding="utf-8").read() for p in sorted(glob.glob(R + "brouillon/partie_*.md"))]
txt = "\n".join(x.strip("\n") + "\n" for x in parts)
assert txt.count("@@TABLEAU_ATTRIBUTION@@") == 1
txt = txt.replace("@@TABLEAU_ATTRIBUTION@@", tab)
open(F + "faits_msfs_technique.md", "w", encoding="utf-8", newline="\n").write(txt)
print("md :", len(txt), "caractères,", txt.count("\n"), "lignes")

# JSON
cites = sorted(set(re.findall(r"`(ASOBO_[A-Za-z0-9_]+)`", txt)) | {x["gabarit"] for x in a["commandes"]})
nomkit = lambda n: kit[n] if isinstance(kit, dict) else None
j = {"titre": "Le poste du TBM 960 dans Microsoft Flight Simulator 2024 : attribution des gabarits et réglages", "date": "2026-12-23",
 "avertissement": "Rien n'a été essayé dans le simulateur. Attribution proposée [E] ; noms de gabarits, de réglages et d'événements contrôlés dans le kit 1.8.1 et la documentation 1.8.2.",
 "genere_par": "recherche/msfs_technique/scripts/fabrique_final.py",
 "versions": {"simulateur": "1.9.37.0", "kit": "1.8.1 (2603316)", "documentation": "1.8.2", "module_blender": "io_scene_gltf2_msfs_2024 8.4.1", "wwise_demande": "2022.1.13 (8454)"},
 "niveaux": dict(SENS), "compte_par_niveau": dict(niv),
 "commandes": a["commandes"], "disjoncteurs": a["disjoncteurs"], "disjoncteurs_en_option": a["disjoncteurs_en_option"],
 "jeux_de_positions": [{"nom": n, "positions": p, "commandes": l.split(), "a_savoir": r} for n, p, l, r in JEUX],
 "barres": ["MAIN_BUS", "BATT_BUS", "ESS_BUS_1", "ESS_BUS_2", "BUS_1", "BUS_2", "BUS_3", "BUS_4", "BUS_5"],
 "circuits_sans_effet_natif": ["CIRCUIT_XML", "CIRCUIT_PFD", "CIRCUIT_MFD", "CIRCUIT_ADC_AHRS", "CIRCUIT_ADF_DME", "CIRCUIT_INTERACTIVE_POINT"],
 "ecrans": [{"ecran": e, "fichier": f, "taille": s, "materiau": m} for e, f, s, m in (
   ("PFD 1", "NavSystems/WTG3000v2/PFD/WTG3000_PFD.html?Index=1", [1280, 800], "TBM_ECRAN_PFD1"), ("PFD 2", "NavSystems/WTG3000v2/PFD/WTG3000_PFD.html?Index=2", [1280, 800], "TBM_ECRAN_PFD2"),
   ("MFD", "NavSystems/WTG3000v2/MFD/WTG3000_MFD.html", [1280, 800], "TBM_ECRAN_MFD"), ("GTC 1", "NavSystems/WTG3000v2/GTC/WTG3000_GTC.html?Index=1", [1280, 768], "TBM_ECRAN_GTC1"),
   ("GTC 2", "NavSystems/WTG3000v2/GTC/WTG3000_GTC.html?Index=2", [1280, 768], "TBM_ECRAN_GTC2"), ("MD302", "à écrire", None, "TBM_ECRAN_MD302"))],
 "emissif_ecran_cd_m2": 3500,
 "pieces": [{"nom": n, "contenu": k, "triangles_niveau_0": t0, "triangles_niveau_1": t1, "triangles_niveau_2": t2} for n, k, t0, t1, t2 in (
   ("TBM960_Poste", "coque, planchers, garnitures, collisions, occulteur, vitres intérieures, gabarits partagés", 35000, 12000, 3000),
   ("TBM960_Planche", "planche, auvent, pare-soleil, panneaux gauche, centre et droite", 30000, 6000, 1500),
   ("TBM960_Plafond", "panneau du haut, lampes, oxygène", 15000, 2000, 500),
   ("TBM960_Console", "manette unique, volets, compensateurs, carburant, trappe du train de secours", 20000, 4000, 800),
   ("TBM960_Disjoncteurs", "tableau de droite", 12000, 800, 200),
   ("TBM960_Volants", "deux volants et quatre pédales", 28000, 8000, 1500),
   ("TBM960_Avionique", "écrans, cadres, molettes des écrans, instrument de secours", 20000, 2000, 400),
   ("TBM960_Cabine", "sièges, ceintures posées, tablette, bouches d'air, portes côté intérieur", 40000, 14000, 3500))],
 "budget_officiel_triangles": {"petit": 150000, "moyen": 200000, "grand": 400000, "tres_grand": 500000}}
s = [sum(p[k] for p in j["pieces"]) for k in ("triangles_niveau_0", "triangles_niveau_1", "triangles_niveau_2")]
assert s == [200000, 48800, 11400], s
json.dump(j, open(F + "faits_msfs_technique.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("json :", len(json.dumps(j, ensure_ascii=False)), "caractères ; jeux", len(JEUX), "; somme des pièces", s)
