# Écrit faits/faits_photos.md et complète faits/faits_photos.json à partir des 60 images retenues et de donnees_faits.py.
import json, os, sys, shutil, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from donnees_faits import DJ, AVIONS, COUL, COTES, DEMARRAGE, CROISIERE, VIDEOS
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos"
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits"
J = json.load(open(F + "/faits_photos.json", encoding="utf-8"))

# --- correction de l'image 10b : c'était la banquette de cabine ---------------------------------------------------
vieux, neuf = D + "/images/10b_sieges_avant_cuir_ruban_rouge.jpg", D + "/images/10b_siege_pilote_sans_housse_vu_de_la_porte.jpg"
if os.path.exists(vieux):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    Image.open(D + "/brouillon/img/aopa/2206t_tbm_03.jpg").convert("RGB").crop((1550, 2250, 2850, 4050)).save(neuf, quality=94)
    shutil.move(vieux, D + "/brouillon/10b_ancienne_banquette_de_cabine.jpg")
for im in J["images"]:
    if "/10b_" in im["fichier"]:
        im.update(zone="sièges", fichier=neuf, taille_px="1300 x 1800", adresse="https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2022/2206/2206p_turbine/2206t_tbm_03.jpg",
                  montre="Siège pilote sans housse, vu par la porte (recadrage de 11c) : cuir noir, passepoil rouge, sangles, anneau blanc du seuil.", qualite_sur_5=4)
    for deb, t, txt in (("07a_", 2493, "Panneau presque entier, à 41:33 : ampérages lisibles sur les têtes ; collerettes rouges FADEC CH.A et CH.B ; places nues et place bouchée."),
                        ("07b_", 2499, "Bloc du haut, à 41:39 : RUD TRIM bleu, LDG GEAR blanc, MASTER vert sous un bandeau BUS 4 ; extincteur.")):
        if "/" + deb in im["fichier"]:
            im.update(fichier=D + "/images/" + {"07a_": "07a_disjoncteurs.jpg", "07b_": "07b_disjoncteurs_bloc_haut.jpg"}[deb], taille_px="1008 x 768", adresse="https://www.youtube.com/watch?v=V0XP2xJzegQ&t=%ds" % t, montre=txt, qualite_sur_5=4)
IM = J["images"]; assert len(IM) == 60 and all(os.path.exists(i["fichier"]) for i in IM), "images manquantes"

num = lambda t: (re.match(r"\d+½?", t) or [None])[0]                       # « 5 (flou) » -> « 5 »
def appui(d):
    v, w, a = num(d[4]), num(d[5]), d[6]
    if not re.match(r"\d", a): return ""
    if " ou " in d[5]: return "avion de 2025 ; F-WWRJ : %s" % d[5]
    if v and w and v != w: return "avion de 2025 ; F-WWRJ diffère"
    if v and w: return "les deux avions" + {(1, 1): " (flou sur les deux)", (1, 0): " (flou sur celui de 2025)", (0, 1): " (flou sur F-WWRJ)"}.get(("flou" in d[4], "flou" in d[5]), "")
    return "avion de 2025 seul" if v else "F-WWRJ seul"
AP = [appui(d) for d in DJ]; combien = lambda t: sum(1 for x in AP if x.startswith(t)); valeurs = sum(1 for d in DJ if re.match(r"\d", d[6]))
O = []
def p(*l): O.extend(l)
def tab(tetes, lignes):
    O.append("| " + " | ".join(tetes) + " |"); O.append("|" + "---|" * len(tetes))
    for l in lignes: O.append("| " + " | ".join("—" if x in (None, "") else str(x) for x in l) + " |")
    O.append("")
def images(zone):
    O.append("**Images** (dossier `images/`)"); O.append("")
    tab(["Fichier", "Avion", "Qualité", "Ce qu'on y voit", "Adresse"],
        [("`%s`" % os.path.basename(i["fichier"]), i["avion"].split(" (vidéo")[0], "%d/5" % i["qualite_sur_5"], i["montre"], i["adresse"]) for i in IM if i["zone"] == zone])
def puces(l): O.extend("- " + x for x in l); O.append("")

p("# Faits : photos et vidéos du vrai poste du TBM 960", "",
  "Domaine : ce que montrent les photos et les vidéos, et que le manuel ne dit pas. Écrit le 23 décembre 2026.", "",
  "Dossier de base des images : `%s/images/` (60 images). Les agrandissements et les notes brutes sont dans `%s/brouillon/`." % (D, D), "",
  "Marques :", "- [M] : vu ou mesuré sur une photo ou une vidéo, avec la source.", "- [D] : document officiel, avec la page du PDF.", "- [E] : estimé.", "",
  "Les mêmes faits existent en données : `faits_photos.json` (images, disjoncteurs, couleurs, cotes, démarrage, croisière, vidéos).", "",
  "Droits : seules les trois photos de Matti Blume (Wikimedia Commons, CC BY-SA 4.0) sont libres. Toutes les autres servent seulement de référence de travail : ne rien en recopier dans l'avion livré.", "")

