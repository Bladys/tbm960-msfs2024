# -*- coding: utf-8 -*-
"""Plaques du module karman : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Plaques 28 et 29 du manuel PIM TBM 960, pages 2.9.9 et 2.9.10, redessinees d'apres leurs cotes sur la page. Cadran du manometre : graduation 0 a 2000 psi du manuel, dessin estime.
TAILLES : largeur, hauteur en pouces ; pieces_fus_karman.py les lit aussi."""
import math, os

PPP, E = 300, 4                                      # finesse des images, surechantillonnage
TAILLES = dict(karman_oxy_abaque=(4.40, 2.316), karman_oxy_service=(2.33, .78), karman_oxy_cadran=(1.54, 1.54))


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = PPP * E; POL = r"C:\Windows\Fonts"; noir, blanc, gris = (18, 18, 20, 255), (236, 236, 232, 255), (120, 122, 124, 255); A, B, N = "arial.ttf", "arialbd.ttf", "arialn.ttf"
    if not os.path.exists(os.path.join(POL, N)): N = A

    def police(nom, pouces):
        """police dont les capitales ont la hauteur demandee."""
        f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * q * 1000 / (b[3] - b[1]))))

    class Toile:
        """image transparente ; origine au centre, y vers le haut, en pouces."""
        def __init__(s, nom): s.nom = nom; s.l, s.h = TAILLES[nom]; s.im = Image.new("RGBA", (round(s.l * q), round(s.h * q)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
        def p(s, x, y): return ((x + s.l / 2) * q, (s.h / 2 - y) * q)
        def cadre(s, x0, y0, x1, y1, r, coul=None, ep=0.0, fond=None): s.d.rounded_rectangle((*s.p(x0, y1), *s.p(x1, y0)), r * q, outline=coul, width=max(1, round(ep * q)) if coul else 0, fill=fond)
        def trait(s, a, b, ep, coul=noir): s.d.line([s.p(*a), s.p(*b)], fill=coul, width=max(1, round(ep * q)))
        def rond(s, x, y, r, coul, ep=None): b = (*s.p(x - r, y + r), *s.p(x + r, y - r)); s.d.ellipse(b, fill=None if ep else coul, outline=coul if ep else None, width=max(1, round((ep or 0) * q)))
        def texte(s, x, y, t, f, coul=noir, ancre="m", largeur=None, angle=0):
            """y au milieu de la hauteur des capitales ; largeur : longueur imposee, en jouant sur l'espace entre lettres ; angle : 90 = lu de bas en haut."""
            H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; W = [f.getlength(c) for c in t]; ch = (largeur * q - sum(W)) / (len(t) - 1) if largeur else 0.0; l = sum(W) + ch * (len(t) - 1)
            im = Image.new("RGBA", (int(l + 2 * hc), int(3 * hc)), (*coul[:3], 0)); d = ImageDraw.Draw(im); X = float(hc)
            for c, w in zip(t, W): d.text((X, 2 * hc), c, font=f, fill=coul, anchor="ls"); X += w + ch
            if angle: im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
            cx, cy = s.p(x, y); g = {"l": .5, "m": 0, "r": -.5}[ancre] * l; r = math.radians(angle); cx += g * math.cos(r); cy -= g * math.sin(r); s.im.alpha_composite(im, (max(0, round(cx - im.width / 2)), max(0, round(cy - im.height / 2))))
        def garde(s): s.im.resize((round(s.l * PPP), round(s.h * PPP)), Image.LANCZOS).save(os.path.join(dossier, s.nom + ".png"))

    # ---- plaque 28 : pression de charge selon la temperature de la bouteille, face interieure de la porte
    t = Toile("karman_oxy_abaque"); k = 4.40 / 646; X = lambda u: (u - 469) * k; Y = lambda v: (921 - v) * k      # u, v : points de la page du manuel
    t.cadre(-2.20, -1.158, 2.20, 1.158, .085, fond=blanc); t.cadre(-2.195, -1.153, 2.195, 1.153, .08, coul=gris, ep=.006); t.cadre(X(152), Y(1085), X(787), Y(756), .05, coul=noir, ep=.014)
    gx = [243 + 453 * i / 11 for i in range(12)]; gy = [785 + 247 * i / 21 for i in range(22)]; f = police(A, .058)
    for i, u in enumerate(gx):
        t.trait((X(u), Y(785)), (X(u), Y(1032)), .006); t.texte(X(u), Y(1045 if i in (0, 11) else 1039.5), str(1150 + 100 * i), f)
    C = ("60", "54,4", "48,9", "43,3", "37,8", "32,2", "26,7", "21,1", "15,6", "10", "4,4", "-1,1", "-6,7", "-12,2", "-17,8", "-23,3", "-28,9", "-34,4", "-40", "-45,6", "-51,1", "-56,7")
    for i, v in enumerate(gy):
        t.trait((X(243), Y(v)), (X(696), Y(v)), .006); n = 140 - 10 * i; t.texte(X(239.5), Y(v), ("- %d" % -n) if n < 0 else str(n), f, ancre="r"); c = C[i]; t.texte(X(707), Y(v), c.lstrip("-"), f, ancre="l")
        if c[0] == "-": t.texte(X(700), Y(v), "-", f, ancre="l")
    t.trait((X(254), Y(1032)), (X(669), Y(785)), .012); t.rond(X(531), Y(868), 6.2 * k, noir, .007); g = police(N, .105)
    t.texte(X(201), Y(790), "\u00b0F", g); t.texte(X(741), Y(788), "\u00b0C", g); t.texte(X(467), Y(1069), "CHARGE PRESSURE (PSI G)", g, largeur=253 * k)
    for u in (171, 768): t.texte(X(u), Y(936), "CYLINDER GAS TEMPERATURE", g, largeur=278 * k, angle=90)
    t.garde()

    # ---- plaque 29 : dehors, au-dessus de la serrure
    t = Toile("karman_oxy_service"); t.cadre(-1.165, -.39, 1.165, .39, .10, fond=blanc); t.cadre(-1.16, -.385, 1.16, .385, .095, coul=gris, ep=.006); t.cadre(-1.115, -.34, 1.115, .34, .065, coul=noir, ep=.018); f = police(B, .116)
    t.texte(0, .135, "OXYGEN SERVICE POINT", f, largeur=1.95); t.texte(0, -.135, "USE NO LUBRICANTS", f, largeur=1.66); t.garde()

    # ---- cadran du manometre : 0 a 2000 psi sur 270 degres, aiguille sur la charge nominale de 1850 psi
    t = Toile("karman_oxy_cadran"); r = .765; t.rond(0, 0, r, blanc); an = lambda p: math.radians(225 - 270 * p / 2000); pt = lambda p, d: (d * math.cos(an(p)), d * math.sin(an(p))); f = police(B, .088)
    for p in range(0, 2001, 50):
        g = p % 500 == 0; m = p % 100 == 0; t.trait(pt(p, .70), pt(p, .55 if g else .60 if m else .64), .020 if g else .011)
        if g: x, y = pt(p, .385 if p in (500, 1500) else .43); t.texte(x, y, str(p), f)
    for p in range(1700, 2000, 4): t.trait(pt(p, .728), pt(p + 4, .728), .034, (38, 128, 62, 255))
    t.texte(0, .20, "OXYGEN", police(B, .070)); t.texte(0, -.22, "PSI", police(B, .085)); t.texte(0, -.50, "USE NO OIL", police(A, .050)); a = an(1850); u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); s_ = lambda d, e: t.p(d * u[0] + e * n[0], d * u[1] + e * n[1])
    t.d.polygon([s_(.60, 0), s_(0, .030), s_(-.17, .022), s_(-.17, -.022), s_(0, -.030)], fill=noir); t.rond(0, 0, .065, noir); t.rond(0, 0, .022, gris); t.garde()
