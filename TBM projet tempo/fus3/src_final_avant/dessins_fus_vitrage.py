# -*- coding: utf-8 -*-
"""Etiquettes et marquages du module vitrage : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes : placards 24 et 25 du manuel PIM TBM 960 (PULL COVER, PULL TO OPEN, EXIT) et leurs versions bilingues lues dans la cabine de F-HAHF (TIRER LE CACHE, SORTIE). La consigne exterieure, illisible sur les photos, est une estimation.
Tout est redessine. Coordonnees : pouces, origine au centre, x dans le sens de lecture, y vers le haut."""
import os, math

PPP, E = 300, 3                                      # finesse des images, surechantillonnage
HUBLOTS = ("f1", "f2", "f3", "r1", "r2", "r3", "r4")


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = PPP * E; POL = r"C:\Windows\Fonts"
    blanc, rouge, rouge_vif, lisere = (238, 238, 236, 255), (176, 52, 52, 255), (186, 24, 30, 255), (186, 74, 74, 255)
    A, B, N = "arial.ttf", "arialbd.ttf", "ARIALNB.TTF"; N = N if os.path.exists(os.path.join(POL, N)) else B

    def police(nom, h):
        """police dont les capitales ont la hauteur h, en pouces"""
        f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(h * q * 1000 / (b[3] - b[1]))))

    class Toile:
        def __init__(s, l, h, fond=(0, 0, 0, 0)): s.l, s.h = l, h; s.im = Image.new("RGBA", (round(l * q), round(h * q)), fond); s.d = ImageDraw.Draw(s.im)

        def p(s, x, y): return ((x + s.l / 2) * q, (s.h / 2 - y) * q)

        def trait(s, L, ep, coul, ferme=False):
            L = [s.p(*c) for c in L]; L = L + [L[0]] if ferme else L; s.d.line(L, fill=coul, width=max(1, round(ep * q)), joint="curve"); r = ep * q / 2
            for x, y in L: s.d.ellipse((x - r, y - r, x + r, y + r), fill=coul)

        def boite(s, x0, y0, x1, y1, r, coul=None, ep=0.0, fond=None): a, b = s.p(x0, y1), s.p(x1, y0); s.d.rounded_rectangle((*a, *b), r * q, outline=coul, width=max(1, round(ep * q)) if coul else 0, fill=fond)

        def rond(s, x, y, r, coul): a, b = s.p(x - r, y + r), s.p(x + r, y - r); s.d.ellipse((*a, *b), fill=coul)

        def texte(s, x, y, t, f, coul, l=None):
            """capitales centrees en (x, y) ; l : largeur voulue, en pouces (les lettres sont espacees ou serrees)"""
            H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; W = [f.getlength(c) for c in t]; c_ = 0.0 if l is None else (l * q - sum(W)) / (len(t) - 1); X, Y = s.p(x, y); X -= (sum(W) + c_ * (len(t) - 1)) / 2
            for c, w in zip(t, W): s.d.text((X, Y + hc / 2), c, font=f, fill=coul, anchor="ls"); X += w + c_

        def garde(s, nom): s.im.resize((round(s.l * PPP), round(s.h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))

    def adouci(P, r, n=6):
        """polygone a coins arrondis (points de Bezier)"""
        R = []
        for i, b in enumerate(P):
            a, c = P[i - 1], P[(i + 1) % len(P)]; u = [(a[k] - b[k]) for k in (0, 1)]; v = [(c[k] - b[k]) for k in (0, 1)]; lu, lv = math.hypot(*u), math.hypot(*v); a = [b[k] + u[k] / lu * r for k in (0, 1)]; c = [b[k] + v[k] / lv * r for k in (0, 1)]
            R += [tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * b[k] + t * t * c[k] for k in (0, 1)) for t in (j / n for j in range(n + 1))]
        return R

    # ---- reglage d'opacite des hublots : quatre points et un carre au milieu, moins et plus, pictogramme de hublot (releves sur F-HAHF)
    t = Toile(2.62, .68)
    for i in (-2, -1, 1, 2): t.rond(.315 * i, .20, .105, blanc)
    t.boite(-.115, .085, .115, .315, .03, fond=blanc)
    for x in (-1.09, 1.09): t.boite(x - .185, -.045, x + .185, .035, .03, fond=blanc)
    t.boite(1.05, -.185, 1.13, .175, .03, fond=blanc); t.boite(-.27, -.295, .27, -.005, .08, blanc, .032); t.boite(-.17, -.215, .17, -.085, .04, blanc, .022)
    for h in HUBLOTS: t.garde("pave_" + h)

    # ---- placard 24 : cache de la poignee (contour a pointe basse)
    t = Toile(3.86, 1.34); t.trait(adouci([(-1.87, .63), (1.87, .63), (1.87, -.27), (0, -.61), (-1.87, -.27)], .10), .026, lisere, True); f = police(N, .245); t.texte(0, .33, "PULL COVER", f, rouge, 2.0); t.texte(0, -.07, "TIRER LE CACHE", f, rouge, 2.75); t.garde("issue_tirer_cache")

    # ---- placard 24 : bande rouge de la poignee interieure
    t = Toile(2.5, .36, rouge_vif); t.texte(0, 0, "PULL TO OPEN", police(B, .19), blanc, 2.05); t.garde("issue_tirer_poignee")

    # ---- placard 25 : EXIT, SORTIE, contour rouge a pointe basse
    t = Toile(4.73, 2.65); t.trait(adouci([(-2.30, 1.28), (2.30, 1.28), (2.30, -.70), (0, -1.28), (-2.30, -.70)], .21), .034, lisere, True); f = police(B, .54); t.texte(-.05, .69, "EXIT", f, rouge, 1.80); t.texte(0, -.19, "SORTIE", f, rouge, 2.82); t.garde("issue_sortie")

    # ---- dehors : bande rouge le long de la charniere de la poignee, deux petites lignes au-dessus de l'encoche
    t = Toile(3.0, 1.96); t.boite(-1.49, .745, 1.49, .965, .03, None, 0, (184, 60, 62, 255)); f = police(B, .185); t.texte(0, -.15, "PULL TO", f, rouge, 1.18); t.texte(0, -.58, "OPEN", f, rouge, .78); t.garde("issue_bande_rouge")