p("## 1. À retenir", "")
puces([
 "**Avion modèle conseillé : la disposition C**, celle de l'avion de 2025 de la vidéo de référence et de N960Z (2024). Elle a quatre cadres au bord gauche et un poussoir ANCILL que le manuel ignore [M].",
 "**Ampérages : %d des 83 places ont une valeur**, dont %d lues pareil sur deux avions différents. Le manuel n'en donne aucune. Table en partie 3.7." % (valeurs, combien("les deux")),
 "**Les têtes de disjoncteurs portent leur ampérage en blanc**, à plat sur la face ronde. Au moins cinq ont une collerette de couleur : FADEC CH.A et CH.B rouge, RUD TRIM bleu, LDG GEAR blanc, MASTER vert [M].",
 "**La 6e place du bandeau existe** : gravée MASTER, sous un bandeau blanc BUS 4, collerette verte, 1 ampère [M, avion de 2025].",
 "**Options montées sur l'avion de 2025** : VDL, DATA LINK, SATCOM, DME, TAS, XPDR 2, RADIO ALTI. SHAKER, HOME SAFE, ICE DETEC et AOA sont montés aussi. STORM est bouché [M]. ADF semble l'être aussi, sur une image floue [E].",
 "**La barre de coupure est orange et noire** : cinq bagues orange, bandes noires brillantes. Le dessin du manuel la montre noir et blanc. Elle pivote, elle ne coulisse pas [M].",
 "**AP / TRIMS** : ON en haut, AP OFF au milieu, OFF en bas [M]. **ELT** : ON en haut, ARM/OFF au milieu, TEST en bas [M].",
 "**Nuit** : toutes les lettres et tous les filets s'éclairent en blanc neutre. Les plaques, les leviers, les volants et le pommeau restent noirs [M].",
 "**Deux sortes de vis** : bombées à six pans creux, bronze noirci, sur les petites plaques ; cruciformes fraisées, gris clair ou laiton, sur les grandes [M].",
 "**Au démarrage, l'hélice reste à 0 à l'écran jusqu'à NG 41 % (25 s)**, puis 225 tr/min à NG 48,8 % (29 s) et environ 330 à 31 s [M, vidéo de N960JB].",
 "**Ne pas copier la photo officielle de F-WWRJ les yeux fermés** : elle est retouchée. « ELECTRICAL POWER », « CONTROL », « CREW », « TORQUE » et « EEC » n'existent pas sur les avions de série vus [M].",
])

p("## 2. Quel avion copier", "", "**Avions vus**", "")
tab(["Avion", "Année", "Disposition", "Source", "Sert surtout pour"], AVIONS)
p("**Les trois dispositions du bord gauche** [M, comparées image contre image]", "")
tab(["", "A : avant MOD70-0800-00", "B : après, sans ANCILL", "C : après, avec ANCILL (conseillée)"], [
 ("Bord gauche, de haut en bas", "DISPLAY BACKUP ; SEATS HTRS MASTER (petit levier noir)", "DISPLAY BACKUP ; BARO ; SEATS HTRS MASTER (rond blanc)", "DISPLAY BACKUP ; BARO ; CB LIGHT ; SEATS HTRS MASTER (ronds blancs)"),
 ("Plaque sous l'écran", "CB LIGHT (levier) ; HOUR METER ; MICRO", "CB LIGHT (rond blanc) ; HOUR METER ; MICRO", "ANCILL (poussoir sous capot) ; HOUR METER ; MICRO NORM/MASK"),
 ("LVL", "au-dessus du GMC", "poussoir carré à gauche du GMC", "poussoir carré à gauche du GMC"),
 ("Bouton intérieur du volant", "CLEAR", "CHECK", "CHECK"),
 ("Horamètre", "afficheur à cristaux gris, cadre blanc 1/10, petit poussoir chromé DISPLAY", "afficheur, cadre blanc 1/10, DISPLAY rond blanc", "fenêtre rectangulaire gris mauve, vide quand il est éteint ; DISPLAY rond blanc"),
 ("Avions", "F-WWRJ, F-HAHF, N960MR, N279SF, N1253C", "N960JB ; figure 7.3.6 du manuel", "avion de 2025, N960Z (2024)"),
])
p("La figure 7.3.6 du manuel montre la disposition B. La C est donc plus récente que le manuel [M].", "")

