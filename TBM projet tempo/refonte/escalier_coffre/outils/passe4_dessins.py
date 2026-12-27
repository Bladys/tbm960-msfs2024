# -*- coding: utf-8 -*-
"""etiquettes du coffre et de la prise : vrais mots a la place des tirets, d'apres le manuel."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


def bloc(debut, fin, neuf):
    global t
    i = t.index(debut); j = t.index(fin, i); t = t[:i] + neuf + t[j:]


rem('''Textes : placards 5 et 17 du manuel PIM TBM 960 (fichier page 83 et suivantes). Les etiquettes que les photos montrent sans qu'on puisse les lire sont rendues par des traits, sans texte invente.''', '''Textes : placards 5 et 17 du manuel PIM TBM 960 (fichier page 83 et suivantes). Les etiquettes que les photos montrent sans qu'on puisse les lire portent des mots pris au manuel (pages 7.9.1, 7.9.6 et 7.15.8) : leur place et leur mise en page sont mesurees, leur texte est estime [E].''')
rem('calculateur=(3.20, 1.10),', 'calculateur=(3.20, 1.10), coffre_eps=(3.40, .80), coffre_dctu=(1.70, .62),')
bloc('''    t = Toile("coffre_charge")''', '''    for y, s_ in ((.010, "FOR LOADING''', '''    t = Toile("coffre_charge")                                             # lettres blanches seules, sans fond ni filet, comme sur yt900_max [V]
    t.texte(-.985, .222, "50 kg - 110 lbs MAXIMUM", police(B, .112), blanc, "l", 1.97); f = police(A, .080)
''')
bloc('''    # ---- etiquette de la trappe de parc''', '''    # ---- etiquette du coffret creme''', '''    # ---- etiquette de la trappe de parc : illisible sur F-HAHF et N330KT ; mise en page relevee [M] (bande claire en haut, cadre fin, rectangle sombre en haut a l'arriere, colonne claire) ; texte [E], tire de la note du manuel page 7.9.6
    t = Toile("gpu_trappe_notice"); t.cadre(-1.36, -1.275, 1.36, 1.275, .08, fond=(30, 31, 33, 255)); t.cadre(-1.33, -1.245, 1.33, 1.245, .06, coul=filet, ep=.022); t.cadre(-1.33, 1.045, 1.33, 1.245, .06, fond=blanc); t.cadre(-1.25, -1.165, .40, .985, .03, fond=clair); t.cadre(.48, .36, 1.25, .985, .03, fond=noir, coul=clair, ep=.012)
    t.texte(0, 1.145, "GROUND POWER RECEPTACLE", police(B, .094), noir, "m", 2.06); f, fb = police(A, .070), police(B, .074); y = .860
    for s_, g in (("BEFORE CONNECTING", 0), ("A GPU, ENSURE THAT", 0), ("ITS VOLTAGE IS", 0), ("REGULATED BETWEEN", 0), ("27.5 V AND 28.5 V", 1), None, ("SET GPU CURRENT", 0), ("LIMIT PER PLACARD", 0), None, ("DO NOT USE BATTERIES", 1), ("PACK AS GPU SOURCE", 1), None, ("SOURCE SELECTOR", 0), ("SET TO GPU", 0)) if False else [("BEFORE CONNECTING", 0), ("A GPU, ENSURE THAT", 0), ("ITS VOLTAGE IS", 0), ("REGULATED BETWEEN", 0), ("27.5 V AND 28.5 V", 1), ("", 0), ("SET GPU CURRENT", 0), ("LIMIT PER PLACARD", 0), ("", 0), ("DO NOT USE BATTERIES", 1), ("PACK AS GPU SOURCE", 1), ("", 0), ("SOURCE SELECTOR", 0), ("SET TO GPU", 0)]:
        if s_: t.texte(-1.17, y, s_, fb if g else f, noir, "l"); y -= .158
        else: y -= .075
    f = police(B, .066); t.texte(.865, .885, "28 V DC", police(B, .088), blanc); a = t.p(.56, .775); b = t.p(1.17, .445); t.d.rounded_rectangle((*a, *b), .165 * q, outline=blanc, width=round(.014 * q))      # brochage de la prise MS3506 : deux grosses broches, une petite
    for x, r in ((.705, .062), (.895, .062), (1.055, .036)): X, Y = t.p(x, .61); t.d.ellipse((X - r * q, Y - r * q, X + r * q, Y + r * q), fill=blanc)
    for y, s_ in ((.215, "GPU DOOR"), (.085, "MUST BE"), (-.045, "CLOSED"), (-.175, "BEFORE"), (-.305, "TAXI")): t.texte(.865, y, s_, f, clair)
    t.garde()

    # ---- deux lignes claires au bas de la bande de la trappe, vues sur LVYd [M] ; illisibles : mots du placard 17 [E]
    t = Toile("gpu_trappe_lignes"); f = police(B, .088); t.texte(-.335, .105, "EXT PWR", f, (214, 212, 204, 255), "l", .62); t.texte(-.335, -.105, "28 V DC", f, (214, 212, 204, 255), "l", .50); t.garde()

''')
bloc('''    t = Toile("coffret_creme")''', '''    # ---- trous de la tablette''', '''    t = Toile("coffret_creme"); t.cadre(-1.05, -.24, 1.05, .24, .03, fond=noir); t.cadre(-.985, -.175, .985, .175, .012, fond=(226, 224, 215, 255)); t.texte(0, .0, "ACCESSORIES", police(B, .135), (58, 58, 56, 255), "m", 1.50); t.garde()

    # ---- plaques des deux boitiers sombres : noms donnes par le manuel (EPS 7.9.1, DCTU 7.15.8) ; plaques [E]
    t = Toile("coffre_eps"); t.cadre(-1.70, -.40, 1.70, .40, .06, fond=noir); t.cadre(-1.655, -.355, 1.655, .355, .04, coul=clair, ep=.014); t.texte(-1.52, .150, "ELECTRICAL POWER SYSTEM BOX", police(B, .122), blanc, "l", 3.04); t.barre(-1.52, 1.52, .015, .010, clair); f = police(A, .098); t.texte(-1.52, -.165, "EPS", police(B, .150), blanc, "l", .42)
    t.texte(-.78, -.100, "28 V DC - MAIN BUS BAR", f, blanc, "l"); t.texte(-.78, -.250, "ISOLATE BATTERY BEFORE OPENING", police(A, .074), (226, 176, 40, 255), "l"); t.garde()
    t = Toile("coffre_dctu"); t.cadre(-.85, -.31, .85, .31, .05, fond=(206, 208, 206, 255)); t.cadre(-.815, -.275, .815, .275, .035, coul=noir, ep=.011); t.texte(-.70, .095, "DCTU", police(B, .165), noir, "l", .74); f = police(A, .066)
    for y, s_ in ((-.090, "DATA COLLECTION AND"), (-.195, "TRANSMISSION UNIT")): t.texte(-.70, y, s_, f, noir, "l")
    t.garde()

''')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
