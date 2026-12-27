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
        t = Toile(2.86, 1.10); t.arc("KEEP CLEAN", police(B, .235), blanc, 0, -.985, 1.285, 59); t.garde("keep_clean_" + c)

    # ---- triangle rouge a lisere blanc, pointe en bas : ELT LOCATED HERE
    t = Toile(2.72, 1.80); G, D, P = (-1.246, .76), (1.246, .76), (.03, -.80); m = .066
    t.poly([(G[0] - .095, G[1] + m), (D[0] + .095, D[1] + m), (D[0] + .105, D[1] - .02), (P[0] + .07, P[1] - .085), (P[0] - .07, P[1] - .085), (G[0] - .105, G[1] - .02)], blanc); t.poly([G, D, P], rouge)
    for y, h, s_ in ((.565, .185, "ELT"), (.285, .185, "LOCATED"), (.005, .185, "HERE")): t.texte(.0, y, s_, police(B, h), blanc)
    t.garde("elt_ici")

    # ---- plaque du constructeur : textes graves en gris fonce, champs plus sombres, numero de serie laisse vide
    t = Toile(3.28, 2.28); champ = (112, 116, 122, 90); t.texte(-1.18, .86, "DAHER", police(B, .27), gris, "lm", .045); t.trait([(-1.18, .635), (1.18, .635)], .012, gris)
    e_ = police(A, .078); v_ = police(B, .115); t.texte(-1.50, .47, "MANUFACTURER", e_, gris, "lm"); t.texte(-.54, .47, "COMPAGNIE DAHER", v_, gris, "lm")
    t.texte(-1.50, .15, "A/C TYPE", e_, gris, "lm"); t.cadre(-.92, .03, .16, .27, .02, gris, .008, champ); t.texte(-.38, .15, "TBM 700", v_, gris); t.texte(.32, .15, "MSN", e_, gris, "lm"); t.cadre(.64, .03, 1.50, .27, .02, gris, .008, champ)
    t.texte(-1.50, -.20, "TYPE CERTIFICATE No.", e_, gris, "lm"); t.cadre(-.12, -.32, 1.50, -.08, .02, gris, .008, champ); t.texte(.69, -.20, "EASA A010", v_, gris)
    t.texte(-1.18, -.66, "CONTROL", e_, gris, "lm"); x, y, r = -.32, -.70, .225; a, b = t.p(x - r, y + r), t.p(x + r, y - r); t.d.ellipse((*a, *b), outline=gris, width=round(.016 * q)); t.trait([(x - .10, y - .02), (x - .02, y - .10), (x + .12, y + .09)], .022, gris)
    t.texte(.10, -.66, "POA No.", e_, gris, "lm"); t.texte(.10, -.84, "FR.21G.0018", v_, gris, "lm"); t.garde("plaque_constructeur")

    # ---- radioaltimetre : fleche en contour vers l'avant, consigne au bord arriere
    for i in (1, 2):
        t = Toile(2.30, 3.36); y0 = 1.62; F = [(0, y0), (.42, y0 - .69), (.205, y0 - .69), (.205, y0 - 1.60), (-.205, y0 - 1.60), (-.205, y0 - .69), (-.42, y0 - .69)]; g = .098; t.poly(F, noir)
        t.poly([(0, y0 - .20), (.255, y0 - .69 + g), (.205 - g, y0 - .69 + g), (.205 - g, y0 - 1.60 + g), (-.205 + g, y0 - 1.60 + g), (-.205 + g, y0 - .69 + g), (-.255, y0 - .69 + g)], (0, 0, 0, 0))
        f = police(A, .215); l = t.texte(9, 9, "DO NOT PAINT", f, noir); t.texte(0, -1.335, "DO NOT PAINT", f, noir, chasse=max(0.0, (2.20 - l) / 11)); t.garde("radioalt_%d" % i)

    # ---- repere jaune du point de levage : tete carree sur deux jambes ecartees
    t = Toile(1.98, 2.02); t.poly([(-.54, .94), (.54, .94), (.54, .18), (.91, -.80), (.64, -.95), (.16, -.02), (-.16, -.02), (-.64, -.95), (-.91, -.80), (-.54, .18)], jaune); t.garde("cric_avant")

    # ---- points jaunes de reperage
    for i in range(1, 5):
        t = Toile(.62, .62); a, b = t.p(-.30, .30), t.p(.30, -.30); t.d.ellipse((*a, *b), fill=jaune); t.garde("point_jaune_%d" % i)


if __name__ == "__main__":
    import sys; dessine(sys.argv[1])