p("## 3. Zone par zone", "")
# 3.1
p("### 3.1 Planche entière", ""); images("planche entière")
p("**Ce que le manuel ne dit pas** [M]", "")
puces([
 "Ordre sous les écrans, de gauche à droite : HOUR METER et MICRO ; platine du volant ; LANDING GEAR ; PRESSURIZATION au-dessus d'ECS ; GTC gauche ; GTC droit ; platine du volant droit (N960JB, 0:48).",
 "Plaques : peinture anthracite mate à grain très fin. De près, de petites paillettes. En plein soleil, elles paraissent gris clair.",
 "Filets blancs fins, angles arrondis, coupés par le titre du cadre.",
 "Joints entre plaques : noirs, réguliers, 1,2 à 1,5 mm [E sur l'échelle]. Bord de plaque légèrement chanfreiné.",
 "Vis des petites plaques : tête bombée noire à six pans creux, quatre par plaque, noyée dans un lamage. Beaucoup ont une patine bronze ou cuivre.",
 "Vis des grandes plaques (platine du volant, plaque droite) : cruciformes fraisées, gris clair, chromées ou laiton.",
 "Écrans Garmin : cadre gris anthracite granité ; logo GARMIN argent en relief, dans une encoche en forme de sourire ; quatre trous de vis noirs ; capteur de lumière rond gris clair en haut à gauche ; deux fentes noires verticales pour les cartes SD au bord droit ; douze touches à triangle blanc.",
 "Écran éteint : dalle noir bleuté, très réfléchissante. On y voit la poussière. Sur les GTC, des traces de doigts.",
 "Casquette : similicuir noir grainé, bord en bourrelet, qui retombe sur les côtés. Des pince-stylos chromés sont tenus par des anneaux à ressort sur les montants (N1253C, N279SF) ; ils peuvent être un ajout [E].",
])
# 3.2
p("### 3.2 Panneau supérieur", ""); images("panneau supérieur")
p("Plaque anthracite satinée, cintrée comme le plafond. Aucune vis visible en face avant : elle est pincée dans la garniture crème [M]. Titres lus : EXT LIGHTS, INT LIGHTS, ELECTRIC POWER, ENGINE / FUEL, AP / TRIMS, ELT.", "")
tab(["Commande", "Aspect réel", "Positions lues (de haut en bas)"], [
 ("TEST", "rond blanc, bague noire, anneau clair", "—"),
 ("EXT LIGHTS", "rotacteur noir, trait blanc", "LDG, TAXI, OFF"),
 ("PULSE, NAV, STROBE", "trois basculeurs noirs mats, larges, côte à côte dans un cadre noir", "ON, OFF"),
 ("PANEL", "molette noire à trait blanc ; croissant blanc à sa gauche, épais en bas, pointu en haut ; rien à droite", "—"),
 ("CABIN, ACCESS", "deux basculeurs noirs, plus étroits", "ON, OFF"),
 ("GENERATOR RESET", "deux ronds blancs", "MAIN à gauche, ST-BY à droite"),
 ("SOURCE", "levier à gros bout en ogive, alu satiné, col noir, écrou six pans gris", "GPU, BATT, OFF"),
 ("GENERATOR", "même levier", "ST-BY, MAIN, OFF"),
 ("Barre de coupure", "tube à cinq bagues orange et bandes noires brillantes ; deux bras noirs plats qui sortent de deux fentes verticales", "relevée : bras inclinés vers le haut ; baissée : bras presque droits, barre devant les leviers"),
 ("ENGINE MODE", "levier noir à bout blanc, marque APEM ; garde rouge bordeaux granitée, avec une fenêtre où l'on voit le bout blanc", "RUN, OFF"),
 ("IGNITION", "rond blanc ; anneau BLEU vif sur AUTO", "AUTO / ON"),
 ("AUX BP", "levier noir brillant à bout rond, écrou noir", "AUTO, ON, OFF"),
 ("FUEL SEL", "rond blanc ; anneau BLEU vif sur AUTO", "AUTO / MAN"),
 ("SHIFT", "rond blanc, anneau blanc, jamais bleu sur les images", "—"),
 ("STARTER", "levier noir brillant", "ON / ABORT, OFF"),
 ("AP / TRIMS", "écrou six pans alu, manchon rouge orangé au pied, levier chromé", "ON, AP OFF, OFF"),
 ("ELT", "boîtier noir ARTEX, quatre vis à six pans creux, voyant rouge rond ; basculeur noir marqué —, O, =", "ON, ARM/OFF, TEST"),
])
puces([
 "Texte de l'ELT : « EMERGENCY USE ONLY » en vertical à gauche ; « TO TEST: PRESS TEST FOR 1 SECOND THEN RELEASE » sous le basculeur [M].",
 "Moteur tournant : IGNITION et FUEL SEL en bleu, AUX BP sur AUTO, STARTER sur OFF, garde ENGINE MODE baissée (N960JB, 1:20 à 1:25) [M].",
 "La garde rouge laisse passer un peu de lumière : l'anneau bleu voisin y fait un halo [M].",
])
# 3.3
p("### 3.3 Tableau gauche", ""); images("tableau gauche")
tab(["Élément", "Aspect réel [M]"], [
 ("DISPLAY BACKUP", "bouton rouge translucide, concave ou bombé selon la vue, dans une collerette noire ou alu ; cadre blanc ouvert"),
 ("BARO", "molette noire à fine cannelure, face alu ; gravure PUSH STD"),
 ("SEATS HTRS MASTER, CB LIGHT", "post-MOD : rond blanc, OFF/ON gravé au-dessus. Pré-MOD : petit levier noir, ON en haut, OFF en bas"),
 ("ANCILL (C seulement)", "poussoir carré gris clair sous capot transparent à cadre noir et charnière à ressort ; gravure OFF/ON"),
 ("MICRO", "même capot transparent ; gravure MICRO, puis NORM/MASK sur la disposition C"),
 ("ICE LIGHT, AIRFRAME DE ICE, PROP DE ICE, WIND SHIELD", "ronds blancs à bague noire et filet clair"),
 ("Touche de mode et INERT SEP", "deux poussoirs carrés gris sombre, satinés, à cadre noir. Un sous-cadre blanc les relie aux trois ronds"),
 ("PITOT L/R & STALL HTR", "poussoir carré ; mot « OFF » blanc allumé quand il est coupé (N1253C)"),
 ("Levier de train", "grosse calotte noire brillante, bande blanche mate derrière : une roue stylisée. Bras noir coudé, fente verticale à bouts ronds, UP en haut, DN en bas"),
 ("Voyants N, L, R", "disques verts à lettre noire, environ 10 mm ; éteints : pastilles beige gris"),
 ("GEAR UNSAFE", "rectangle ; éteint, il reste lisible en gris-brun"),
 ("CHECK DOWN, LIGHT TEST", "deux petits boutons métal"),
 ("PARK BRAKE", "bouton noir à barrette, index blanc ; arc blanc de OFF (en haut) à ON (à droite)"),
 ("DUMP", "capot transparent à cadre rouge vif, charnière en haut, axe métal ; dessous, poussoir gris clair avec « NORM » vert dans le coin haut"),
 ("BLEED", "petit levier noir à bout blanc ; AUTO en haut, OFF/RST en bas"),
 ("FAN", "molette noire striée à trait blanc ; arc blanc, OFF, AUTO, puis trois tailles de ventilateur"),
 ("TEMP", "même molette ; arc dégradé bleu à gauche, rouge à droite"),
 ("CABIN CTRL, désembuage", "deux ronds blancs ; le second sous un pictogramme de pare-brise ; anneau VERT quand CABIN CTRL est actif (N960Z)"),
])
puces([
 "Sous la planche, au milieu : prise USB à langue bleue dans un cadre blanc (pictogramme batterie et éclair), et prise casque ronde noire à cœur doré, dans une bosse moulée [M].",
 "Bas du cadre de porte, côté avant : une grosse bague ovale noire en nid d'abeille, à cheval sur le joint des deux garnitures. Elle est sur plusieurs avions. Rôle non trouvé [M].",
 "Flanc gauche sous la planche : creux noir avec la poignée de réglage des palonniers [D 7.3.6, repère 12] [M].",
])
# 3.4
p("### 3.4 Centre : bandeau haut, HomeSafe, contrôleurs", ""); images("centre")
puces([
 "De gauche à droite : MASTER WARNING, MASTER CAUTION, MD302, grille de micro à 7 trous, LVL, GMC 711 [M, N960JB 0:24].",
 "MASTER : deux petits rectangles. Éteints, on voit quand même le rouge et l'orange, plus les mots [M].",
 "MD302 : deux dalles dans un cadre noir à quatre vis, une molette noire en bas au centre. Il reste allumé sur sa batterie après la coupure (44:56) [M].",
 "LVL : poussoir carré noir, lettres cyan [M].",
 "GMC 711 : molettes noires crantées, légendes blanches, séparations par traits blancs. Un petit trait blanc vertical s'allume à droite de la touche active. Une flèche blanche à côté de XFR montre le côté couplé [M].",
 "Plaquette au-dessus : « USE OF HOMESAFE FUNCTION RESTRICTED TO SITUATIONS OF PILOT INCAPACITATION », lettres blanches sur noir, HOMESAFE et PILOT INCAPACITATION en gras [M].",
 "Plaque d'immatriculation : plexi transparent biseauté, lettres blanches italiques sur fond noir [M].",
 "HomeSafe : bosse de la casquette ; plaque noire bombée à deux vis noyées ; bouton rouge orangé au fond d'un puits ; anneau orange ouvert en bas ; HOMESAFE en arc, PRESS AND HOLD orange, pictogramme gris clair [M].",
 "GTC 580 : cadre granité noir ; en haut, molette à deux étages ; trois touches à barre blanche ; en bas, petite molette. Page d'accueil MFD : 16 icônes en 4 × 4 [M, N960JB 0:42].",
 "Vide-poche à droite du GMC : creux noir à bord grainé. Souvent un carnet dedans [M].",
])
# 3.5
p("### 3.5 Tableau droit", ""); images("tableau droit")
puces([
 "Joue droite : plaque noire à deux vis avec DISPLAY BACKUP et BARO. Le bas est nu [M].",
 "Plaque sous le PFD droit : lisse, presque vide. À droite, prise USB double (A et C) dans un cadre blanc (N960JB) [M].",
 "ALTERNATE STATIC SOURCE PULL TO ACTIVATE : texte blanc sur cinq lignes ; tirette noire brillante à deux étages [M].",
 "RAM AIR : étiquette claire à lettres rouges « RAM AIR / PULL TO OPEN » et triangle rouge. La commande est un petit boîtier carré gris clair à disque rond, sous la planche [M] [D 7.3.8, repère 14].",
 "Puits de pieds droit : cloison noire à deux grandes ouvertures ovales verticales, bord clair [M, N960Z].",
 "Extincteur rouge TOTAL à étiquette jaune, manomètre, levier blanc, debout derrière les disjoncteurs [M].",
 "Flanc : accoudoir en vague, double couture (blanche sur beige, rouge sur noir), aérateur à boule dans l'angle avant [M].",
])
# 3.6
p("### 3.6 Console centrale", ""); images("console")
puces([
 "Forme : dessus incliné à coins très arrondis, arête en bourrelet un centimètre sous le dessus ; face arrière verticale. Dessus peint en noir satiné, flancs lisses noirs ou gainés de similicuir selon l'avion [M].",
 "Pommeau : forme de selle ; coque en plastique noir satiné ; insert en cuir noir, double couture noire. « AT DISC » blanc devant, « TO/GA » blanc avec une flèche à gauche. Coussinet à couture rouge sur la figure du manuel seulement [M] [D 652].",
 "Tige : gris clair mat. La fente est fermée par deux lèvres de tissu noir. Repères MAX, IDLE, REV entre deux traits, des deux côtés [M].",
 "Volant de compensateur : noir, tranche striée, usée jusqu'au métal clair sur les avions qui volent. NOSE DOWN avec triangle vers le haut, NOSE UP vers le bas [M].",
 "GND FEATHER : bouton carré à quatre carreaux sous capot, entre deux crochets blancs [M].",
 "AILERON TRIM : basculeur gris clair dans un cadre blanc, L et R [M].",
 "Volets : palette gris clair, tige noire coudée, grille en escalier ; repères UP, TO, LDG [M].",
 "FUEL TANK SELECTOR : coupelle noire brillante à barrette, trait blanc d'index ; secteurs blancs L et R ; « 553L 146 us gal » sous chacun ; secteurs rouges OFF en bas [M].",
 "Sous le sélecteur : une trappe rectangulaire noire. Au ras du plancher, la sangle de secours du train (partie 3.13) [M].",
])
# 3.7
p("### 3.7 Disjoncteurs", ""); images("disjoncteurs")
p("**Comment les ampérages ont été lus** [M]", "")
puces([
 "Avion de 2025 : vidéo de référence, image native de 3840 pixels, à 41:30, 41:33, 41:35 et 41:39. Les chiffres font 8 à 9 pixels de haut. L'image de 41:45 est moins nette.",
 "F-WWRJ : photo officielle de 5000 pixels (avion d'essai, photo retouchée). Sert de second avis.",
 "Contrôle par calcul à 41:33 : 47 têtes comparées chacune aux autres (hors têtes à 7½, lisibles d'emblée). Les 47 sont retrouvées comme lues à l'œil.",
 "Têtes à deux chiffres : ICE DETEC, PROP DE ICE et PITOT R & STALL donnent 15 (premier signe « 1 » à 0,93-0,96 contre 0,83 au mieux pour les autres ; second « 5 » à 0,94-0,95 contre 0,86). Le calcul n'a pas testé le zéro : c'est l'œil qui l'écarte, face à cinq « 10 » témoins (`tetes_2493s_deux_chiffres.jpg`).",
 "LDG GEAR : second signe 5 net. Premier signe 3 en tête sur quatre images, mais de peu devant 2 (0,79-0,87 contre 0,74-0,81). Donc « illisible » : 25 ou 35, et 35 est le plus probable.",
 "Une tête cachée ou floue reste « illisible ». Rien n'est déduit d'une place voisine.",
 "Images de preuve : `brouillon/disj_net/`. Colonne « Appui » : sur quoi repose la valeur. « F-WWRJ seul » est à confirmer si une meilleure photo arrive.",
])
tab(["Rangée", "Place", "Gravure officielle", "Barre", "Avion de 2025", "F-WWRJ (essai)", "À retenir (A)", "Appui", "État sur l'avion de 2025", "Note"], [(a, b, c, d, e, f, "**%s**" % g if re.match(r"\d", g) else g, ap, h, i) for (a, b, c, d, e, f, g, h, i), ap in zip(DJ, AP)])
nb = lambda f: sum(1 for d in DJ if f(d))
p("Bilan : %d places. Valeur retenue : %d (deux avions d'accord : %d ; avion de 2025 seul ou préféré : %d ; F-WWRJ seul : %d). Illisible : %d. Bouchée : %d, dont ADF à confirmer. Plaque nue : %d." % (len(DJ), valeurs, combien("les deux"), combien("avion de 2025"), combien("F-WWRJ"), nb(lambda d: d[6] == "illisible"), nb(lambda d: d[6].startswith("bouché")), nb(lambda d: d[6] == "—")), "",
  "Quatre valeurs diffèrent entre les deux avions : %s. La table retient l'avion de 2025." % ", ".join(d[2] for d, x in zip(DJ, AP) if x.endswith("diffère")), "")
