# -*- coding: utf-8 -*-
"""Plaques, etiquettes et voyants du moteur et du capot.
Table DECORS : lue par construire_moteur.py, qui plaque chaque decor sur la piece porteuse.
python decors.py <dossier de travail> : dessine les images (pillow).

Contenus releves : placards du manuel PIM TBM 960 (sections 2.9 et 8.7), etiquette de l'alternateur et voyant d'huile de la video.
Les numeros de serie restent vides."""
import os, sys, math

PPP = 150                                            # pixels par pouce des dessins
A_S, A_E = -3.85, -3.66
s_ = lambda x, y, s: (x, y, A_S - s)
e_ = lambda x, y, e: (x, y, A_E - e)

# nom, piece porteuse, point vise, normale sortante, sens de lecture, largeur, hauteur, forme, rugosite, metal, plat (plaque rigide), densite
DECORS = [
    dict(nom="ecusson_pwc", sur="CARTER_REDUCTEUR", o=e_(.06, -5.28, 3.9), n=(0, 0, 1), x=(1, 0, 0), l=1.86, h=1.86, forme="disque", rug=.30, met=.0),
    dict(nom="plaque_pcu", sur="REGULATEUR_HELICE", o=e_(-1.05, 7.78, 2.80), n=(0, .476, .879), x=(1, 0, 0), l=1.50, h=1.04, rug=.36, met=.6, plat="mediane"),
    dict(nom="voyant_huile", sur="VOYANT_HUILE", o=e_(7.815, 4.454, 51.89), n=(.866, .5, 0), x=(0, 0, -1), l=.26, h=4.40, rug=.14, met=.0),
    dict(nom="plaque_moteur", sur="RESERVOIR_HUILE", o=e_(7.30, -4.74, 51.90), n=(.8387, -.5446, 0), x=(0, 0, -1), l=1.90, h=1.25, rug=.34, met=.8),
    dict(nom="etiquette_alternateur", sur="ALTERNATEUR_SECOURS", o=s_(13.35 + 2.66 * .966, 5.0 + 2.66 * .259, 55.02), n=(.966, .259, 0), x=(.259, -.966, 0), l=1.55, h=.74, rug=.38, met=.2),
    dict(nom="etiquette_compresseur", sur="COMPRESSEUR_CLIM", o=s_(7.2 + 2.3 * .537, 10.15 + 2.3 * .843, 57.4), n=(.537, .843, 0), x=(0, 0, -1), l=2.0, h=.80, rug=.30, met=.0, plat="haut"),
    dict(nom="placard_huiles", sur="PORTE_G_INT", o=None, s=45.5, u=7.6, l=3.3, h=2.1, rug=.40, met=.0),
    dict(nom="placard_capacite", sur="PORTE_G_INT", o=None, s=55.3, u=7.9, l=2.3, h=2.9, forme="goutte", rug=.40, met=.0),
    dict(nom="plaque_demarreur", sur="DEMARREUR_GENERATEUR", o=e_(4.4 + .98 * 3.0, 2.1 - .2 * 3.0, 66.4), n=(.98, -.2, 0), x=(0, 0, -1), l=1.80, h=1.10, rug=.36, met=.7),
    dict(nom="plaque_eec", sur="CALCULATEUR_EEC", o=e_(0, -5.7, 81.1), n=(0, 0, -1), x=(-1, 0, 0), l=2.5, h=1.9, rug=.36, met=.6),
    dict(nom="placard_allumage", sur="BOITIER_ALLUMAGE", o=e_(10.2, -5.3, 78.2), n=(0, 1, 0), x=(-1, 0, 0), l=2.6, h=1.6, rug=.40, met=.0),
    dict(nom="plaque_vanne", sur="VANNE_CLOISON", o=s_(17.3 + .64 * .882, 6.60, 67.95 - .64 * .471), n=(.882, 0, .471), x=(.471, 0, -.882), l=1.10, h=.90, rug=.34, met=.0, plat="haut"),
    dict(nom="placard_externe", sur="CAPOT_INF", o=None, s=65.45, u=None, y=-16.95, l=4.25, h=1.40, rug=.30, met=.0),
]


