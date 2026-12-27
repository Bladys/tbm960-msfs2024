# -*- coding: utf-8 -*-
"""Assemble faits_cotes.json et faits_cotes.md. Tout vient de elements.py, sections.json, inventaire_pieces.json ; les textes sont ici."""
import json, re, os
import elements as EL
E, PLANS, B = EL.E, EL.PLANS, EL.BORDS
OUT = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
AV, AP, DE, OPT = EL.AV, EL.AP, EL.DE, EL.OPT
fr = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
for i, d in enumerate(E): d["id"] = "COT-%03d" % (i + 1)
E_ = [dict(id=d["id"], **{k: v for k, v in d.items() if k != "id"}) for d in E]

# ---------------------------------------------------------------- volume
S = json.load(open("sections.json", encoding="utf-8")); INV = json.load(open("inventaire_pieces.json", encoding="utf-8")); INV = INV if isinstance(INV, list) else INV["pieces"]
def lettre(p):
    if p is None: return ""
    if "PB_MONTANT" in p or "PB_CADRE" in p or "PB_COUVRE" in p: return "M"
    if p in ("VITRE_PB_G", "VITRE_PB_D"): return "B"
    if p in ("VITRE_PILOTE", "VITRE_DROITE"): return "V"
    if p.startswith("VITRE_") and "CADRE_INT" in p: return "E"
    if "HUBLOT" in p: return "H"
    if "ACCOUDOIR" in p: return "A"
    if p.startswith("PP_"): return "O"
    if p.startswith("PC_"): return "C"
    if p.startswith("ISSUE_"): return "I"
    if "PAROIS_POSTE" in p: return "P"
    return "G"
Y = ["-14.5", "-10", "-5", "0", "5", "10", "15", "20", "25.2", "30"]; vus = {}
for s in S:
    for k, v in s.items():
        if isinstance(v, list): vus.setdefault(lettre(v[1]), set()).add(v[1])
def cel(s, k):
    v = s.get(k); return "–" if not v else fr(v[0]) + lettre(v[1])
P_ = {p["nom"]: p for p in INV}
CAB = [p for p in INV if p["groupe"] == "CABINE"]
def boite(p): return "x %s à %s ; y %s à %s ; a %s à %s" % tuple(fr(p[k][i]) for i in range(3) for k in ("lo", "hi"))
VIT = [n for n in ("VITRE_PB_G", "VITRE_PB_D", "VITRE_PB_MONTANT_INT", "VITRE_PILOTE", "VITRE_DROITE", "VITRE_HUBLOT_F1", "VITRE_HUBLOT_F2", "VITRE_HUBLOT_F3", "VITRE_HUBLOT_R1", "VITRE_HUBLOT_R2", "VITRE_HUBLOT_R3", "VITRE_HUBLOT_R4") if n in P_]
LONG = [("Pare-feu, face avant (référence du manuel : bras 3,000 m)", -74.86, "D", "certificat EASA.A.010, page 18 : référence 3 000 mm en avant de cette face ; le modèle a son pare-feu à −75,8"), ("Bras du coffre avant", -84.70, "D", "PIM 960, pdf 582 : 3,250 m"), ("Cloison étanche avant", -94.4, "M", "modèle"), ("Glace du pare-brise, du pied au sommet", None, "M", "modèle : −96,65 à −128,8"), ("Face des écrans, à hauteur d'écran", -113.18, "M", "photos"), ("Porte pilote", None, "M", "modèle : −114,1 à −146,4"), ("Pli de la console / lèvre arrière", None, "M", "photos : −116,8 / −123,5"), ("Œil du pilote (donné)", -135.0, "projet", "consigne"), ("Sièges avant, bras officiel", -135.25, "D", "PIM 960, pdf 582 : 4,534 m"), ("Sièges intermédiaires", -181.55, "D", "PIM 960 : 5,710 m"), ("Sièges arrière", -223.88, "D", "PIM 960 : 6,785 m"), ("Filet à bagages", -246.28, "D", "PIM 960, pdf 598 : 289,53 in"), ("Soute arrière", -259.70, "D", "PIM 960 : 7,695 m")]