p("**Aspect du panneau** [M]", "")
puces([
 "Plaque noire mate, lettres blanches au-dessus de chaque bouton. Bouton : cylindre noir satiné, chiffre blanc à plat sur la face ronde. Écrou noir brillant à six pans derrière : il accroche un point de lumière.",
 "Bandeau supérieur : plaque à part, inclinée autrement, cadre blanc. Bande vert foncé « BUS 1 », vert clair « BUS 2 » à lettres claires, blanche « BUS 4 » à lettres noires ; un cadre blanc entoure MASTER. Les gravures sont SOUS les boutons. Les chiffres y sont couchés : ils se lisent de bas en haut.",
 "Collerettes de couleur : anneaux de plastique épais, fendus d'un trait, plus larges que le bouton. L'ampérage reste visible au centre.",
 "ESS BUS TIE : NORM à gauche, EMER à droite, sur fond rouge ; garde rouge (F-WWRJ, F-HAHF).",
 "Filets de séparation, coupés par les écrous : blanc entre les rangées 1 et 2, rouge pâle entre les barres essentielles et BUS 1, vert entre les rangées 4 et 5 puis 6 et 7, rouge vif autour de BATT BUS (jaune-vert sur F-HAHF).",
 "Le filet rouge pâle fait une marche : il contourne les places 8 et 9 nues de la rangée 3 et enferme IGNITION.",
 "Bord gauche : bande avec le nom des barres, écrit de haut en bas : claire et rouge en haut (ESS BUS 1 et 2), trois verts au milieu, rouge en bas (BATT BUS).",
 "Places 8 et 9 de la rangée 3, place 5 de la rangée 8 : plaque pleine, sans trou. STORM : disque noir plat à fin cercle gris, au ras de la plaque. ADF semble pareil, image floue [E].",
])
# 3.8
p("### 3.8 Volants", ""); images("volant")
puces([
 "Cornes : coques noires satinées lisses, ligne de joint fine sur l'arête. Bague lisse, puis cuir noir à gros grain, double surpiqûre (noire ou grise selon l'avion) [M].",
 "Platines rondes noires à deux petites vis. Gravures blanches en arc : CHECK, IDENT, TIMER d'un côté ; NOSE DOWN, YL et YR, AP / TRIM DISC, CWS de l'autre. Les deux volants sont en miroir [M].",
 "CHECK est la gravure complète (post-MOD). Pré-MOD : CLEAR [M].",
 "Bouton de trim : gros cylindre noir à gradins, avec un second bouton plus petit au centre. DISC : bouton rouge vif à petit trou central [M].",
 "Badge ovale noir mat en creux dans un bourrelet, « TBM » en alu brossé. Arbre noir brillant, collerette noire [M].",
 "Traces : fines rayures et poussière claire sur les cornes [M].",
])
# 3.9
p("### 3.9 Palonniers", ""); images("palonniers")
puces([
 "Deux pédales noires larges par pilote. Haut à stries verticales (frein), bas à stries horizontales. Taches d'usure brunes [M].",
 "Colonne centrale noire en tôle courbée, tenue par deux vis chromées ou laiton [M].",
])
# 3.10
p("### 3.10 Sièges, ceintures, masques", ""); images("sièges")
puces([
 "Cuir noir avec passepoil et couture rouges (F-HAHF) ; cuir beige perforé à passepoil bleu et double couture bleue (guide 2025) ; cuir taupe (N279SF) [M].",
 "Dos des sièges avant : coque en deux pans, arête en pyramide au centre, appuie-tête large intégré (N279SF, 7:41) [M].",
 "Housses noires « TBM . DAHER » sur les avions de présentation : ne pas les modéliser comme le siège [M].",
 "Sangles gris ardoise à trois raies, ou beiges selon l'intérieur ; boucles chromées ; deux bretelles qui passent par une ouverture haute du dossier [M].",
 "Masques de l'équipage : un derrière chaque siège avant, pendu en haut de la paroi, sous le plafond ; noir, pinces rouges, tuyau vert, dans un creux noir de la garniture [M]. Cela va avec la page 841 du manuel.",
])
# 3.11
p("### 3.11 Porte pilote", ""); images("porte pilote")
puces([
 "Garniture en deux tons : clair en haut, plus foncé en bas. Accoudoir cousu, vide-poche moulé, petite grille ronde [M].",
 "Levier long poli à flanc noir. Étiquettes en arc rouge et blanc : PULL & TURN, HOLD TO UNLOCK. Bouton noir rond dans une bague claire [M].",
 "Poignée de tirage encastrée à cadre chromé. Aérateur à boule au bout de l'accoudoir [M].",
 "Cadre : joint noir crénelé, gâches dorées, vis laiton ; anneau blanc à grille au seuil, côté assise ; marchepied en alu poli, replié au bas de l'ouverture [M].",
])
# 3.12
p("### 3.12 Plafond du poste", ""); images("plafond")
puces([
 "Garniture crème ou blanc cassé, grain très fin, joints nets entre panneaux [M].",
 "OXYGEN : levier chromé sur plaque noire ON / OFF, au fond d'un creux ovale, juste derrière AP / TRIMS [M].",
 "PANEL EMER : molette noire striée dans un petit creux ; étiquette blanche à lettres noires « PANEL EMER / BRT <- OFF » [M] [D 7.3.2, repère 4].",
 "Haut-parleur : trous ronds percés dans la garniture, environ 8 × 8, sans grille rapportée [M].",
 "Projecteur orientable de secours : petite lampe chromée au fond d'un creux en demi-lune [M] [D 7.3.2, repères 1 et 3].",
 "Aérateurs : bague claire à gradins, buse chromée [M]. Plafonnier : petit bloc métal à hublot rond [E].",
 "Trois ou quatre petites fentes rectangulaires noires [M]. Rôle non trouvé.",
])
# 3.13
p("### 3.13 Plancher", ""); images("plancher")
puces([
 "Moquette rase brun-gris, deux coutures en long entre les sièges, coupée net autour de la console [M].",
 "Sangle noire à plat derrière la console, étiquette blanche à lettres rouges « LDG GEAR EMERGENCY ACCESS PULL » [M] [D 7.3.9, repère 3].",
])
# 3.14
p("### 3.14 Vitrages, montants, pare-soleil", ""); images("vitrages et montants")
puces([
 "Montant central : capot noir gainé, arêtes vives, une vis noire. Il couvre la moitié haute ; le bas est crème [M].",
 "Pare-soleil : feuille fumée gris-vert, transparente, bord concave, tenue par un profilé noir. Bras noir articulé sur une platine ronde à vis, au plafond [M].",
 "Champignon rouge sur tige chromée à ressort, un par pare-soleil, juste au-dessus du bras. Il est absent du manuel. Butée ou verrou du pare-soleil [E].",
 "Glaces : joint noir épais ; montants latéraux crème ou beiges. L'hélice se voit au milieu du pare-brise [M].",
])
# 3.15
p("### 3.15 Cabine derrière", ""); images("cabine derrière")
puces([
 "Plafond blanc cassé, hublots à teinte bleue réglable, bandeau de carbone, passepoil rouge (F-HAHF) ou bleu (N960Z) [M].",
 "Du siège pilote, on voit surtout le dos des sièges avant, les masques et le haut des parois [M].",
])
# 3.16
p("### 3.16 Écrans : ce qu'ils affichent", ""); images("écrans")
p("**Mise sous tension** [M, avion de 2025, 43:51 à 44:24]", "")
puces([
 "Ordre vu : « INITIALIZING SYSTEM / CHECKING FOR DATABASE UPDATES » ; logo GARMIN au MFD ; logo TBM blanc et 960 rouge ; puis PFD avec « AHRS ALIGN: Keep Wings Level » et « NO GPS POSITION ».",
 "Au même moment : MASTER WARNING et CAUTION allumés, trois verts du train, anneaux bleus au plafond.",
 "Le bandeau moteur est d'abord sur le PFD, avec la liste CAS (PRESSU OFF, FUEL PRESS, OXY CYL CLOSED, DOOR, VACUUM LOW, LOW VOLTAGE...).",
 "MFD prêt : « ENGINE READY » près de l'ITT (N960Z, 2:20).",
])
p("**Démarrage réel** [M, N960JB, vidéo WNnnKuvnjEw ; lecture à l'écran, ±1 s]", "")
tab(["Vidéo (s)", "Chrono", "TRQ %", "NG %", "ITT °C", "Hélice tr/min", "Huile PSI", "Remarque"], [(a, b, c, d, e, f, "non lu" if g is None else g, h) if True else 0 for a, b, c, d, e, f, g, h in DEMARRAGE])
p("Huile à 46 °C pendant tout le relevé. Repères affichés dans une autre vidéo (r_LIsSvm-tE, 2:16) : allumage à NG 8 %, l'ITT monte vers 13 % (850 °C au plus), démarreur coupé à 45 %, pompe et allumage coupés à 55 %.", "")
p("**Croisière** [M]", "")
tab(["Paramètre", "FL270 (N960JB)", "FL250 (N960JB [E])"], CROISIERE)
p("PFD en montée (N960Z, 12:01) : 25 700 ft, +4050 ft/min, 134 kt, M 0,346, OAT -20 °C [M].", "")

