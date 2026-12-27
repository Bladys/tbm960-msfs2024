# -*- coding: utf-8 -*-
"""Etiquettes et marquages du module equipements : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes : manuel PIM TBM 960 (plaque 30, ELT LOCATED HERE), fiche S67-2002 (DO NOT PAINT), releve de la plaque constructeur. Tout est redessine ; le numero de serie reste vide.
Coordonnees des dessins : pouces, origine au centre de l'etiquette, x dans le sens de lecture, y vers le haut."""
import os, math

PPP, E = 300, 3                                      # finesse des images, surechantillonnage


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = PPP * E; POL = r"C:\Windows\Fonts"
    noir, blanc, gris, jaune, rouge = (22, 22, 24, 255), (241, 241, 238, 255), (58, 60, 64, 255), (238, 190, 22, 255), (190, 22, 28, 255)

    def police(nom, pouces):
        """police dont les capitales ont la hauteur demandee."""
        f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * q * 1000 / (b[3] - b[1]))))
    A, B, N = "arial.ttf", "arialbd.ttf", "ARIALNB.TTF"
    N = N if os.path.exists(os.path.join(POL, N)) else B

    class Toile:
        def __init__(s, l, h, fond=(0, 0, 0, 0)):
            s.l, s.h = l, h; s.im = Image.new("RGBA", (round(l * q), round(h * q)), fond); s.d = ImageDraw.Draw(s.im)

        def p(s, x, y): return ((x + s.l / 2) * q, (s.h / 2 - y) * q)

        def poly(s, L, coul): s.d.polygon([s.p(*c) for c in L], fill=coul)

        def trait(s, L, ep, coul, ferme=False):
            L = [s.p(*c) for c in L]; L = L + [L[0]] if ferme else L; s.d.line(L, fill=coul, width=max(1, round(ep * q)), joint="curve"); r = ep * q / 2
            for x, y in L: s.d.ellipse((x - r, y - r, x + r, y + r), fill=coul)

        def cadre(s, x0, y0, x1, y1, r, coul=None, ep=0.0, fond=None):
            a, b = s.p(x0, y1), s.p(x1, y0); s.d.rounded_rectangle((*a, *b), r * q, outline=coul, width=max(1, round(ep * q)) if coul else 0, fill=fond)

        def texte(s, x, y, t, f, coul, ancre="mm", chasse=0.0):
            """capitales : y au milieu de leur hauteur. chasse : espace ajoute entre les lettres, en pouces. Rend la largeur."""
            H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; W = [f.getlength(c) + chasse * q for c in t]; l = sum(W) - chasse * q; X, Y = s.p(x, y); X -= l * {"l": 0, "m": .5, "r": 1}[ancre[0]]
            for c, w in zip(t, W): s.d.text((X, Y + hc / 2), c, font=f, fill=coul, anchor="ls"); X += w
            return l / q

        def arc(s, t, f, coul, cx, cy, R, demi):
            """capitales centrees sur le rayon R, reparties sur +/- demi degres autour de la verticale."""
            W = [f.getlength(c) for c in t]; tot = sum(W); esp = max(0.0, (2 * math.radians(demi) * R * q - tot) / (len(t) - 1)); a = math.pi / 2 + (tot + esp * (len(t) - 1)) / 2 / (R * q); H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; k = int(f.size * 1.6)
            for c, w in zip(t, W):
                m = a - w / 2 / (R * q); a -= (w + esp) / (R * q)
                if c == " ": continue
                g = Image.new("RGBA", (2 * k, 2 * k), coul[:3] + (0,)); ImageDraw.Draw(g).text((k, k + hc / 2), c, font=f, fill=coul, anchor="ms"); g = g.rotate(math.degrees(m) - 90, Image.BICUBIC); X, Y = s.p(cx + R * math.cos(m), cy + R * math.sin(m)); s.im.alpha_composite(g, (round(X - k), round(Y - k)))

        def garde(s, nom): s.im.resize((round(s.l * PPP), round(s.h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))

    # ---- KEEP CLEAN en arc au-dessus du disque des prises statiques ; le centre du disque est a 0,985 po sous celui de l'etiquette
    for c in "dg":
        t = Toile(2.86, 1.10); t.arc("KEEP CLEAN", police(B, .270), blanc, 0, -.985, 1.300, 62); t.garde("keep_clean_" + c)

    # ---- triangle rouge a large lisere blanc aux coins ronds, pointe en bas : ELT LOCATED HERE (cotes de N14NX, N961PG et F-HAHF)
    t = Toile(2.86, 2.06); G, D, P = (-1.21, .757), (1.21, .757), (.06, -.793); t.trait([G, D, P], .42, blanc, True); t.poly([G, D, P], blanc); t.poly([G, D, P], rouge)
    for y, h, s_ in ((.565, .185, "ELT"), (.285, .185, "LOCATED"), (.005, .185, "HERE")): t.texte(.0, y, s_, police(B, h), blanc)
    t.garde("elt_ici")

    # ---- plaque du constructeur, redessinee d'apres la vue de pres de N14NX : gravure gris brun, champs plus sombres frappes en noir ; numero de serie laisse vide
    t = Toile(3.50, 2.44); gr, ch, fr = (104, 98, 96, 255), (100, 91, 89, 255), (28, 26, 28, 255); u = lambda L: [((x - 810) / 1000, (1070 - y) / 1000) for x, y in L]
    def quart(cx, cy, rx, ry, a0, a1, n=24): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy - ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    r4 = lambda x0, y0, x1, y1: t.poly(u([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), gr)
    for x, y in ((28, 32), (156, 32), (28, 139)): r4(x, y, x + 64, y + 53)      # les trois carres du sigle
    t.poly(u([(156, 139), (290, 139)] + quart(290, 275, 131, 136, 90, -90) + [(156, 411), (156, 252), (221, 252), (221, 355), (290, 355)] + quart(290, 274, 66, 81, -90, 90) + [(156, 193)]), gr)      # D ouvert a gauche
    t.poly(u([(430, 411), (552, 139), (615, 139), (732, 411), (664, 411), (640, 355), (582, 355), (582, 299), (618, 299), (582, 215), (547, 299), (582, 299), (582, 355), (523, 355), (498, 411)]), gr)      # A
    r4(775, 141, 836, 411); r4(955, 141, 1016, 411); r4(836, 243, 955, 301)      # H
    r4(1090, 141, 1152, 411); r4(1152, 141, 1307, 194); r4(1152, 243, 1290, 302); r4(1152, 360, 1307, 411)      # E
    r4(1374, 141, 1437, 411); t.poly(u([(1437, 141), (1515, 141)] + quart(1515, 235, 98, 94, 90, -90) + [(1437, 329), (1437, 272), (1508, 272)] + quart(1508, 233, 40, 39, -90, 90) + [(1437, 194)]), gr); t.poly(u([(1474, 322), (1552, 319), (1617, 411), (1546, 411)]), gr)      # R

    def ligne(x0, x1, y, h, s_, f_=B, coul=gr):
        """texte de hauteur h etire pour tenir exactement de x0 a x1, y au milieu des capitales."""
        f = police(f_, h); l = f.getlength(s_) / q; t.texte(x0, y, s_, f, coul, "lm", (x1 - x0 - l) / (len(s_) - 1))
    champ = lambda x0, y0, x1, y1: t.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ch)
    ligne(-1.514, -.203, .383, .1146, "MANUFACTURER"); t.texte(-.128, .383, ":", police(B, .1146), gr); ligne(-.051, .886, .383, .1146, "COMPAGNIE"); ligne(.947, 1.487, .383, .1146, "DAHER")
    ligne(-1.514, -.807, .067, .1165, "A/C TYPE"); champ(-.731, -.032, .130, .156); ligne(-.675, .111, .074, .1573, "TBM 700", A, fr); ligne(.215, .537, .067, .1165, "MSN"); champ(.639, -.032, 1.496, .156)
    ligne(-1.514, .238, -.2505, .1146, "TYPE CERTIFICATE No."); champ(.325, -.337, 1.496, -.1505); ligne(.402, 1.488, -.229, .1573, "EASA A010", A, fr)
    ligne(-1.514, -.7525, -.569, .1146, "CONTROL"); ligne(-.785, .808, -1.0215, .1107, "POA No. FR.21G.0018")
    x, y, r = -.502, -.563, .171; a, b = t.p(x - r, y + r), t.p(x + r, y - r); t.d.ellipse((*a, *b), fill=ch); cl = (196, 190, 184, 255); w = lambda L: [(x + (c - 437) / 2000, y - (e - 405) / 2000) for c, e in L]      # poincon de controle
    t.trait([(x + .1305 * math.cos(math.radians(k)), y + .1305 * math.sin(math.radians(k))) for k in range(-105, 206, 5)], .0045, cl)
    for L in ([(160, 395), (660, 425)], [(295, 365), (305, 232), (385, 308)], [(475, 232), (386, 230), (386, 305), (472, 308), (470, 372), (380, 368)], [(474, 306), (556, 232), (552, 375)], [(283, 565), (338, 468), (372, 560)], [(300, 538), (360, 535)], [(428, 573), (440, 478), (500, 480), (528, 520), (505, 565), (428, 573)]): t.trait(w(L), .0045, cl)
    for x0, y0, x1, y1 in ((-1.7276, 1.0, -1.7276, -.98), (1.7218, 1.0, 1.7218, -.98), (-1.55, 1.1876, 1.55, 1.1876), (-1.55, -1.1779, 1.55, -1.1779)): t.trait([(x0, y0), (x1, y1)], .006, gr)      # filet grave autour, interrompu aux rivets
    t.garde("plaque_constructeur")

    # ---- radioaltimetre : fleche en contour vers l'avant, consigne au bord arriere ; cotes lues sur la photo du fabricant redressee par ses quatre trous
    for i in (1, 2):
        t = Toile(2.36, 3.36); y0, y1, y2, d, g = 1.665, .955, .062, .213, .124; F = [(0, y0), (.417, y1), (d, y1), (d, y2), (-d, y2), (-d, y1), (-.417, y1)]; t.poly(F, noir)
        t.poly([(0, 1.42), (d, y1 + g), (d - g, y1 + g), (d - g, y2 + g), (-d + g, y2 + g), (-d + g, y1 + g), (-d, y1 + g)], (0, 0, 0, 0))
        f = police(A, .214); l = t.texte(9, 9, "DO NOT PAINT", f, noir); t.texte(0, -1.349, "DO NOT PAINT", f, noir, chasse=max(0.0, (2.31 - l) / 11)); t.garde("radioalt_%d" % i)

    # ---- repere jaune du point de levage : tete carree sur deux jambes ecartees
    t = Toile(1.92, 1.50); t.poly([(-.54, .68), (.54, .68), (.54, .06), (.90, -.54), (.70, -.68), (.13, -.06), (-.13, -.06), (-.70, -.68), (-.90, -.54), (-.54, .06)], jaune); t.garde("cric_avant")

    # ---- reperes jaunes : petites fleches trapues, pointe en haut, .37 x .54 po (contour ajuste sur N14NX a 41 points par pouce : tete .67 de la hauteur, fut .54 de la largeur) ; les deux du joint du capot, plus petites, .36 x .46 po (N330KT) ; jaune citron (N330KT)
    citron = (240, 212, 20, 255)
    for i in range(1, 7):
        t = Toile(.42, .72); kx, ky = (.96, .85) if i < 3 else (1.0, 1.0); E1 = [(x * kx, y * ky) for x, y in [(0, .27), (.185, -.09), (.10, -.09), (.10, -.27)]]; t.poly(E1 + [(-x, y) for x, y in E1[:0:-1]], citron); t.garde("point_jaune_%d" % i)

    # ---- numero de serie peint sous la plaque du constructeur (gauche) et sous la plaque d'immatriculation (droite) : capitales etroites blanches, comme N14NX et F-HAHF ; quatre zeros, chiffres d'essai
    for c, l, h in (("g", 2.70, .66), ("d", 2.05, .50)):
        t = Toile(l + .10, h + .10); f = police(N, h); s_ = "N°0000"; W_ = f.getlength(s_) / q; t.texte(-l / 2, 0, s_, f, blanc, "lm", (l - W_) / (len(s_) - 1)); t.garde("numero_" + c)


if __name__ == "__main__":
    import sys; dessine(sys.argv[1])