# ---------------------------------------------------------------- officiel
OFF = [("Cabine, largeur maximale", "1,21 m", "D", "PIM 960, pdf 16 ; guide Daher", "le modèle fait 1,17 à 1,19 m derrière le poste, 1,22 m dans le poste"), ("Cabine, longueur", "4,05 m", "D", "PIM 960, pdf 16", ""), ("Cabine, hauteur", "1,22 m", "D", "PIM 960, pdf 16", "le modèle fait 1,217 m"), ("Cabine, volume", "3,5 m³ (123 cu.ft)", "D", "guide Daher, dimensions intérieures", ""), ("Porte d'entrée", "1,08 m de large, 1,19 m de haut", "D", "PIM 960, pdf 16 et 17", ""), ("Porte pilote", "0,70 m de large et 0,97 m de haut en moyenne", "D", "PIM 960, pdf 17", ""), ("Sièges avant, bras", "4,534 m (178,5 in), a −135,25", "D", "PIM 960, pdf 582", ""), ("Sièges intermédiaires, bras", "5,710 m (224,8 in), a −181,55", "D", "PIM 960, pdf 586", ""), ("Sièges arrière, bras", "6,785 m (267,1 in), a −223,88", "D", "PIM 960, pdf 588", ""), ("Soute arrière / coffre avant, bras", "7,695 m / 3,250 m", "D", "PIM 960, pdf 582 à 588", ""), ("Carburant, bras", "4,820 m (189,8 in), a −146,5", "D", "PIM 960", ""), ("Siège pilote, masse et bras", "22,67 kg, 185,86 in, a −142,61", "D 940", "liste d'équipement du TBM 940, pdf 745", "réf. T700J2500005 ; bras du centre de gravité du siège, pas de l'occupant"), ("Siège intermédiaire / siège arrière", "34,06 lb / 46,25 lb", "D", "PIM 960, pdf 598", ""), ("Réglages des sièges avant", "longueur, hauteur, dossier, accoudoir articulé, harnais 4 points", "D", "PIM 960, pdf 675 à 683", "aucune course chiffrée"), ("Centrage, formule", "% de corde = (bras en m − 4,392) / 1,51 × 100", "D", "PIM 960, pdf 582 ; en pouces, pdf 588 : (bras − 172,93) / 59,45", "0 % à a −129,68 ; 25 % à a −144,54"), ("Centrage permis à 3 454 kg", "34,4 à 34,7 % : bras 4,912 à 4,916 m, a −150,1 à −150,3", "D", "certificat EASA.A.010, numéro 22, page 18", "à 3 354 kg : 23,8 à 35 % ; à 2 835 kg : 18 à 35,5 %"), ("Masses maximales", "rampe 3 470 kg, décollage 3 454, atterrissage 3 225, sans carburant 2 836", "D", "PIM 960, pdf 582", ""), ("Charges de soute", "avant 50 kg, arrière 100 kg, zone des sièges arrière 80 kg", "D", "PIM 960, pdf 582", "")]