p("## 4. Couleurs relevées", "", "Médianes de petites zones, en sRVB. Elles dépendent de l'éclairage : ce sont des points de départ, pas des mesures de peinture [M ±10 à 15 par canal].", "")
tab(["Élément", "RVB", "Hexa", "Lumière", "Note"], [(n, "%d, %d, %d" % c, "#%02X%02X%02X" % c, l, t) for n, c, l, t in COUL])
p("## 5. Petites cotes", "", "Aucune photo ne porte d'échelle. Tout dépend d'une cote supposée : la dalle de 12 pouces (258 mm de large) ou l'écrou de 14 mm [E].", "")
tab(["Élément", "Cote", "Source et précision"], COTES)

p("## 6. La nuit", "", "Une seule vidéo nette : RvUqWsNQA3Q, 14:30 à 18:50 et 19:50 [M].", "")
tab(["Élément", "De nuit"], [
 ("Lettres et filets de la planche et de la console", "blanc neutre, à peine chaud ; cadres complets ; aucun débordement"),
 ("Fond des plaques, leviers, volants, pommeau", "noirs ; seulement éclairés par les écrans"),
 ("Boutons ronds", "un anneau blanc fin ; le centre reste noir"),
 ("Touches des écrans / des GTC", "un petit triangle blanc / un petit trait blanc"),
 ("GMC 711", "arcs blancs autour des molettes ; légendes ternes ; trait blanc vif aux modes actifs"),
 ("HOMESAFE", "anneau, mot et PRESS AND HOLD orange ; bouton rouge sombre"),
 ("LVL", "cyan"),
 ("Dégivrage", "« AUTO » bleu clair sous la touche de mode ; un mot blanc terne sous INERT SEP (illisible, OFF d'après le manuel)"),
 ("DUMP", "« NORM » vert"),
 ("TEMP", "arc bleu puis rouge, éclairé"),
 ("Train rentré", "voyants invisibles. Au sol : trois verts vifs"),
 ("MASTER éteints", "rouge-brun très sombre, encore lisible"),
 ("Panneau supérieur", "non filmé de nuit"),
])

