# -*- coding: utf-8 -*-
"""Etiquettes du module coffre : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes : placards 5 et 17 du manuel PIM TBM 960 (fichier page 83 et suivantes). Les etiquettes que les photos montrent sans qu'on puisse les lire portent des mots pris au manuel (pages 7.9.1, 7.9.6 et 7.15.8) : leur place et leur mise en page sont mesurees, leur texte est estime [E].
TAILLES : largeur, hauteur en pouces ; pieces_fus_coffre.py les lit aussi."""
import os, random

PPP, E = 300, 4                                      # finesse des images, surechantillonnage
TAILLES = dict(coffre_charge=(2.20, .80), gpu_placard=(4.25, 1.52), gpu_trappe_notice=(2.72, 2.55), gpu_trappe_lignes=(.72, .42), coffret_creme=(2.10, .48), coffre_housse=(2.30, 1.02), calculateur=(3.20, 1.10), coffre_eps=(2.95, .80), coffre_dctu=(1.70, .62), coffre_trous_av=(13.58, 3.50), coffre_trous_ar=(13.58, 4.62))
TROUS = dict(coffre_trous_av=(13.21, 3.12), coffre_trous_ar=(13.21, 4.25)); PPT = 90      # zones perforees de la tablette : etendue des centres des trous, finesse de l'image


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = PPP * E; POL = r"C:\Windows\Fonts"; noir, blanc, clair, gris, filet = (17, 17, 19, 255), (238, 238, 234, 255), (196, 197, 194, 255), (118, 120, 122, 255), (222, 222, 218, 255)

    def police(nom, pouces):
        """police dont les capitales ont la hauteur demandee."""
        f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * q * 1000 / (b[3] - b[1]))))

    class Toile:
        def __init__(s, nom):
            s.nom = nom; s.l, s.h = TAILLES[nom]; s.im = Image.new("RGBA", (round(s.l * q), round(s.h * q)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)

        def p(s, x, y): return ((x + s.l / 2) * q, (s.h / 2 - y) * q)

        def cadre(s, x0, y0, x1, y1, r, coul=None, ep=0.0, fond=None):
            a, b = s.p(x0, y1), s.p(x1, y0); s.d.rounded_rectangle((*a, *b), r * q, outline=coul, width=max(1, round(ep * q)) if coul else 0, fill=fond)

        def texte(s, x, y, t, f, coul, ancre="m", largeur=None):
            """capitales : y au milieu de leur hauteur ; largeur : ligne etiree ou serree a cette longueur en jouant sur l'espace entre les lettres."""
            H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; W = [f.getlength(c) for c in t]; ch = (largeur * q - sum(W)) / (len(t) - 1) if largeur else 0.0; l = sum(W) + ch * (len(t) - 1); X, Y = s.p(x, y); X -= l * {"l": 0, "m": .5, "r": 1}[ancre]
            for c, w in zip(t, W): s.d.text((X, Y + hc / 2), c, font=f, fill=coul, anchor="ls"); X += w + ch
            return l / q

        def barre(s, x0, x1, y, ep, coul): a, b = s.p(x0, y + ep / 2), s.p(x1, y - ep / 2); s.d.rectangle((*a, *b), fill=coul)

        def mots(s, x0, x1, y0, n, pas, ep, coul, graine):
            """fausses lignes d'un texte illisible : un tiret par mot, aucune lettre."""
            H = random.Random(graine)
            for i in range(n):
                x = x0; fin = x1 - (0 if i % 4 else .10) - (.38 * (x1 - x0) if i == n - 1 else 0)
                while x < fin - 1.2 * ep: l = min(H.uniform(1.6, 5.2) * ep, fin - x); s.barre(x, x + l, y0 - i * pas, ep, coul); x += l + .75 * ep

        def garde(s): s.im.resize((round(s.l * PPP), round(s.h * PPP)), Image.LANCZOS).save(os.path.join(dossier, s.nom + ".png"))
    A, B = "arial.ttf", "arialbd.ttf"

    # ---- placard 5 : charge du coffre avant, sur la doublure de la porte ; premiere ligne plus grande, comme sur LVYd
    t = Toile("coffre_charge")                                             # lettres blanches seules, sans fond ni filet, comme sur yt900_max [V]
    t.texte(-.985, .222, "50 kg - 110 lbs MAXIMUM", police(B, .112), blanc, "l", 1.97); f = police(A, .080)
    for y, s_ in ((.010, "FOR LOADING INSTRUCTIONS"), (-.130, "SEE \u201cWEIGHT AND BALANCE DATA\u201d"), (-.270, "IN PILOT\u2019S OPERATING HANDBOOK")): t.texte(-.985, y, s_, f, blanc, "l")
    t.garde()

    # ---- placard 17 : prise de parc, sur le capot au-dessus de la trappe ; longueurs des lignes mesurees sur LVYd
    t = Toile("gpu_placard"); t.cadre(-2.125, -.76, 2.125, .76, .14, fond=noir); t.cadre(-2.085, -.72, 2.085, .72, .11, coul=blanc, ep=.036); f = police(B, .172)
    for y, l, s_ in ((.500, 2.14, "EXTERNAL POWER"), (.245, 2.86, "28 VOLTS D.C. NOMINAL"), (-.010, 1.12, "800 AMPS"), (-.265, 3.06, "STARTING CAPACITY MIN"), (-.520, 3.50, "DO NOT EXCEED 1000 AMPS")): t.texte(0, y, s_, f, blanc, "m", l)
    t.garde()

    # ---- etiquette de la trappe de parc : illisible sur F-HAHF et N330KT ; mise en page relevee [M] (bande claire en haut, cadre fin, rectangle sombre en haut a l'arriere, colonne claire) ; texte [E], tire de la note du manuel page 7.9.6
    t = Toile("gpu_trappe_notice"); t.cadre(-1.36, -1.275, 1.36, 1.275, .08, fond=(30, 31, 33, 255)); t.cadre(-1.33, -1.245, 1.33, 1.245, .06, coul=filet, ep=.022); t.cadre(-1.33, 1.045, 1.33, 1.245, .06, fond=blanc); t.cadre(-1.25, -1.165, .40, .985, .03, fond=clair); t.cadre(.48, .36, 1.25, .985, .03, fond=noir, coul=clair, ep=.012)
    t.texte(0, 1.145, "GROUND POWER RECEPTACLE", police(B, .094), noir, "m", 2.06); f, fb = police(A, .070), police(B, .074); y = .860
    for s_, g in [("BEFORE CONNECTING", 0), ("A GPU, ENSURE THAT", 0), ("ITS VOLTAGE IS", 0), ("REGULATED BETWEEN", 0), ("27.5 V AND 28.5 V", 1), ("", 0), ("SET GPU CURRENT", 0), ("LIMIT PER PLACARD", 0), ("", 0), ("DO NOT USE BATTERIES", 1), ("PACK AS GPU SOURCE", 1), ("", 0), ("SOURCE SELECTOR", 0), ("SET TO GPU", 0)]:
        if s_: t.texte(-1.17, y, s_, fb if g else f, noir, "l"); y -= .158
        else: y -= .075
    f = police(B, .066); t.texte(.865, .885, "28 V DC", police(B, .088), blanc); a = t.p(.56, .775); b = t.p(1.17, .445); t.d.rounded_rectangle((*a, *b), .165 * q, outline=blanc, width=round(.014 * q))      # brochage de la prise MS3506 : deux grosses broches, une petite
    for x, r in ((.705, .062), (.895, .062), (1.055, .036)): X, Y = t.p(x, .61); t.d.ellipse((X - r * q, Y - r * q, X + r * q, Y + r * q), fill=blanc)
    for y, s_ in ((.215, "GPU DOOR"), (.085, "MUST BE"), (-.045, "CLOSED"), (-.175, "BEFORE"), (-.305, "TAXI")): t.texte(.865, y, s_, f, clair)
    t.garde()

    # ---- deux lignes claires au bas de la bande de la trappe, vues sur LVYd [M] ; illisibles : mots du placard 17 [E]
    t = Toile("gpu_trappe_lignes"); f = police(B, .088); t.texte(-.335, .105, "EXT PWR", f, (214, 212, 204, 255), "l", .62); t.texte(-.335, -.105, "28 V DC", f, (214, 212, 204, 255), "l", .50); t.garde()

    # ---- etiquette du coffret creme, illisible sur LVY1 : fond blanc, filet noir, une ligne pale rendue par des traits
    t = Toile("coffret_creme"); t.cadre(-1.05, -.24, 1.05, .24, .03, fond=noir); t.cadre(-.985, -.175, .985, .175, .012, fond=(226, 224, 215, 255)); t.texte(0, .0, "ACCESSORIES", police(B, .135), (58, 58, 56, 255), "m", 1.50); t.garde()

    # ---- marquage au pochoir de la housse rouge [E] : lettres blanches, sans fond
    t = Toile("coffre_housse"); f = police(B, .150); t.texte(0, .36, "TBM 960", police(B, .200), blanc, "m", 1.28); t.barre(-1.08, 1.08, .175, .022, blanc); t.texte(0, .02, "ENGINE INLET", f, blanc, "m", 1.62); t.texte(0, -.21, "PITOT - STATIC", f, blanc, "m", 1.62); t.texte(0, -.42, "COVERS", police(B, .120), blanc, "m", .86); t.garde()

    # ---- plaques des deux boitiers sombres : noms donnes par le manuel (EPS 7.9.1, DCTU 7.15.8) ; plaques [E]
    t = Toile("coffre_eps"); t.cadre(-1.475, -.40, 1.475, .40, .06, fond=noir); t.cadre(-1.43, -.355, 1.43, .355, .04, coul=clair, ep=.014); t.texte(-1.31, .150, "ELECTRICAL POWER SYSTEM BOX", police(B, .118), blanc, "l", 2.62); t.barre(-1.31, 1.31, .015, .010, clair); f = police(A, .094); t.texte(-1.31, -.165, "EPS", police(B, .150), blanc, "l", .42)
    t.texte(-.66, -.100, "28 V DC - MAIN BUS BAR", f, blanc, "l"); t.texte(-.66, -.250, "ISOLATE BATTERY BEFORE OPENING", police(A, .074), (226, 176, 40, 255), "l", 1.96); t.garde()
    t = Toile("coffre_dctu"); t.cadre(-.85, -.31, .85, .31, .05, fond=(206, 208, 206, 255)); t.cadre(-.815, -.275, .815, .275, .035, coul=noir, ep=.011); t.texte(-.70, .095, "DCTU", police(B, .165), noir, "l", .74); f = police(A, .066)
    for y, s_ in ((-.090, "DATA COLLECTION AND"), (-.195, "TRANSMISSION UNIT")): t.texte(-.70, y, s_, f, noir, "l")
    t.garde()

    # ---- trous de la tablette : quinconce mesure par autocorrelation sur LVYd (pas .49 in, rangs a .39 in, diametre .224 in) ; fond noir, tranche de la tole a peine plus claire d'un cote, crasse legere autour
    for nom, (lx, la) in TROUS.items():
        k = 4 * PPT; l, h = TAILLES[nom]; im = Image.new("RGBA", (round(l * k), round(h * k)), (9, 9, 10, 0)); D = ImageDraw.Draw(im); nr, nx = round(la / .39), round(lx / .245); r = .112

        def rond(x, y, r_, c): D.ellipse(((x + l / 2 - r_) * k, (y + h / 2 - r_) * k, (x + l / 2 + r_) * k, (y + h / 2 + r_) * k), fill=c)
        for c_, dr in (((9, 9, 10, 46), .022), ((9, 9, 10, 110), .010)):
            for j in range(nr + 1):
                for i in range(j % 2, nx + 1, 2): rond(-lx / 2 + lx * i / nx, -la / 2 + la * j / nr, r + dr, c_)
        for j in range(nr + 1):
            for i in range(j % 2, nx + 1, 2): x, y = -lx / 2 + lx * i / nx, -la / 2 + la * j / nr; rond(x, y, r, (62, 60, 54, 255)); rond(x + .010, y + .006, r - .012, (10, 10, 11, 255))
        im.resize((round(l * PPT), round(h * PPT)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))

    # ---- plaque du calculateur : les seuls mots sont ceux du manuel (FADEC, CH.A et CH.B des disjoncteurs) ; aucune photo ne la montre
    t = Toile("calculateur"); t.cadre(-1.60, -.55, 1.60, .55, .08, fond=noir); t.cadre(-1.54, -.49, 1.54, .49, .05, coul=clair, ep=.018); t.texte(0, .16, "FADEC", police(B, .30), blanc, "m", 1.62); t.barre(-1.38, 1.38, -.12, .014, clair); f = police(A, .13)
    for x, s_ in ((-.74, "CH. A"), (.74, "CH. B")): t.texte(x, -.30, s_, f, blanc)
    t.garde()


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1] if len(sys.argv) > 1 else "dessins")