# ---------------------------------------------------------------- appareils
SEA = "https://www.seaerospace.com/sales/product/Garmin/"; SPR = "https://www.aircraftspruce."
APP = [
 ("Écran GDU 1250W (trois)", "Garmin 011-04186-00", "321,7 × 219,5 mesuré ; profondeur non trouvée", "2,49 (940)", "M", SEA + "GDU-1250W", "la fiche ne donne aucune cote ; image de 12,1 pouces, 260,5 × 163,9 mm lus"),
 ("Contrôleur GTC 585 (deux)", "Garmin 010-01767-00, 011-04313-00", "187,5 × 113,5 × 79,2", "1,63 (fiche) ; 1,81 (940)", "D", SEA + "GTC-585", "7,38 × 4,47 × 3,12 in ; hauteur lue sur photo 116 mm"),
 ("Commande GMC 711", "Garmin 010-01777-00, 011-04337-00 et -20", "270,3 × 43,2 × 147,6 (avec connecteurs)", "0,47 ; 0,51 avec connecteurs", "D", SEA + "GMC-711/011-04337-20", "10,64 × 1,70 × 5,81 in ; la fiche a des fautes d'unité dans ses valeurs métriques"),
 ("Instrument de secours MD302", "Mid-Continent 6420302 (9017165-x)", "façade 139,7 × 60,2, épaisse de 8,4 ; boîtier 58,4 de haut, 122,9 de profondeur", "0,71 ; 0,730 (940)", "D", SPR + "ca/catalog/pdf/MD302_td.pdf", "trous 132,6 × 53,1 mm, Ø 3,8 ; deux dalles de 2,4 pouces, 320 × 240"),
 ("Magnétomètre MD32 du MD302", "Mid-Continent MD32", "69,9 × 76,2 × 20,6", "non relevé", "D", SPR + "ca/catalog/inpages/10-06594.php", "boîtier déporté ; pas vu sur les photos, donc sans doute caché [E]"),
 ("Télécommande de balise (ELT)", "ACR/ARTEX 345-6196-04", "façade 33 × 51", "non relevé", "D", "https://www.manualsdir.com/manuals/248023/acrartex-g406-4-elt.html?page=62", "trous 26,4 × 43,9 mm (1,04 × 1,73 in), vis 4-40 ; même forme que sur l'avion"),
 ("Disjoncteur", "Klixon 7274-2 (MS26574), équivalent", "corps : largeur 14,7, hauteur 19,1, longueur 47,6 ; saillie dans le poste 14,5 ; trou de panneau 11,1", "0,028 au plus", "E", SPR + "com/catalog/pnpages/11-08360.php", "référence de l'avion inconnue ; un corps de 14,7 mm tient dans le pas mesuré de 17,7 mm"),
 ("Interrupteur à levier", "Honeywell série TL, équivalent", "boîtier 33,5 × 26,7 × 22,6 ; canon 15/32-32 (Ø 11,9) ; levier Ø 6,1", "non relevé", "E", "https://www.zoro.com/static/cms/enhanced_pdf/e344c7c6-d4a3-4d69-976f-efc421373f71.pdf", "débattement total 31° ± 7° ; écrou lu sur l'avion 15,6 × 14,7 mm"),
 ("Prise USB double", "True Blue Power TA202 (6430202-x), équivalent", "38,1 × 26,2 × 31,8 (double) ; 38,1 × 13,2 × 31,8 (simple)", "0,038 ; 0,023", "E", SPR + "ca/catalog/elpages/mcitrueblueta202series.php", "sur l'avion, cadre blanc de 52 × 13 mm : référence différente"),
 ("Prise casque ronde", "LEMO Redel P PKG.M0.6GL.MN, équivalent", "embase Ø 18 lue sur photo ; cote du fabricant non relevée", "0,006", "E", "https://www.lemo.com/pdf/PKG.M0.6GL.MN.pdf", "taille 1P, 6 contacts, montage par l'arrière"),
 ("Bouche d'air ronde", "ACS 10680B (05-00779), équivalent", "collerette Ø 69,9 ; perçage de 47", "0,059", "E", SPR + "com/catalog/pnpages/05-00779.php", "sur l'avion : bague Ø 68, ouverture 50 mm ; l'équivalent n'a qu'une buse de 22 mm : ne reprendre que la collerette"),
 ("Haut-parleur", "Misco 77012, 4 pouces, 8 ohms, équivalent", "Ø 104 ; profondeur non relevée", "0,1", "E", "https://store.miscospeakers.com/4-inch-voice-range-speaker-77012", "référence de l'avion inconnue ; caché derrière une grille"),
 ("Compteur horaire", "0533-31A", "façade 48,2 × 24,6 lue sur photo", "0,187 (940)", "M", "liste du TBM 940, pdf 751", "format encastré 48 × 24 mm"),
 ("Volants", "83912112 et 83912113", "322 × 184 lus sur photo", "1,150 pièce (940)", "M", "liste du TBM 940, pdf 747", "pièce Daher, pas du commerce ; pince à papier à a −122,75 ; vibreur C-101702-1 à a −100,75"),
 ("Extincteur", "74-00", "non relevé", "2,220 (940)", "D 940", "liste du TBM 940, pdf 746", "bras 170,11 in, a −126,86"),
 ("Masques de l'équipage", "MC10 Smartmike", "non relevé", "non relevé", "D 940", "liste du TBM 940, pdf 762", "bras 188,98 in, a −145,73"),
 ("Frein de parc / sélecteur statique / pompe de secours", "T700A3240010 / TB30 77010000 / 914-8D27", "non relevé", "non relevé", "D 940", "liste du TBM 940, pdf 752 à 756", "bras 157,48 / 157,48 / 181,10 in"),
 ("Éclairage de secours du plafond", "2240-3", "non relevé", "non relevé", "D 940", "liste du TBM 940, pdf 754", "bras 181,10 in, a −137,85"),
 ("Poussoirs lumineux, rotacteurs, molettes d'éclairage", "non trouvée", "voir les tailles mesurées, chapitres 4 et 5", "–", "M", "–", "aucune référence dans les manuels lus"),
 ("Compas magnétique", "aucun", "–", "–", "D", "PIM 960", "le mot « compass » est absent du manuel ; rien sur le montant central dans les photos vues"),
]
BRAS = [("GDU 1250W", -113.18, -111.63), ("GTC 585", -114.58, -113.44), ("GMC 711 (ensemble 711AT)", -114.00, -112.15), ("MD302", -113.97, -111.28)]
INC = [("Écrans, GMC 711, MD302, contrôleurs (pièces étalons)", "±1 à 1,5 mm entre elles"), ("Bandeau haut, platines du bas, poussoirs à plat", "±1,5 à 2,5 mm"), ("Colonnes gauche et droite, inverseurs, boutons saillants", "±3 à 5 mm"), ("Console, dessus", "±2 à 3 mm ; IDLE lu avec 2 mm d'écart entre deux photos"), ("Panneau supérieur", "±4 mm ; pente 36,8 ± 0,7°"), ("Disjoncteurs", "±3 à 5 mm"), ("Casquette", "hauteur ±2 mm, avancée ±6 à 15 mm"), ("Volants", "écusson ±4 mm ; boutons des cornes ±10 à 19 mm (volants pas au même angle dans les deux photos)"), ("Volume libre", "exact pour le modèle ; largeur du modèle environ 2 % sous la cote officielle"), ("Toute la planche dans le repère H", "hauteur ±4 mm, avancée ±5 mm, inclinaison ±0,5°")]
CTRL = [("Places relatives lues par ailleurs dans les figures du manuel (avion d'après modification), 47 commandes en 7 groupes : DE ICE, PRESSURIZATION / ECS, quatre blocs du plafond, GMC 711", "mêmes places que mes mesures", "écart moyen 0,4 à 1,5 mm par groupe, 2,3 mm au pire"), ("Colonne droite de N960JB : DISPLAY BACKUP, BARO, fentes de carte SD, vis haute (hors calage)", "places mesurées sur les photos d'avant", "écart de 1 mm au plus"), ("DISPLAY BACKUP gauche sur l'image vidéo (hors calage)", "place mesurée avant", "écart de 2 mm au plus"), ("Micro de bord sur N960JB (hors calage)", "place mesurée avant", "écart de 0,7 mm"), ("Image d'un écran : 260,5 × 163,9 mm lus, soit 12,1 pouces", "12,1 pouces attendus", "accord"), ("Cadre du MD302 : 139,3 × 60,1 mm lus", "139,7 × 60,2 (plan)", "accord à 0,4 mm"), ("GTC 585 : 187,7 à 189,5 × 116 mm lus", "187,5 × 113,5 (fiche)", "hauteur 2 % trop grande"), ("Platine ELT : 34 × 53 mm lus", "33 × 51 (ARTEX)", "accord à 2 mm"), ("Hauteur de cabine du modèle : 1,217 m", "1,22 m (PIM)", "accord"), ("Largeur de cabine du modèle : 1,17 à 1,19 m", "1,21 m (PIM)", "2 % trop étroit"), ("Œil du pilote : a −135", "−135,25 (bras des sièges avant)", "accord ; mais x 11,4 n'est pas l'axe du volant (12,57) ni du PFD (12,82)"), ("Extincteur du modèle : a −126,1", "−126,86 (940)", "accord"), ("Masques du modèle : a −150,5 à −160", "−145,73 (940)", "5 à 14 pouces trop en arrière")]
INCO = ["Cote officielle du cadre et profondeur du GDU 1250W : aucune trouvée. Cadre mesuré seulement.", "Après modification : contenu de la platine droite (sans CREW MUSIC) et aspect du compteur horaire, variable d'un avion à l'autre.", "Diamètre des poussoirs DISPLAY BACKUP, des têtes de disjoncteurs, des trous des tubes de volant : estimés.", "Référence exacte des interrupteurs, molettes, disjoncteurs, prises USB, bouches d'air, haut-parleurs : aucune source publique trouvée.", "Course des sièges avant (longueur, hauteur, dossier) : non chiffrée dans le PIM.", "Palonniers, dessous de planche, plancher sous les pieds : pas mesurés. Les boîtes viennent du modèle.", "Plafond du poste hors panneau supérieur (projecteurs, haut-parleur, oxygène) : place mal connue ; voir la note du chapitre 5.", "Vide entre la planche réelle et la structure de l'avion réel : non mesurable sur photo.", "Liste d'équipement propre au 960 : seulement sur le site MyTBM, réservé aux clients. Les masses et bras viennent du 940."]
SRC = ["PIM TBM 960, Edition 0, Rev. 04 (manuel d'information du pilote, déjà dans le projet ; pages citées en numéro de pdf).", "PIM TBM 940, Edition 0, 5 mars 2019 (liste d'équipement, pages pdf 738 à 765).", "Certificat de type EASA.A.010, numéro 22, 24 avril 2026, page 18 (déjà dans le projet : ailes/recherche/cotes/tcds_easa_a010_i22.pdf).", "Guide Daher TBM : https://huginnaviation.com/wp-content/uploads/2025/05/DAHER-TBM-Essential-Guide.pdf", "Photo D, F-WWRJ de face : https://www.tbm.aero/medias_front/pages/tbm960/dashboard-2022-retouches-RVB.jpg", "Photos E, F, G, F-HAHF, Matti Blume, CC BY-SA 4.0 : https://commons.wikimedia.org/wiki/File:EBACE_2023,_Le_Grand-Saconnex_(EB237656).jpg (F : EB237653 ; G : EB237655)", "Photos A, B, C, F-HAHF, AOPA Pilot, juin 2022 : https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2022/2206/2206p_turbine/2206t_tbm_07.jpg (C : _06)", "Avion d'après modification avec option ANCILL, vidéo de 2025 : https://www.youtube.com/watch?v=V0XP2xJzegQ (image à 2616 s)", "Avion d'après modification sans ANCILL, N960JB : https://www.youtube.com/watch?v=rSfyakosm7A (images du bandeau haut et du tableau droit)"]
POST = json.load(open("postmod_texte.json", encoding="utf-8")) if os.path.exists("postmod_texte.json") else None