p("## 7. Différences avec le manuel, et réponses aux questions des autres fichiers", "")
tab(["Sujet", "Manuel ou question ouverte", "Ce que montrent les images", "Source"], [
 ("ESS BUS TIE (contradiction 1)", "NORM à gauche (p. 803) ou à droite (p. 793)", "NORM à GAUCHE, EMER à droite sur fond rouge : la figure 803 a raison", "F-WWRJ, `brouillon/c/ww_bandeau.jpg`"),
 ("6e place du bandeau (contradiction 6)", "trou vide (803) ou disjoncteur (636, 648)", "avion de 2025 : MASTER, bandeau BUS 4, collerette verte, 1 A. F-HAHF : plaque nue sans trou", "07b ; `brouillon/c/disj_haf.jpg`"),
 ("SHAKER, HOME SAFE, ICE DETEC, AOA (contradiction 15)", "dessinés vides, décrits présents", "montés tous les quatre", "07a"),
 ("Options", "liste d'équipement non trouvée", "VDL, DATA LINK, SATCOM, DME, TAS, XPDR 2, RADIO ALTI montés ; STORM bouché ; ADF semble bouché, image floue [E]", "07a"),
 ("Masques (contradiction 9)", "paroi derrière les sièges (841) ou au-dessus du siège opposé (178)", "un derrière chaque siège, en haut de la paroi : page 841", "15a, 12c"),
 ("AP / TRIMS", "ordre [E]", "ON, AP OFF, OFF de haut en bas", "02b"),
 ("Bascule ELT", "sens inconnu", "ON en haut, ARM/OFF au milieu, TEST en bas", "02b"),
 ("Crash lever", "coulisse ou pivote ?", "pivote : l'inclinaison des deux bras change entre relevé et baissé", "02a, 02d, `brouillon/vid/Z_2643_barre.png`"),
 ("Couleur du crash lever", "hachures noires et blanches", "cinq bagues ORANGE, bandes noires", "02a, 02d"),
 ("PANEL : sens", "« à fond à gauche », puis « tout éteint »", "le croissant est épais en bas à gauche, à la butée OFF, et pointu en haut. Le sens reste donc celui du manuel : on augmente en tournant à droite [E]", "02a"),
 ("Gravure « CHECK... »", "fin inconnue", "CHECK, sans suite", "08a"),
 ("Gravure CWS", "inconnue", "CWS, en arc", "08a"),
 ("AP/TRIM DISC", "—", "« AP / TRIM » au-dessus, « DISC » dessous", "08c"),
 ("CABIN CTRL actif", "couleur non donnée", "anneau VERT", "03e, N960Z"),
 ("PITOT L/R & STALL HTR coupé", "non montré", "« OFF » blanc allumé", "03d, N1253C"),
 ("MICRO", "« MICRO » vert (844)", "mot crème ou ambre clair sur N1253C et N960JB ; vert sur N960Z : les deux existent", "03c, 03d, 03e"),
 ("ANCILL", "absent de tout le manuel", "poussoir OFF/ON sous capot, avions de 2024 et 2025. Fonction inconnue", "03a, 03b"),
 ("Champignon rouge", "absent", "un par pare-soleil", "02a, 02b, 14a"),
 ("Bague en nid d'abeille", "absente", "bas du cadre de la porte pilote", "03b"),
 ("Textes ECS", "FAN, TEMP, CABIN CTRL (838)", "pareil sur les avions de série. « CONTROL » et « CREW » : avions de présentation seulement", "03e, 06b"),
 ("Titre électrique", "ELECTRIC POWER", "ELECTRIC POWER. « ELECTRICAL » vient d'une retouche", "02a, 02d"),
 ("FADEC", "FADEC CH.A et CH.B", "pareil en 2025 ; « EEC » sur F-WWRJ", "07a"),
])

