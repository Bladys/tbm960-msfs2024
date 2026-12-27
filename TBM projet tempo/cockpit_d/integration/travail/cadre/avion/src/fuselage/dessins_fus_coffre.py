# -*- coding: utf-8 -*-
"""Etiquettes du module coffre : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes : placards 5 et 17 du manuel PIM TBM 960 (fichier page 83 et suivantes). Les etiquettes que les photos montrent sans qu'on puisse les lire sont rendues par des traits, sans texte invente.
TAILLES : largeur, hauteur en pouces ; pieces_fus_coffre.py les lit aussi."""
import os, random

PPP, E = 300, 4                                      # finesse des images, surechantillonnage
TAILLES = dict(coffre_charge=(2.20, .80), gpu_placard=(4.25, 1.52), gpu_trappe_notice=(2.72, 2.55), gpu_trappe_lignes=(.72, .42), coffret_creme=(2.10, .48), calculateur=(3.20, 1.10))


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
    t = Toile("coffre_charge"); t.cadre(-1.10, -.40, 1.10, .40, .07, fond=noir); t.cadre(-1.065, -.365, 1.065, .365, .05, coul=(104, 104, 102, 255), ep=.008)
    t.texte(-.985, .222, "50 kg - 110 lbs MAXIMUM", police(B, .112), blanc, "l", 1.97); f = police(A, .080)
    for y, s_ in ((.010, "FOR LOADING INSTRUCTIONS"), (-.130, "SEE \u201cWEIGHT AND BALANCE DATA\u201d"), (-.270, "IN PILOT\u2019S OPERATING HANDBOOK")): t.texte(-.985, y, s_, f, blanc, "l")
    t.garde()

    # ---- placard 17 : prise de parc, sur le capot au-dessus de la trappe ; longueurs des lignes mesurees sur LVYd
    t = Toile("gpu_placard"); t.cadre(-2.125, -.76, 2.125, .76, .14, fond=noir); t.cadre(-2.085, -.72, 2.085, .72, .11, coul=blanc, ep=.036); f = police(B, .172)
    for y, l, s_ in ((.500, 2.14, "EXTERNAL POWER"), (.245, 2.86, "28 VOLTS D.C. NOMINAL"), (-.010, 1.12, "800 AMPS"), (-.265, 3.06, "STARTING CAPACITY MIN"), (-.520, 3.50, "DO NOT EXCEED 1000 AMPS")): t.texte(0, y, s_, f, blanc, "m", l)
    t.garde()

    # ---- etiquette de la trappe de parc : illisible sur F-HAHF et N330KT ; bande claire en haut, cadre fin, rectangle sombre en haut a l'arriere, lignes de texte rendues par des traits
    t = Toile("gpu_trappe_notice"); t.cadre(-1.36, -1.275, 1.36, 1.275, .08, fond=(30, 31, 33, 255)); t.cadre(-1.33, -1.245, 1.33, 1.245, .06, coul=filet, ep=.022); t.cadre(-1.33, 1.075, 1.33, 1.245, .06, fond=blanc); t.cadre(-1.25, -1.165, .38, 1.02, .03, fond=clair); t.cadre(.46, .42, 1.25, 1.02, .02, fond=noir)
    t.mots(-1.13, .26, .86, 12, .175, .058, gris, 3); t.mots(.50, 1.22, .28, 9, .165, .052, clair, 8)
    t.garde()

    # ---- deux lignes claires au bas de la bande de la trappe, vues sur LVYd ; illisibles : deux traits de longueurs inegales
    t = Toile("gpu_trappe_lignes"); t.mots(-.34, .34, .105, 2, .21, .085, (206, 204, 196, 255), 4); t.garde()

    # ---- etiquette du coffret creme, illisible sur LVY1 : fond blanc, filet noir, une ligne pale rendue par des traits
    t = Toile("coffret_creme"); t.cadre(-1.05, -.24, 1.05, .24, .03, fond=noir); t.cadre(-.985, -.175, .985, .175, .012, fond=(226, 224, 215, 255)); t.mots(-.84, .84, .0, 1, .1, .062, (142, 140, 130, 255), 6); t.garde()

    # ---- plaque du calculateur : les seuls mots sont ceux du manuel (FADEC, CH.A et CH.B des disjoncteurs) ; aucune photo ne la montre
    t = Toile("calculateur"); t.cadre(-1.60, -.55, 1.60, .55, .08, fond=noir); t.cadre(-1.54, -.49, 1.54, .49, .05, coul=clair, ep=.018); t.texte(0, .16, "FADEC", police(B, .30), blanc, "m", 1.62); t.barre(-1.38, 1.38, -.12, .014, clair); f = police(A, .13)
    for x, s_ in ((-.74, "CH. A"), (.74, "CH. B")): t.texte(x, -.30, s_, f, blanc)
    t.garde()


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1] if len(sys.argv) > 1 else "dessins")