# ---------------------------------------------------------------- JSON
volume = dict(note="Volume libre lu dans le modèle actuel (garnitures et vitres en place, sans sièges ni planche). Demi-largeurs depuis l'axe, en pouces, g = gauche de l'avion (x > 0), d = droite. Le nom de pièce est celui qui arrête la mesure.", plancher_y=-15.6, hauteurs_y=[float(y) for y in Y], sections=[s for s in S if s["a"] <= -100], devant_la_cloison=[s["a"] for s in S if s["a"] > -100], vitrages={n: dict(lo=P_[n]["lo"], hi=P_[n]["hi"]) for n in VIT}, reperes_longitudinaux=[dict(nom=n, a=a, marque=m, source=t) for n, a, m, t in LONG], pieces_cabine=[dict(nom=p["nom"], libelle=p.get("libelle"), lo=p["lo"], hi=p["hi"], triangles=p["triangles"]) for p in CAB])
doc = dict(titre="TBM 960, cotes et volumes du poste", date="2026-12-23", unites="x, y, a en pouces dans le repère H ; largeurs, hauteurs, saillies et incertitudes en millimètres",
  repere="x > 0 à gauche de l'avion, y vers le haut, a vers le nez ; a = 43,25 − bras officiel en pouces ; plancher y = −15,6 ; œil du pilote (11,4 ; 25,2 ; −135)",
  lecture="x, y, a = centre de la pièce, au pied, sur la tôle qui la porte ; saillie_mm = ce qui dépasse de la tôle, estimé [E] sauf pour les voyants MASTER. largeur_mm suit x (ou a pour les disjoncteurs), hauteur_mm suit la pente de la tôle. null = non relevé ou sans objet (point, vis, texte, repère, axe).",
  norme={AV: "propre aux avions d'avant modification (F-HAHF, F-WWRJ) ; à ne pas construire", AP: "avion à construire ; mesuré sur deux avions d'après modification", DE: "identique avant et après : à construire", OPT: "à construire seulement si l'avion a l'option ANCILL (la figure 7.3.6 du manuel ne l'a pas)"},
  choix_par_defaut="Choix par défaut : SANS option ANCILL, comme la figure 7.3.6 du manuel ; CB LIGHT est alors en case basse gauche. Avec ANCILL, la garde ANCILL prend cette case et CB LIGHT monte en colonne. Jamais les deux dans la même case.", marques={"D": "document officiel", "M": "mesuré", "E": "estimé"}, recalage="Le poste est calé sur les vitres du modèle, pas sur l'avion réel : hauteur ±4 mm, avancée ±5 mm, inclinaison ±0,5°, à ajouter à incertitude_mm, qui ne vaut qu'entre pièces voisines.",
  incertitudes=[dict(serie=a, valeur=b) for a, b in INC], plans=PLANS, panneau_superieur=B, nombre=len(E_), elements=[{**dict.fromkeys(("id", "nom", "code", "zone", "norme", "x", "y", "a", "largeur_mm", "hauteur_mm", "saillie_mm", "forme", "plan", "methode", "incertitude_mm", "marque", "note")), **d} for d in E_], volume=volume,
  officiel=[dict(nom=a, valeur=b, marque=c, source=d, note=e) for a, b, c, d, e in OFF], appareils=[dict(nom=a, reference=b, mm=c, masse_kg=d, marque=e, adresse=f, note=g) for a, b, c, d, e, f, g in APP], controles=[dict(lu=a, attendu=b, verdict=c) for a, b, c in CTRL], inconnus=INCO, sources=SRC)