p("## 8. Vidéos utiles et minutes à regarder", "")
tab(["Vidéo", "Titre", "Durée", "Est-ce un 960 ?", "Minutes"], [("https://www.youtube.com/watch?v=" + a, b, c, d, e) for a, b, c, d, e in VIDEOS])
p("La vidéo de référence a des sous-titres automatiques en français. Les passages de 36:08 à 36:30 et de 38:04 à 38:31 ont été lus : ils expliquent FUEL SEL, DUMP, BLEED et le dégivrage. Rien sur ANCILL.", "")

FIN = [
 ("Planche entière", "planche entière", "5/5", "une vue bien de face, disposition C, écrans allumés, non retouchée"),
 ("Panneau supérieur", "panneau supérieur", "5/5", "le panneau rétroéclairé de nuit ; IGNITION ON et FUEL SEL MAN allumés en vert"),
 ("Tableau gauche", "tableau gauche", "5/5", "ANCILL et MICRO/MASK actionnés ; INERT SEP allumé et lisible ; dégivrage en vert"),
 ("Centre", "centre", "5/5", "gravure de la molette du MD302 ; MASTER de très près"),
 ("Tableau droit", "tableau droit", "4/5", "la plaque droite de face, sans volant devant"),
 ("Console", "console", "5/5", "GND FEATHER allumé ; gâchette d'inversion de près"),
 ("Disjoncteurs", "disjoncteurs", "4/5", "sept têtes du haut gauche cachées par un casque sur l'avion de 2025 (lues sur F-WWRJ, sauf ESS BUS 1) ; le coin bas droit caché par une jambe"),
 ("Volants", "volant", "5/5", "le dos des cornes : PTT, COM 2"),
 ("Palonniers", "palonniers", "3/5", "les pédales droites ; la poignée de réglage ; la course"),
 ("Sièges", "sièges", "3/5", "un siège avant sans housse, de face ; les commandes de réglage ; les touches de chauffage (sens HI / LOW)"),
 ("Porte pilote", "porte pilote", "4/5", "la porte fermée vue du siège ; le verrou de près"),
 ("Plafond", "plafond", "4/5", "une vue de dessous, à plat, de tout le plafond"),
 ("Plancher", "plancher", "2/5", "une vraie photo du plancher, côté pilote et entre les sièges ; la trappe ouverte"),
 ("Vitrages et montants", "vitrages et montants", "4/5", "la glace latérale gauche entière ; la commande de teinte de près"),
 ("Cabine derrière", "cabine derrière", "5/5", "rien de bloquant"),
 ("Écrans", "écrans", "5/5", "les autres pages du MFD et des GTC ; un PFD au décollage"),
]
p("## 9. Table finale", "")
tab(["Zone", "Images", "Qualité", "Ce qui manque"], [(a, ", ".join("`%s`" % os.path.basename(i["fichier"]).split("_")[0] for i in IM if i["zone"] == z), q, m) for a, z, q, m in FIN])