# ================================================================== dessins
def dessine(sortie):
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    POL = r"C:\Windows\Fonts"; E = 3
    os.makedirs(sortie, exist_ok=True)

    def f(nom, pouces):
        return ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * PPP * E)))
    A, B, N = "arial.ttf", "arialbd.ttf", "ARIALN.TTF"
    N = N if os.path.exists(os.path.join(POL, N)) else A

    def toile(d, fond):
        return Image.new("RGBA", (round(d["l"] * PPP * E), round(d["h"] * PPP * E)), fond)

    def ecrit(dr, x, y, t, po, coul, ancre="mm"):
        dr.text((x * PPP * E, y * PPP * E), t, font=po, fill=coul, anchor=ancre)

    def cadre(dr, d, coul, m=.04, r=.08, ep=.018, fond=None):
        q = PPP * E; dr.rounded_rectangle((m * q, m * q, (d["l"] - m) * q, (d["h"] - m) * q), r * q, outline=coul, width=max(1, round(ep * q)), fill=fond)

    def arc(im, txt, police, coul, cx, cy, R, centre, bas=False, esp=1.0):
        """Texte le long d'un cercle ; centre : angle du milieu, en degres trigonometriques."""
        q = PPP * E; L = [police.getlength(c) * esp for c in txt]; tot = sum(L); a = math.radians(centre) + (tot / 2 / (R * q)) * (-1 if bas else 1)
        for c, w in zip(txt, L):
            da = w / (R * q); m = a + (da / 2 if bas else -da / 2); a = a + da if bas else a - da
            if c == " ":
                continue
            t = Image.new("RGBA", (round(.6 * q), round(.6 * q)), coul[:3] + (0,)); ImageDraw.Draw(t).text((.3 * q, .3 * q), c, font=police, fill=coul, anchor="mm")
            t = t.rotate(math.degrees(m) - 90 + (180 if bas else 0), Image.BICUBIC); im.alpha_composite(t, (round((cx + R * math.cos(m)) * q - t.width / 2), round((cy - R * math.sin(m)) * q - t.height / 2)))

    noir, blanc = (24, 24, 26, 255), (240, 240, 236, 255)

    def ecusson_pwc(d):
        """Ecusson rond du motoriste, d'apres la vue officielle de face (f_bas) : disque gris de la fonderie, couronne noire a lettres dorees, ciel bleu, aigle brun de profil, ailes ouvertes qui debordent de la couronne."""
        gris, noir_, ciel, or_ = (125, 124, 122, 255), (40, 36, 31, 255), (51, 154, 220, 255), (196, 162, 104, 255); im = toile(d, gris); dr = ImageDraw.Draw(im); q = PPP * E; c = d["l"] / 2
        for r, k in ((.655, or_), (.640, noir_), (.470, or_), (.456, ciel)):
            dr.ellipse(((c - r) * q, (c - r) * q, (c + r) * q, (c + r) * q), fill=k)
        arc(im, "PRATT & WHITNEY", f("timesbd.ttf", .116), or_, c, c, .553, 86, esp=.84); arc(im, "DEPENDABLE ENGINES", f("timesbd.ttf", .106), or_, c, c, .553, 268, bas=True, esp=.89)
        dr = ImageDraw.Draw(im); P = lambda L: [((c + x) * q, (c - y) * q) for x, y in L]; brun, sombre, bout, bl = (100, 48, 42, 255), (60, 42, 38, 255), (198, 160, 98, 255), (246, 246, 243, 255)
        G = [(-.80, .39), (-.62, .355), (-.34, .355), (-.20, .345), (-.085, .31), (-.02, .25), (.034, .19), (.11, .08), (.20, -.03), (.10, -.12), (-.13, -.10), (-.23, -.03), (-.33, .02), (-.44, .09), (-.55, .125), (-.694, .13), (-.60, .175), (-.77, .20), (-.64, .232), (-.80, .27), (-.66, .288), (-.82, .335), (-.66, .335)]
        D_ = [(.08, .06), (.16, .13), (.24, .165), (.34, .205), (.44, .25), (.53, .285), (.70, .345), (.585, .265), (.715, .275), (.58, .222), (.68, .205), (.555, .160), (.615, .125), (.50, .055), (.39, -.02), (.29, -.09), (.12, -.10)]
        for L in (G, D_):
            dr.polygon(P(L), fill=brun); dr.line(P(L + L[:1]), fill=bout, width=round(.007 * q))
        dr.polygon(P([(-.50, .30), (-.20, .30), (-.05, .22), (.05, .10), (.14, .02), (.10, -.10), (-.10, -.08), (-.22, .02), (-.36, .09)]), fill=sombre); dr.polygon(P([(.17, .09), (.36, .165), (.46, .20), (.42, .08), (.28, -.02), (.16, -.04)]), fill=(128, 44, 38, 255))
        for k in range(9):                                                                               # plumes
            t = k / 8; dr.line(P([(-.16 - .36 * t, .27 + .04 * t), (-.20 - .44 * t, .02 + .13 * t)]), fill=brun if t < .5 else sombre, width=round(.010 * q)); dr.line(P([(.17 + .34 * t, .07 + .15 * t), (.26 + .28 * t, -.06 + .16 * t)]), fill=sombre, width=round(.009 * q))
        dr.polygon(P([(-.13, -.075), (-.27, -.055), (-.42, -.09), (-.466, -.155), (-.43, -.215), (-.30, -.245), (-.15, -.225)]), fill=bl)                        # queue
        dr.polygon(P([(-.17, -.10), (.02, -.09), (.20, -.045), (.30, -.10), (.345, -.18), (.32, -.255), (.18, -.27), (-.04, -.27), (-.18, -.235)]), fill=sombre); dr.polygon(P([(-.18, -.16), (.02, -.18), (.30, -.20), (.31, -.255), (.18, -.268), (-.04, -.268), (-.18, -.235)]), fill=brun)
        dr.polygon(P([(-.24, -.16), (-.15, -.15), (-.14, -.24), (-.21, -.25)]), fill=(206, 140, 74, 255))                                                          # serres
        dr.polygon(P([(.265, -.115), (.32, -.082), (.385, -.092), (.45, -.135), (.47, -.19), (.44, -.235), (.36, -.245), (.30, -.225)]), fill=bl); dr.polygon(P([(.445, -.140), (.50, -.185), (.535, -.275), (.485, -.243), (.43, -.236)]), fill=(240, 186, 84, 255))
        dr.ellipse(((c + .405) * q, (c + .148) * q, (c + .425) * q, (c + .168) * q), fill=(20, 18, 16, 255)); return im

    def champs(d, titre, sous, lignes, fond=(196, 197, 195, 255), haut=.17, enc=noir, trous=True):
        """Plaque constructeur : titre, sous-titre, champs a remplir."""
        im = toile(d, fond); dr = ImageDraw.Draw(im); q = PPP * E; cadre(dr, d, enc, .035, .06, .014); y = haut * .95
        ht = haut * .72; ht *= min(1.0, (d["l"] - .30) * q / f(B, ht).getlength(titre)); ecrit(dr, d["l"] / 2, y, titre, f(B, ht), enc); y += haut * .80
        if sous:
            ecrit(dr, d["l"] / 2, y, sous, f(A, haut * .46), enc); y += haut * .45
        n = len(lignes); pas = (d["h"] - .06 - y) / n; larg = max(f(A, pas * .46).getlength(a) for a, _ in lignes) / q
        for a, b in lignes:
            y0 = y + pas / 2; ecrit(dr, .11, y0, a, f(A, pas * .46), enc, "lm"); x0 = .17 + larg
            dr.rectangle((x0 * q, (y0 - pas * .39) * q, (d["l"] - .10) * q, (y0 + pas * .39) * q), outline=enc, width=max(1, round(.008 * q))); ecrit(dr, x0 + .05, y0, b, f(B, pas * .50), enc, "lm"); y += pas
        if trous:
            for x in (.075, d["l"] - .075):
                for yy in (.075, d["h"] - .075):
                    dr.ellipse(((x - .032) * q, (yy - .032) * q, (x + .032) * q, (yy + .032) * q), fill=(120, 120, 118, 255), outline=(70, 70, 70, 255))
        return im

    def voyant_huile(d):
        """Fente vitree du voyant de niveau d'huile, noire sur la video. Le rouge, le vert et les vis sont en relief (pieces_moteur.voyant)."""
        im = toile(d, (24, 24, 22, 255)); dr = ImageDraw.Draw(im); q = PPP * E; l, h = d["l"], d["h"]
        for x, k in ((.018, 74), (.205, 52)):                                                            # deux aretes de la glace
            dr.rectangle((x * q, .05 * q, (x + .014) * q, (h - .05) * q), fill=(k, k, k - 2, 255))
        return im

    def etiquette_alternateur(d):
        im = toile(d, (226, 227, 224, 255)); dr = ImageDraw.Draw(im); q = PPP * E; cadre(dr, d, (150, 150, 148, 255), .02, .10, .010)
        ecrit(dr, d["l"] * .46, .17, "Plane", f("arialbi.ttf", .19), noir, "rm"); ecrit(dr, d["l"] * .49, .17, "POWER", f("arialbi.ttf", .19), (200, 28, 34, 255), "lm")
        for i, a in enumerate(("MODEL NO.", "SERIAL NO.", "CUST. NO.")):
            y = .43 + .235 * i; ecrit(dr, .10, y, a, f(B, .092), noir, "lm"); dr.rectangle((.70 * q, (y - .095) * q, (d["l"] - .09) * q, (y + .095) * q), outline=noir, width=round(.010 * q))
        ecrit(dr, d["l"] / 2, 1.16, "HARTZELL ENGINE TECHNOLOGIES", f(B, .080), noir); ecrit(dr, d["l"] / 2, 1.29, "MONTGOMERY, AL  U.S.A.", f(A, .072), noir); return im

    def etiquette_compresseur(d):
        im = toile(d, (236, 237, 234, 255)); dr = ImageDraw.Draw(im); q = PPP * E; dr.rectangle((0, .55 * q, d["l"] * q, d["h"] * q), fill=(28, 96, 160, 255))
        ecrit(dr, d["l"] / 2, .27, "enviro", f("arialbi.ttf", .36), (28, 96, 160, 255)); ecrit(dr, d["l"] / 2, .675, "AIR CONDITIONING COMPRESSOR", f(B, .092), blanc); return im

    def placard_huiles(d):
        """Types d'huile recommandes, tableau 8.7.1 du manuel."""
        im = toile(d, blanc); dr = ImageDraw.Draw(im); q = PPP * E; cadre(dr, d, noir, .05, .12, .018); ecrit(dr, d["l"] / 2, .30, "OILS", f(B, .33), noir)
        c = (.12, 1.08, 2.18, d["l"] - .12); y = (.56, .92, 1.28, 1.64)
        for a in y:
            dr.line((c[0] * q, a * q, c[-1] * q, a * q), fill=noir, width=round(.010 * q))
        for a in c:
            dr.line((a * q, y[0] * q, a * q, y[-1] * q), fill=noir, width=round(.010 * q))
        for j, L in enumerate((("VISCOSITY", "SPECIFICATION", "NATO CODE"), ("5 cSt", "MIL-PRF-23699", "O-156  STD"), ("5 cSt", "MIL-PRF-23699", "O-154  HTS"))):
            for i, t in enumerate(L):
                ecrit(dr, (c[i] + c[i + 1]) / 2, (y[j] + y[j + 1]) / 2, t, f(B if j == 0 else A, .118 if j == 0 else .135), noir)
        ecrit(dr, d["l"] / 2, 1.83, "SEE PILOT'S OPERATING HANDBOOK", f(A, .115), noir); return im

    def placard_capacite(d):
        """Pastille officielle « OIL system capacity 12 l. 12.7 qt », en goutte comme sur la video."""
        im = toile(d, blanc); dr = ImageDraw.Draw(im); q = PPP * E; c = d["l"] / 2
        for m, coul in ((.035, noir), (.060, blanc)):                                                # contour puis fond : cercle et ses deux tangentes
            r = c - m; b = d["h"] - m * 1.45 - c; a = math.acos(r / b); P = [(c, c + b)] + [(c + r * math.sin(u), c + r * math.cos(u)) for u in [a + (2 * math.pi - 2 * a) * k / 180 for k in range(181)]]
            dr.polygon([(x * q, y * q) for x, y in P], fill=coul)
        for i, (t, p) in enumerate((("OIL system", .25), ("capacity", .25), ("12 l.", .29), ("12.7 qt", .29))):
            ecrit(dr, c, .52 + .335 * i, t, f(B, p), noir)
        dr.polygon([((c - .13) * q, 2.12 * q), ((c + .13) * q, 2.12 * q), (c * q, 2.50 * q)], fill=noir); return im

    def plaque_eec(d):
        return champs(d, "ENGINE ELECTRONIC CONTROL", "EPECS - DUAL CHANNEL", (("ENGINE", "PT6E-66XT"), ("PART NO.", ""), ("SERIAL NO.", ""), ("SOFTWARE", "")), haut=.24)

    def placard_allumage(d):
        im = toile(d, (236, 196, 32, 255)); dr = ImageDraw.Draw(im); q = PPP * E; cadre(dr, d, noir, .05, .08, .024); dr.rectangle((.05 * q, .05 * q, (d["l"] - .05) * q, .50 * q), fill=noir)
        ecrit(dr, d["l"] / 2, .28, "DANGER", f(B, .34), (236, 196, 32, 255)); ecrit(dr, d["l"] / 2, .74, "HIGH VOLTAGE", f(B, .25), noir); ecrit(dr, d["l"] / 2, 1.08, "IGNITION EXCITER", f(B, .19), noir); ecrit(dr, d["l"] / 2, 1.36, "28 V DC", f(A, .16), noir); return im

    def placard_externe(d):
        """Placard officiel de la prise de parc (manuel, section 2.9, n° 17)."""
        im = toile(d, blanc); dr = ImageDraw.Draw(im); cadre(dr, d, noir, .05, .16, .020)
        for i, t in enumerate(("EXTERNAL  POWER", "28  VOLTS  D.C.  NOMINAL", "800  AMPS", "STARTING  CAPACITY  MIN", "DO  NOT  EXCEED  1000  AMPS")):
            ecrit(dr, d["l"] / 2, .27 + .305 * i, t, f(A, .215), noir)
        return im

    def plaque_vanne(d):
        creme = (214, 206, 178, 255); im = toile(d, (22, 20, 22, 255)); dr = ImageDraw.Draw(im); q = PPP * E; cadre(dr, d, creme, .025, .10, .030)
        ecrit(dr, .60, .17, "VALVE ASSY", f(B, .105), creme); ecrit(dr, .60, .285, "MFR'S PART NO.", f(B, .085), creme); dr.rectangle((.06 * q, .355 * q, (d["l"] - .06) * q, .475 * q), fill=creme)
        dr.rectangle((.30 * q, .39 * q, .86 * q, .44 * q), fill=(120, 112, 92, 255)); ecrit(dr, .62, .68, "Goodrich", f("georgiab.ttf", .15), creme); return im

    V = dict(ecusson_pwc=ecusson_pwc, voyant_huile=voyant_huile, etiquette_alternateur=etiquette_alternateur, etiquette_compresseur=etiquette_compresseur, placard_huiles=placard_huiles, placard_capacite=placard_capacite, plaque_eec=plaque_eec,
             placard_allumage=placard_allumage, placard_externe=placard_externe,
             plaque_pcu=lambda d: champs(d, "PROPELLER CONTROL UNIT", "PT6E-66XT", (("PART NO.", ""), ("SERIAL NO.", "")), haut=.17),
             plaque_moteur=lambda d: champs(d, "PRATT & WHITNEY CANADA", "LONGUEUIL, QUEBEC", (("MODEL", "PT6E-66XT"), ("TYPE CERT.", "EASA IM.E.008"), ("SHP", "895"), ("SERIAL NO.", "")), haut=.16),
             plaque_demarreur=lambda d: champs(d, "STARTER GENERATOR", "28 V DC", (("MODEL NO.", ""), ("SERIAL NO.", "")), haut=.18),
             plaque_vanne=plaque_vanne)
    ims = {}
    for d in DECORS:
        im = V[d["nom"]](d).resize((round(d["l"] * PPP), round(d["h"] * PPP)), Image.LANCZOS).convert("RGB"); im.save(os.path.join(sortie, d["nom"] + ".png")); ims[d["nom"]] = im
    # planche de controle
    w = 1500; x = y = 12; ht = 0; pl = Image.new("RGB", (w, 2400), (90, 92, 96))
    for n, im in ims.items():
        if x + im.width + 12 > w:
            x = 12; y += ht + 12; ht = 0
        pl.paste(im, (x, y)); x += im.width + 12; ht = max(ht, im.height)
    pl.crop((0, 0, w, y + ht + 12)).save(os.path.join(sortie, "_planche.png")); print("decors :", len(ims))


if __name__ == "__main__":
    sys.dont_write_bytecode = True; dessine(os.path.join(sys.argv[1], "decors"))
