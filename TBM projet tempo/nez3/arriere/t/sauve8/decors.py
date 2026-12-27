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
    dict(nom="voyant_huile", sur="VOYANT_HUILE", o=e_(8.05, 3.84, 55.45), n=(.9026, .4305, 0), x=(0, 0, -1), l=.62, h=4.30, rug=.14, met=.0),
    dict(nom="plaque_moteur", sur="RESERVOIR_HUILE", o=e_(7.30, -4.74, 55.75), n=(.8387, -.5446, 0), x=(0, 0, -1), l=1.90, h=1.25, rug=.34, met=.8),
    dict(nom="etiquette_alternateur", sur="ALTERNATEUR_SECOURS", o=s_(12.84 + 2.66 * .7218, 5.37 - 2.66 * .6921, 54.53), n=(.7218, -.6921, 0), x=(-.6921, -.7218, 0), l=2.23, h=1.04, rug=.32, met=.35),
    dict(nom="etiquette_compresseur", sur="COMPRESSEUR_CLIM", o=s_(7.2 + 2.55 * .242, 10.15 + 2.55 * .970, 56.57), n=(.242, .970, 0), x=(-.970, .242, 0), l=1.28, h=1.05, rug=.30, met=.25),
    dict(nom="placard_huiles", sur="PORTE_G_INT", o=None, s=46.3, u=6.7, l=3.7, h=2.35, rug=.40, met=.0),
    dict(nom="placard_capacite", sur="PORTE_G_INT", o=None, s=57.7, u=6.8, l=1.5, h=2.45, forme="goutte", rug=.40, met=.0),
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
        """Ecusson rond du motoriste : couronne de texte et aigle stylise."""
        im = toile(d, (22, 58, 120, 255)); dr = ImageDraw.Draw(im); q = PPP * E; c = d["l"] / 2; arg = (214, 218, 222, 255)
        for r, k in ((c - .015, arg), (c - .055, (22, 58, 120, 255)), (.60, arg), (.565, (226, 229, 232, 255))):
            dr.ellipse(((c - r) * q, (c - r) * q, (c + r) * q, (c + r) * q), fill=k)
        arc(im, "PRATT & WHITNEY", f(B, .165), arg, c, c, .735, 90); arc(im, "DEPENDABLE ENGINES", f(B, .125), arg, c, c, .745, 270, bas=True)
        # aigle : ailes, corps, tete, queue
        bl = (24, 52, 108, 255); rg = (186, 34, 42, 255); P = lambda L: [((c + x) * q, (c - y) * q) for x, y in L]
        for m in (1, -1):
            dr.polygon(P([(m * .05, .16), (m * .20, .30), (m * .40, .36), (m * .50, .25), (m * .47, .08), (m * .42, -.06), (m * .36, -.02), (m * .32, -.16), (m * .26, -.10), (m * .21, -.24), (m * .15, -.14), (m * .06, -.10)]), fill=bl)
            for k in range(4):
                x = .17 + .075 * k; dr.line(P([(m * (x - .03), .20 + .02 * k), (m * x, -.10 + .05 * k)]), fill=(226, 229, 232, 255), width=round(.012 * q))
        dr.polygon(P([(-.085, .20), (.085, .20), (.10, -.05), (.05, -.27), (-.05, -.27), (-.10, -.05)]), fill=bl); dr.polygon(P([(-.05, -.25), (.05, -.25), (.13, -.44), (0, -.39), (-.13, -.44)]), fill=bl)
        dr.ellipse(((c - .085) * q, (c - .37) * q, (c + .085) * q, (c - .20) * q), fill=(236, 238, 240, 255), outline=bl, width=round(.014 * q)); dr.polygon(P([(.06, .31), (.17, .27), (.07, .235)]), fill=(214, 160, 40, 255))
        dr.polygon(P([(-.07, .10), (.07, .10), (.07, -.04), (0, -.12), (-.07, -.04)]), fill=rg); return im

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
        """Voyant du niveau d'huile : tube de verre entre deux reperes, zone verte et zones rouges."""
        im = toile(d, (150, 151, 150, 255)); dr = ImageDraw.Draw(im); q = PPP * E; l, h = d["l"], d["h"]
        for a, b, c in ((0, .13, (178, 26, 30)), (.13, .24, (206, 150, 30)), (.24, .80, (24, 138, 58)), (.80, 1, (178, 26, 30))):
            dr.rectangle((0, h * (1 - b) * q, l * q, h * (1 - a) * q), fill=c + (255,))
        x0, x1 = l / 2 - .115, l / 2 + .115; dr.rectangle((x0 * q, .04 * q, x1 * q, (h - .04) * q), fill=(26, 28, 28, 255))
        niv = .60
        for k in range(120):
            t = k / 119; y = h * (1 - niv) + t * h * niv; v = 1 - .35 * t; dr.rectangle((x0 * q + 6, y * q, x1 * q - 6, (y + h * niv / 119 + .01) * q), fill=(int(150 * v), int(88 * v), int(22 * v), 255))
        dr.rectangle((x0 * q + 6, h * (1 - niv) * q - 5, x1 * q - 6, h * (1 - niv) * q + 4), fill=(214, 160, 70, 255)); dr.rectangle((x0 * q + 14, .1 * q, x0 * q + 24, (h - .1) * q), fill=(190, 196, 196, 255))
        for k in range(1, 12):
            y = h * k / 12; dr.line((x1 * q, y * q, (x1 + (.13 if k % 2 == 0 else .08)) * q, y * q), fill=(240, 240, 236, 255), width=round(.016 * q))
        return im

    def etiquette_alternateur(d):
        """Plaque argentee a coins ronds [F] (vues 877 et 892) : logo, trois champs vides, nom du constructeur. Dessinee a plat sur 2.30 po, puis resserree vers les bords : elle fait 49 degres du carter de R 2.66 ; la vraie descend un peu plus bas, sous un tirant."""
        L, R = 2.30, 2.66; im = toile(dict(d, l=L), (150, 153, 152, 255)); dr = ImageDraw.Draw(im); q = PPP * E; dr.rounded_rectangle((.012 * q, .012 * q, (L - .012) * q, (d["h"] - .012) * q), .13 * q, fill=(208, 211, 209, 255))
        ecrit(dr, .24, .31, "Power", f("ariblk.ttf" if os.path.exists(os.path.join(POL, "ariblk.ttf")) else B, .30), noir, "lm"); dr.text((.30 * q, .155 * q), "Plane", font=f("arialbi.ttf", .24), fill=(208, 211, 209, 255), stroke_width=round(.014 * q), stroke_fill=noir, anchor="lm")
        for i, a in enumerate(("MODEL NO.", "SERIAL NO.", "CUST. NO.")):
            y = .53 + .155 * i; dr.rectangle((.05 * q, (y - .062) * q, (L - .09) * q, (y + .062) * q), outline=noir, width=round(.011 * q)); ecrit(dr, .085, y, a, f(B, .116), noir, "lm"); dr.line((.80 * q, (y - .062) * q, .80 * q, (y + .062) * q), fill=noir, width=round(.011 * q))
        ecrit(dr, .27, .966, "HARTZELL ENGINE TECHNOLOGIES", f("times.ttf" if os.path.exists(os.path.join(POL, "times.ttf")) else A, .107), noir, "lm")
        w = round(d["l"] * q); x = (np.arange(w) + .5) / w * d["l"] - d["l"] / 2; k = np.clip(np.round((R * np.arcsin(x / R) / L + .5) * im.width - .5), 0, im.width - 1).astype(int); return Image.fromarray(np.asarray(im)[:, k])

    def etiquette_compresseur(d):
        """Plaque argentee du compresseur [F] (vue 880) : logo noir, trois lignes lisibles sur la photo, numero de piece laisse vide."""
        im = toile(d, (196, 208, 210, 255)); dr = ImageDraw.Draw(im); q = PPP * E
        for i in range(3):
            dr.rectangle(((.10 + .33 * i) * q, .045 * q, (.26 + .33 * i) * q, .075 * q), fill=(70, 74, 76, 255))
        ecrit(dr, .57, .30, "enviro", f(B, .325), noir); dr.polygon([(x * q, y * q) for x, y in ((.55, .155), (.70, .085), (.665, .135), (.78, .10), (.72, .165), (.63, .175))], fill=noir); ecrit(dr, .56, .475, "SYSTEMS INCORPORATED", f(A, .060), noir)
        for i, a in enumerate(("Name: COMPRESSOR ASSEMBLY", "Cust. P/N: N/A", "FAA-PMA P/N")):
            ecrit(dr, .07, .62 + .135 * i, a, f(A, .070), noir, "lm")
        return im

    def placard_huiles(d):
        """Liste des huiles, huit cases [F] (vue 877) : seul le titre se lit sur la photo ; les noms, d'huiles courantes de 5 cSt, sont estimes [E]."""
        im = toile(d, (236, 233, 222, 255)); dr = ImageDraw.Draw(im); q = PPP * E; l, h = d["l"], d["h"]; dr.rounded_rectangle((.075 * q, .075 * q, (l - .075) * q, (h - .075) * q), .09 * q, outline=(60, 58, 54, 255), width=round(.014 * q)); dr.rounded_rectangle((.125 * q, .125 * q, (l - .125) * q, (h - .125) * q), .06 * q, outline=(60, 58, 54, 255), width=round(.008 * q))
        ecrit(dr, l / 2, .31, "OILS", f(A, .30), noir); dr.line((.125 * q, .50 * q, (l - .125) * q, .50 * q), fill=(60, 58, 54, 255), width=round(.010 * q))
        for i, a in enumerate(("CASTROL 5000", "AEROSHELL / ROYCO TURBINE OIL 500", "MOBIL JET OIL II", "MOBIL JET OIL 254", "AEROSHELL TURBINE OIL 560", "ROYCO TURBINE OIL 560", "TURBONYCOIL 600", "BP TURBO OIL 2380")):
            y = .635 + .205 * i; dr.rectangle((.24 * q, (y - .055) * q, .35 * q, (y + .055) * q), outline=noir, width=round(.010 * q), fill=noir if i == 0 else None); ecrit(dr, .45, y, a, f(A, .135), noir, "lm")
        return im

    def placard_capacite(d):
        """Pastille officielle « OIL system capacity 12 l. 12.7 qt », en goutte comme sur la video."""
        im = toile(d, blanc); dr = ImageDraw.Draw(im); q = PPP * E; c = d["l"] / 2
        for m, coul in ((.035, noir), (.060, blanc)):                                                # contour puis fond : cercle et ses deux tangentes
            r = c - m; b = d["h"] - m * 1.45 - c; a = math.acos(r / b); P = [(c, c + b)] + [(c + r * math.sin(u), c + r * math.cos(u)) for u in [a + (2 * math.pi - 2 * a) * k / 180 for k in range(181)]]
            dr.polygon([(x * q, y * q) for x, y in P], fill=coul)
        for i, (t, p) in enumerate((("OIL system", .17), ("capacity", .17), ("12 l.", .20), ("12.7 qt", .20))):
            ecrit(dr, c, .37 + .235 * i, t, f(B, p), noir)
        dr.rectangle(((c - .028) * q, 1.27 * q, (c + .028) * q, 1.86 * q), fill=noir); dr.polygon([((c - .105) * q, 1.80 * q), ((c + .105) * q, 1.80 * q), (c * q, 2.16 * q)], fill=noir); return im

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