INCONNU = [
 "Ampérages : ESS BUS 1 (deux signes flous) ; SATCOM HEATER, RH LDG LIGHT et PULSE SYST (montés, chiffre non lu) ; LDG GEAR (25 ou 35, 35 plus probable). Six valeurs viennent de l'avion d'essai seul.",
 "Collerettes d'AP SERVOS, FLAPS et AIL TRIM : têtes cachées sur l'avion de 2025. F-WWRJ n'a aucune collerette, il ne permet donc pas de trancher.",
 "ADF : bouché ou monté, à confirmer sur une image nette.",
 "Fonction d'ANCILL, du champignon rouge, de la bague en nid d'abeille et des petites fentes du plafond.",
 "Aspect de MICRO sur MASK, de DUMP pressé, de GND FEATHER allumé.",
 "Gravures de PTT et de COM 2 ; sérigraphie de la molette du MD302.",
 "Sens HI / LOW du chauffage de siège.",
 "Panneau supérieur de nuit.",
 "Cotes vraies : aucune photo avec une règle ou une cote officielle.",
]
p("## 10. Ce qui reste inconnu", ""); puces(INCONNU)
p("## 11. Sources", "")
tab(["Source", "Adresse", "Ce qu'elle a donné"], [
 ("Daher, page du TBM 960", "https://www.tbm.aero/page/tbm960", "photo maîtresse F-WWRJ (retouchée), 5000 × 3333"),
 ("Daher, communiqués", "https://www.tbm.aero/news", "photos de cabine"),
 ("Wikimedia Commons, F-HAHF, Matti Blume, CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/Category:F-HAHF_(aircraft)", "trois photos libres, 6720 × 4480"),
 ("AOPA, essai de 2022", "https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2022/2206/2206p_turbine/", "plafond de face, console de dessus, planche en vol, porte"),
 ("Guide « TBM Essential Guide » de Daher (2025)", "https://huginnaviation.com/wp-content/uploads/2025/05/DAHER-TBM-Essential-Guide.pdf", "poste beige vu de l'arrière, page 13"),
 ("Annonce d'un TBM 960 de 2025", "https://www.aircraft.com/aircraft/207121591/2025-daher-tbm-960", "capture directe du MFD"),
 ("YouTube", "adresses en partie 8", "la plupart des détails"),
 ("Manuel du TBM 960, Édition 0, Révision 04", "déjà sur le disque", "comparaison, figures 7.3.2 à 7.3.9 et 7.9.3"),
])
open(F + "/faits_photos.md", "w", encoding="utf-8", newline="\n").write("\n".join(O).rstrip() + "\n")

# --- données ------------------------------------------------------------------------------------------------------
J["nombre"] = len(IM)
J["avions"] = [dict(zip(("avion", "annee", "disposition", "source", "usage"), a)) for a in AVIONS]
J["disjoncteurs"] = [dict(zip(("rangee", "place", "gravure", "barre", "amperes_avion_2025", "amperes_FWWRJ", "a_retenir", "etat_avion_2025", "note"), d), appui=x) for d, x in zip(DJ, AP)]
J["disjoncteurs_methode"] = "Avion de 2025 : vidéo V0XP2xJzegQ, images natives à 2490, 2493, 2495 et 2499 s (2164 s pour le coin bas droit). F-WWRJ : photo officielle retouchée. 47 têtes contrôlées par calcul à 2493 s, 47 d'accord. « illisible » : chiffre flou ou caché, jamais deviné. « bouché » : gravure présente, trou obturé. « — » : plaque nue."
J["couleurs_sRVB"] = [dict(element=n, rvb=list(c), hexa="#%02X%02X%02X" % c, lumiere=l, note=t) for n, c, l, t in COUL]
J["petites_cotes"] = [dict(zip(("element", "cote", "source_precision"), c)) for c in COTES]
J["demarrage_reel"] = dict(source="https://www.youtube.com/watch?v=WNnnKuvnjEw", avion="N960JB", releve=[dict(zip(("video_s", "chrono", "trq_pct", "ng_pct", "itt_c", "helice_tr_min", "huile_psi", "remarque"), d)) for d in DEMARRAGE])
J["croisiere"] = [dict(zip(("parametre", "FL270", "FL250"), c)) for c in CROISIERE]
J["videos"] = [dict(adresse="https://www.youtube.com/watch?v=" + a, titre=b, duree=c, est_un_960=d, minutes=e) for a, b, c, d, e in VIDEOS]
J["table_finale"] = [dict(zone=a, images=[os.path.basename(i["fichier"]) for i in IM if i["zone"] == z], qualite=q, manque=m) for a, z, q, m in FIN]
J["inconnu"] = INCONNU
json.dump(J, open(F + "/faits_photos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
K = json.load(open(F + "/faits_photos.json", encoding="utf-8"))
print("images", len(K["images"]), "| présentes", sum(os.path.exists(i["fichier"]) for i in K["images"]), "| disjoncteurs", len(K["disjoncteurs"]), "| zones couvertes", {i["zone"] for i in IM} == {z for _, z, _, _ in FIN})
print("valeur", valeurs, "| deux avions", combien("les deux"), "| 2025", combien("avion de 2025"), "| F-WWRJ", combien("F-WWRJ"), "| diffèrent", [d[2] for d, x in zip(DJ, AP) if x.endswith("diffère")], "|", "illisible", nb(lambda d: d[6] == "illisible"), "bouché", nb(lambda d: d[6].startswith("bouché")), "nue", nb(lambda d: d[6] == "—"), "| md", len("\n".join(O)))
