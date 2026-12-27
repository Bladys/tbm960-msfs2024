# Adapte ecrire_faits.py à la nouvelle table des disjoncteurs (une seule fois).
p = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/scripts/ecrire_faits.py"
s = open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
rep('''    if im["fichier"].endswith("07a_disjoncteurs.png"): im["montre"] = "Panneau presque entier ; ampérages lisibles sur les têtes ; collerettes rouges FADEC CH.A et CH.B ; extincteur."; im["qualite_sur_5"] = 4
    if im["fichier"].endswith("07b_disjoncteurs_bloc_haut.png"): im["montre"] = "Bloc du haut : RUD TRIM bleu, LDG GEAR blanc, et MASTER vert sous un bandeau BUS 4."; im["qualite_sur_5"] = 4
''', '''    for deb, t, txt in (("07a_", 2493, "Panneau presque entier, à 41:33 : ampérages lisibles sur les têtes ; collerettes rouges FADEC CH.A et CH.B ; places nues et place bouchée."),
                        ("07b_", 2499, "Bloc du haut, à 41:39 : RUD TRIM bleu, LDG GEAR blanc, MASTER vert sous un bandeau BUS 4 ; extincteur.")):
        if "/" + deb in im["fichier"]:
            im.update(fichier=D + "/images/" + {"07a_": "07a_disjoncteurs.jpg", "07b_": "07b_disjoncteurs_bloc_haut.jpg"}[deb], taille_px="1008 x 768", adresse="https://www.youtube.com/watch?v=V0XP2xJzegQ&t=%ds" % t, montre=txt, qualite_sur_5=5)
''')
rep('O = []\ndef p(*l)', '''num = lambda t: (re.match(r"\\d+½?", t) or [None])[0]                       # « 5 (flou) » -> « 5 »
def appui(d):
    v, w, a = num(d[4]), num(d[5]), d[6]
    if not re.match(r"\\d", a): return ""
    if "ou" in d[5]: return "avion de 2025 ; F-WWRJ : %s" % d[5]
    if v and w: return "les deux avions" if v == w else "avion de 2025 ; F-WWRJ diffère"
    return "avion de 2025 seul" if v else "F-WWRJ seul"
AP = [appui(d) for d in DJ]; combien = lambda t: sum(1 for x in AP if x.startswith(t)); valeurs = sum(1 for d in DJ if re.match(r"\\d", d[6]))
O = []
def p(*l)''')
i, j = s.index(' "**Ampérages : %d des 83'), s.index(' "**Les têtes de disjoncteurs portent')
s = s[:i] + ''' "**Ampérages : %d des 83 places ont une valeur**, dont %d lues pareil sur deux avions différents. Le manuel n'en donne aucune. Table en partie 3.7." % (valeurs, combien("les deux")),\n''' + s[j:]
rep('**Les têtes de disjoncteurs portent leur ampérage en blanc**, dans un creux rond.', '**Les têtes de disjoncteurs portent leur ampérage en blanc**, à plat sur la face ronde.')
rep('Seul STORM est bouché [M].', 'Seuls STORM et ADF sont bouchés [M].')
i, j = s.index('p("**Comment les ampérages ont été lus.**'), s.index('p("**Aspect du panneau** [M]", "")')
s = s[:i] + '''p("**Comment les ampérages ont été lus** [M]", "")
puces([
 "Avion de 2025 : vidéo de référence, image native de 3840 pixels, à 41:30, 41:33, 41:35 et 41:39. Les chiffres font 8 à 9 pixels de haut. L'image de 41:45 est moins nette.",
 "F-WWRJ : photo officielle de 5000 pixels (avion d'essai, photo retouchée). Sert de second avis.",
 "Contrôle par calcul à 41:33 : 47 têtes comparées chacune aux autres. Les 47 sont retrouvées comme lues à l'œil.",
 "Têtes à deux chiffres : ICE DETEC, PROP DE ICE et PITOT R & STALL donnent 15 (premier signe « 1 » à 0,93-0,96 contre 0,83 au mieux pour les autres ; second « 5 » à 0,94-0,95 contre 0,86).",
 "LDG GEAR : second signe 5 net. Premier signe 3 en tête sur quatre images, mais de peu devant 2 (0,79-0,87 contre 0,74-0,81). D'où « 35 (probable) ».",
 "Une tête cachée ou floue reste « illisible ». Rien n'est déduit d'une place voisine.",
 "Images de preuve : `brouillon/disj_net/`. Colonne « Appui » : sur quoi repose la valeur. « F-WWRJ seul » est à confirmer si une meilleure photo arrive.",
])
tab(["Rangée", "Place", "Gravure officielle", "Barre", "Avion de 2025", "F-WWRJ (essai)", "À retenir (A)", "Appui", "État sur l'avion de 2025", "Note"], [(a, b, c, d, e, f, "**%s**" % g if re.match(r"\\d", g) else g, ap, h, i) for (a, b, c, d, e, f, g, h, i), ap in zip(DJ, AP)])
nb = lambda f: sum(1 for d in DJ if f(d))
p("Bilan : %d places. Valeur retenue : %d (deux avions d'accord : %d ; avion de 2025 seul ou préféré : %d ; F-WWRJ seul : %d). Illisible : %d. Bouchée : %d. Plaque nue : %d." % (len(DJ), valeurs, combien("les deux"), combien("avion de 2025"), combien("F-WWRJ"), nb(lambda d: d[6] == "illisible"), nb(lambda d: d[6] == "bouché"), nb(lambda d: d[6] == "—")), "",
  "Quatre valeurs diffèrent entre les deux avions : %s. La table retient l'avion de 2025." % ", ".join(d[2] for d, x in zip(DJ, AP) if x.endswith("diffère")), "")
''' + s[j:]
i, j = s.index(' "Plaque noire mate, lettres blanches au-dessus'), s.index('# 3.8')
s = s[:i] + ''' "Plaque noire mate, lettres blanches au-dessus de chaque bouton. Bouton : cylindre noir satiné, chiffre blanc à plat sur la face ronde. Écrou noir brillant à six pans derrière : il accroche un point de lumière.",
 "Bandeau supérieur : plaque à part, inclinée autrement, cadre blanc. Bande vert foncé « BUS 1 », vert clair « BUS 2 » à lettres claires, blanche « BUS 4 » à lettres noires ; un cadre blanc entoure MASTER. Les gravures sont SOUS les boutons. Les chiffres y sont couchés : ils se lisent de bas en haut.",
 "Collerettes de couleur : anneaux de plastique épais, fendus d'un trait, plus larges que le bouton. L'ampérage reste visible au centre.",
 "ESS BUS TIE : NORM à gauche, EMER à droite, sur fond rouge ; garde rouge (F-WWRJ, F-HAHF).",
 "Filets de séparation, coupés par les écrous : blanc entre les rangées 1 et 2, rouge pâle entre les barres essentielles et BUS 1, vert entre les rangées 4 et 5 puis 6 et 7, rouge vif autour de BATT BUS (jaune-vert sur F-HAHF).",
 "Le filet rouge pâle fait une marche : il contourne les places 8 et 9 nues de la rangée 3 et enferme IGNITION.",
 "Bord gauche : bande avec le nom des barres, écrit de haut en bas : claire et rouge en haut (ESS BUS 1 et 2), trois verts au milieu, rouge en bas (BATT BUS).",
 "Places 8 et 9 de la rangée 3, place 5 de la rangée 8 : plaque pleine, sans trou. STORM et ADF : disque noir plat à fin cercle gris, au ras de la plaque.",
])
''' + s[j:]
rep('TAS, XPDR 2, RADIO ALTI montés ; STORM bouché"', 'TAS, XPDR 2, RADIO ALTI montés ; STORM et ADF bouchés"')
rep('("Disjoncteurs", "disjoncteurs", "4/5", "les 5 premières places, le bas droit, et 5 têtes à deux signes ; une photo nette de face réglerait tout")', '("Disjoncteurs", "disjoncteurs", "5/5", "sept têtes du haut gauche cachées par un casque sur l\'avion de 2025 (lues sur F-WWRJ, sauf ESS BUS 1) ; le coin bas droit caché par une jambe")')
i, j = s.index(' "Ampérages : ESS BUS 1, LDG GEAR'), s.index(' "Fonction d\'ANCILL')
s = s[:i] + ''' "Ampérages : ESS BUS 1 (deux signes flous) ; SATCOM HEATER, RH LDG LIGHT et PULSE SYST (montés, chiffre non lu). LDG GEAR : 35 probable, à confirmer.",\n''' + s[j:]
rep('J["disjoncteurs"] = [dict(zip(("rangee", "place", "gravure", "barre", "amperes_avion_2025", "amperes_FWWRJ", "a_retenir", "etat_avion_2025", "note"), d)) for d in DJ]', 'J["disjoncteurs"] = [dict(zip(("rangee", "place", "gravure", "barre", "amperes_avion_2025", "amperes_FWWRJ", "a_retenir", "etat_avion_2025", "note"), d), appui=x) for d, x in zip(DJ, AP)]')
i, j = s.index('J["disjoncteurs_methode"]'), s.index('J["couleurs_sRVB"]')
s = s[:i] + '''J["disjoncteurs_methode"] = "Avion de 2025 : vidéo V0XP2xJzegQ, images natives à 2490, 2493, 2495 et 2499 s (2164 s pour le coin bas droit). F-WWRJ : photo officielle retouchée. 47 têtes contrôlées par calcul à 2493 s, 47 d'accord. « illisible » : chiffre flou ou caché, jamais deviné. « bouché » : gravure présente, trou obturé. « — » : plaque nue."\n''' + s[j:]
rep('"non vu", nb(lambda d: d[6] == "non vu"), "nue"', '"bouché", nb(lambda d: d[6] == "bouché"), "nue"')
rep('print("valeur", nb(lambda d: re.match(r"\\d", d[6]))', 'print("valeur", valeurs, "| deux avions", combien("les deux"), "| 2025", combien("avion de 2025"), "| F-WWRJ", combien("F-WWRJ"), "| diffèrent", [d[2] for d, x in zip(DJ, AP) if x.endswith("diffère")], "|"')
open(p, "w", encoding="utf-8").write(s); print("script adapté")