json.dump(doc, open(OUT + "faits_cotes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, allow_nan=False)

# ---------------------------------------------------------------- MD
L = []; w = L.append
def table(tete, lignes):
    w("| " + " | ".join(tete) + " |"); w("|" + "---|" * len(tete))
    for l in lignes: w("| " + " | ".join(str(c) for c in l) + " |")
    w("")
def rang(d):
    t = "–" if d.get("largeur_mm") is None else fr(d["largeur_mm"], 0 if d["largeur_mm"] >= 100 else 1) + " × " + fr(d["hauteur_mm"], 0 if d["hauteur_mm"] >= 100 else 1)
    n = {AV: "avant", AP: "après", DE: "", OPT: "option"}[d["norme"]]; note = re.sub(r"(^| ; )écart entre (photos|lectures) [\d.]+ mm", "", d.get("note", "")).strip(" ;"); note = re.sub(r"(?<=\d)\.(?=\d)", ",", note) if "7.3.6" not in note else note; note = re.sub(r"(?<=[ (])-(?=\d)", "−", note).replace("saillie estimée", "").strip(" ;")
    if d.get("saillie_mm"): note = ("saillie %s mm" % fr(d["saillie_mm"], 0 if d["saillie_mm"] >= 10 else 1)) + (" ; " + note if note else "")
    return [d["id"][4:], d.get("code", ""), d["nom"], n, fr(d["x"], 2), fr(d["y"], 2), fr(d["a"], 2), t, "–" if d.get("incertitude_mm") is None else fr(d["incertitude_mm"], 0 if d["incertitude_mm"] == int(d["incertitude_mm"]) else 1), note]
T_EL = ["n°", "code", "élément", "norme", "x", "y", "a", "L × H, mm", "± mm", "note"]
def zone(z, sauf=()): table(T_EL, [rang(d) for d in E if d["zone"].startswith(z) and not any(re.search(p, d["nom"]) for p in sauf)])
w("# Faits : cotes et volumes du poste du TBM 960"); w(""); w("Écrit le 23 décembre 2026. Données complètes : `faits_cotes.json` (%d éléments)." % len(E_)); w("")
w("## 0. À lire d'abord"); w("")
w("- **Repère H**, en pouces : x > 0 à gauche de l'avion, y vers le haut, a vers le nez. a = 43,25 − bras officiel. Plancher y = −15,6. Œil du pilote (11,4 ; 25,2 ; −135).")
w("- **Marques** : [D] document officiel, [M] mesuré, [E] estimé. « 940 » = document du TBM 940, pas du 960.")
w("- **Point donné** : centre de la pièce, au pied, sur la tôle. La saillie est à part.")
w("- **Norme** : les cinq photos calées montrent deux avions d'AVANT la modification MOD70-0800-00 (F-WWRJ, F-HAHF). L'avion à construire est celui d'APRÈS. Les pièces qui changent ont été remesurées sur deux avions d'après modification. Colonne « norme » : « après » = à construire ; « avant » = à ne PAS construire ; « option » = seulement avec l'option ANCILL ; vide = identique.")
w("- **Choix par défaut** : SANS option ANCILL, comme la figure 7.3.6 du manuel ; CB LIGHT est alors en case basse gauche. Avec ANCILL, la garde ANCILL prend cette case et CB LIGHT monte en colonne. Jamais les deux dans la même case.")
w("- **Saillies** : estimées [E], sauf celle des voyants MASTER, mesurée.")
w("- **Méthode** : cinq photos calées ensemble sur des pièces de taille connue (GMC 711, GTC 585, trous du MD302), puis contours projetés sur les plans du poste.")
w("- **Limite principale** : le poste est calé sur les vitres du MODÈLE, pas sur l'avion réel."); w("")
w("### Dimensions clés"); w("")
table(["ensemble", "largeur", "hauteur", "place dans H", "inclinaison"], [
 ["Trois écrans, bord à bord", "973 mm (38,3 in)", "219,5 mm", "x +19,15 à −19,14 ; y 9,2 à 17,8 ; a −113,18 au centre", "6,2° (haut vers le nez)"],
 ["Bandeau haut", "938 mm", "72 mm visibles", "x +18,4 à −18,6 ; y 18,1 à 20,9 ; a −114,1 à −113,8", "6,2°"],
 ["Bas de planche", "1 110 mm", "129 mm le long de la tôle", "x +21,9 à −21,8 ; y 4,45 à 9,09 ; a −115,66 à −113,55", "24,4° (haut vers le nez)"],
 ["Planche entière, de la lèvre basse à la casquette", "1 124 mm (bord gauche x 22,13 lu, droite par symétrie)", "452 mm (y 4,24 à 22,03)", "lèvre basse a −115,75 ; lèvre de casquette a −119,5", "–"],
 ["Panneau supérieur", "565 mm le long de la tôle (551 mm de corde)", "64 mm", "x +10,8 à −10,9 ; y 29,1 à 31,6 ; a −130,8 à −135,0", "36,8° ; bombé de rayon 712 mm"],
 ["Colonnes gauche et droite", "64 mm en bas", "184 mm", "x ±19,35 à ±21,9 ; y 16,5 à 9,3", "6,2°"],
 ["Console, dessus", "203 mm", "172 mm (a −116,8 à −123,5)", "x ±4,0 ; y 2,8 à 1,7", "9,3° (monte vers le nez)"],
 ["Console, face avant", "203 mm", "44 mm", "y 2,8 à 4,2 ; a −116,8 à −115,75", "52,2°"],
 ["Disjoncteurs, plaque", "196 mm (sens avant arrière)", "213 mm", "x −22,55 (haut) à −21,7 (bas) ; y −2,1 à −10,5 ; a −115,5 à −123,3", "5,7°"],
 ["Disjoncteurs, bande haute", "200 mm", "33 mm", "x −22,7 à −23,5 ; y −1,7 à −0,6", "36,2°"]])
w("### Incertitude de chaque série"); w(""); table(["série", "incertitude"], INC)
w("L'incertitude des tableaux vaut entre pièces voisines. La dernière ligne s'ajoute à toutes les places dans H. Elle vient de quatre calages séparés : toutes les photos 6,1° ; sans la photo F 6,7° ; photo F seule 5,8° ; photo D seule 6,7°. Par rapport au calage retenu, la hauteur bouge de −4 mm (sans F, ou D seule) à +7 mm (F seule, moins sûre). L'avancée bouge de 1 à 2 mm (29 ± 15 mm avec F seule, écartée)."); w("")
w("Contrôle indépendant de l'avancée : les bras officiels (liste du 940) donnent le centre de gravité de chaque appareil. Il tombe toujours devant la façade mesurée, de la profondeur attendue."); w("")
table(["appareil", "a façade [M]", "a centre de gravité [D 940]", "écart, in"], [[n, fr(a, 2), fr(b, 2), fr(b - a, 2)] for n, a, b in BRAS])
w("## 1. Volume disponible"); w(""); w("### 1.1 Repères le long du fuselage"); w("")
table(["repère", "a", "marque", "source"], [[n, "–" if a is None else fr(a, 2), "[" + m + "]" if m != "projet" else m, t] for n, a, m, t in LONG])
w("### 1.2 Demi-largeur libre et plafond tous les 5 pouces"); w("")
w("Lu dans le modèle actuel, garnitures et vitres en place, sans les sièges ni la planche. Chaque case : gauche / droite, en pouces depuis l'axe. Plancher à y −15,6 partout. a −90 et −95 : devant la cloison étanche, pas de cabine.")
w(""); w("Lettre = ce qui arrête la mesure : P paroi du poste, G garniture de cabine, O porte pilote, A accoudoir, V vitre latérale, B glace du pare-brise, M montant ou cadre du pare-brise, E encadrement de vitre, H hublot, C porte de cabine, I issue de secours."); w("")
table(["a", "bras, m"] + ["y " + y.replace(".", ",").replace("-", "−") for y in ("-14.5", "-5", "0", "5", "10", "15", "20", "25.2")] + ["plafond x 0,5", "x 11,4 / −11,4", "x 18"], [[fr(s["a"], 0), fr(s["bras_m"], 3)] + [cel(s, "g_" + y) + " / " + cel(s, "d_" + y) for y in ("-14.5", "-5", "0", "5", "10", "15", "20", "25.2")] + [cel(s, "haut_x0.5"), cel(s, "haut_x11.4") + " / " + cel(s, "haut_x-11.4"), cel(s, "haut_x18")] for s in S if s["a"] <= -100])
w("À lire avec prudence :"); w(""); w("- de a −100 à −125, les valeurs marquées M en haut (environ 2 pouces) sont le montant central du pare-brise, pas la paroi ;"); w("- de a −200 à −235 à gauche, 24 à 26 pouces : c'est le creux de la porte de cabine ;"); w("- un tiret : rien n'arrête la mesure à cette hauteur, ou la section passe dans une ouverture."); w("")
w("### 1.3 Vitres et porte du poste"); w("")
table(["pièce du modèle", "boîte dans H, pouces"], [["`%s`" % n, boite(P_[n])] for n in VIT] + [["porte pilote (ouverture)", "y −11,1 à 28,75 ; a −114,1 à −146,4"], ["plancher du poste", "y −15,6, de a −95,3 vers l'arrière"]])
w("### 1.4 Pièces de cabine déjà dans le modèle (%d)" % len(CAB)); w(""); table(["pièce", "ce que c'est", "boîte dans H, pouces", "triangles"], [["`%s`" % p["nom"], p.get("libelle") or "", boite(p), p["triangles"]] for p in CAB])
w("### 1.5 Ce qui ne colle pas entre ces pièces et les mesures"); w("")
table(["pièce", "modèle", "mesuré", "à faire"], [["Écrans", "cadres verticaux", "inclinés de 6,2°, haut vers le nez", "incliner"], ["Contrôleurs et bas de planche", "inclinaison non relevée", "inclinés de 24,4°", "refaire sur ce plan"], ["Console (`CABINE_PYLONE`)", "demi-largeur 3,62", "demi-largeur 4,0", "élargir de 19 mm au total"], ["Disjoncteurs", "x −19,4 à −22,2 ; y −8,75 à +3,1", "x −21,7 à −23,5 ; y −10,5 à −0,6", "refaire, plus bas et plus contre la paroi"], ["Panneau supérieur (`CABINE_COFFRET_PLAFOND`)", "x ±12,25 ; y 27,2 à 33,1, avec le montant et les niches", "tôle bombée, x ±10,9, pente 36,8°", "refaire sur cette tôle"], ["Casquette", "lèvre a −119,1", "lèvre a −119,5 à −119,9", "avancer de 10 à 20 mm vers le pilote ; c'est dans l'incertitude"], ["Volants", "a −117,8 à −122,0", "écusson a −120,2, y 8,6", "bien placés"], ["Masques de l'équipage", "a −150,5 à −160,2", "a −145,7 (940)", "avancer"], ["Extincteur", "a −124,2 à −128,1", "a −126,86 (940)", "bien placé"]])
w("## 2. Cotes officielles"); w(""); table(["cote", "valeur", "marque", "source", "note"], [[a, b, "[" + c + "]" if c != "projet" else c, d, e] for a, b, c, d, e in OFF])
w("## 3. Appareils du commerce"); w(""); w("Dimensions en millimètres : largeur × hauteur × profondeur. Masse en kilogrammes. « Équivalent » = pièce du commerce de même forme ; la référence de l'avion n'est pas connue."); w("")
table(["appareil", "référence", "dimensions, mm", "masse, kg", "marque", "adresse", "note"], [[a, b, c, d, "[" + e + "]", f, g] for a, b, c, d, e, f, g in APP])
w("## 4. Planche de bord"); w(""); w("### 4.1 Les plans"); w(""); table(["plan", "équation dans H (pouces)", "inclinaison", "remarque"], [[k, "`" + v["equation"].replace(".", ",") + "`", fr(v["inclinaison_deg"]) + "°", v["description"] + " ; " + v.get("note", "inclinaison sur la verticale, haut vers le nez")] for k, v in PLANS.items()])
w("### 4.2 Écrans"); w(""); w("Chaque écran a douze touches au pas de 21,7 mm, sous la dalle, et quatre vis. Leurs places sont dans le JSON. Formule : x = x de l'écran + (6,5 − n) × 0,855 ; y = 9,84 ; a = −113,57 ; n = 1 à gauche."); w(""); zone("1.", (r", touche \d+", r", vis de cadre"))
w("### 4.3 Bandeau haut"); w(""); zone("2."); w("### 4.4 Colonnes, et ce qui change après la modification"); w(""); zone("3.")
if POST:
    for l in POST: w(l)
    w("")
else:
    raise SystemExit('postmod_texte.json manque')
w("### 4.5 Bas de planche"); w(""); zone("4."); w("### 4.6 Pièces en saillie"); w(""); zone("5.")
w("## 5. Panneau supérieur"); w(""); w("Les figures du manuel donnent les mêmes places à 1,4 mm près, mais des cadres gravés 3 à 10 % plus étroits que les limites ci-dessous."); w(""); w("Tôle bombée. Pour poser un élément : arc le long de la tôle depuis l'axe (gauche > 0), et s, distance vers le haut depuis le bas des cadres gravés."); w("")
w("- Tôle : arc %s à %s mm ; s %s à %s mm." % (fr(B["arc_tole_mm"][0]), fr(B["arc_tole_mm"][1]), fr(B["s_tole_mm"][0]), fr(B["s_tole_mm"][1])))
w("- Limites des cadres gravés, en arc : " + " | ".join(fr(v) for v in B["arc_cadres_mm"]) + " mm. De gauche à droite : " + ", ".join(B["blocs"]) + "."); w("")
table(["n°", "code", "élément", "arc, mm", "s, mm", "x", "y", "a", "L × H, mm", "note"], [[d["id"][4:], d.get("code", ""), d["nom"], fr(d["arc_mm"]) if "arc_mm" in d else "–", fr(d["s_mm"]) if "s_mm" in d else "–", fr(d["x"], 2), fr(d["y"], 2), fr(d["a"], 2), rang(d)[7], rang(d)[9]] for d in E if d["zone"].startswith("8.")])
w("Plafond autour (une seule photo, posée sur le plafond du modèle, ±25 mm) [E] : grilles rondes x +6,3 et −7,1 à a −186 ; spots x +6,0 et −7,0 à a −167,7."); w("")
w("## 6. Console centrale"); w(""); zone("7."); w("Bas du corps de la console : y −7,3 à a −122. Niche au plancher devant, jusqu'à a −110,4. Face arrière à a −123,85."); w("")
w("## 7. Panneau de disjoncteurs"); w("")
w("Grille mesurée : dix colonnes au pas de %s mm (a −116,59 à −122,82, la première vers le nez), huit rangées au pas de %s mm. 77 disjoncteurs : 10, 10, 10, 10, 10, 9, 9, 9. Chaque place est dans le JSON (codes DIS-009 à DIS-085)." % (fr(abs(EL.PAS_COL) * 25.4), fr(EL.PAS_RG * 25.4))); w("")
R1 = {}
for d in E:
    m = re.match(r"rangée (\d), colonne", d["nom"])
    if m: R1.setdefault(int(m.group(1)), []).append(d)
table(["rangée", "x", "y", "a de la première à la dernière", "nombre placé"], [[r, fr(v[0]["x"], 2), fr(v[0]["y"], 2), fr(v[0]["a"], 2) + " à " + fr(v[-1]["a"], 2), len(v)] for r, v in sorted(R1.items())])
w("La figure du manuel donne d'autres hauteurs de rangée (8,9 ; 20,5 ; 34,6 ; 45,2 ; 58,6 ; 69,5 ; 83,3 ; 95,3 % de la plaque) : elle n'est pas à l'échelle. Garder le pas mesuré."); w(""); zone("9.", (r"^rangée",))
w("## 8. Volants et casquette"); w(""); zone("6."); zone("10.")
w("## 9. Contrôles faits"); w(""); table(["lu", "attendu", "verdict"], CTRL)
w("## 10. Ce qui reste inconnu"); w("")
for t in INCO: w("- " + t)
w(""); w("## 11. Sources"); w("")
for t in SRC: w("- " + t)
w("- Fiches d'appareils : adresses dans le tableau du chapitre 3."); w("- Scripts et images de mesure : `cockpit/recherche/cotes/`."); w("")
open(OUT + "faits_cotes.md", "w", encoding="utf-8").write("\n".join(L))
print(len(E_), "elements ; md", sum(len(x) + 1 for x in L), "caracteres ; json", os.path.getsize(OUT + "faits_cotes.json")); print({k: sorted(v) for k, v in vus.items()})
print([(k, len(v)) for k, v in sorted(R1.items())])
