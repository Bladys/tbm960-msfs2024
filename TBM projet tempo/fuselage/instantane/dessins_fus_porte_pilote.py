# -*- coding: utf-8 -*-
"""Etiquettes de la porte pilote : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes et dessins : placards 1, 19, 20, 23 et 24 du manuel PIM TBM 960 (section 2.9), redessines et abreges ; places et tailles mesurees sur les photos (voir pieces_fus_porte_pilote.py, qui lit aussi les cotes ci-dessous).
Les deux arcs rouges et blancs sont coupes en morceaux, pour epouser la paroi sans se deformer."""
import os, math

PPP, E, RAD = 300, 4, math.pi / 180
TAILLES = dict(pp_push=(.86, .34), pp_turn_to_open=(.90, 1.84), pp_limites=(9.20, 1.54), pp_hold_pointe=(.50, .27))
# arcs de l'interieur, dans le plan (a, y), angles en degres : 0 vers le nez, 90 vers le haut ; c centre, r rayons, parts morceaux, limite rouge et blanc, fleche : angle de sa base
ARC_PULL = dict(nom="pp_pull_turn", c=(-128.12, 6.56), r=(1.97, 2.62), parts=((102.0, 122.5), (67.7, 102.0), (46.0, 67.7), (24.0, 46.0)), limite=67.7, fleche=102.0, blanc="PULL", rouge="& TURN", a_blanc=(99.8, 70.2), a_rouge=(65.8, 25.8), haut=.295)
ARC_HOLD = dict(nom="pp_hold_to_unlock", c=(-124.80, 6.13), r=(1.05, 1.66), parts=((115.0, 178.0), (50.0, 115.0), (-16.0, 50.0)), limite=115.0, fleche=None, blanc="HOLD", rouge="TO UNLOCK", a_blanc=(170.0, 119.5), a_rouge=(110.5, -8.0), haut=.30)


def cadre_arc(A, i, m=.03):
    """boite du morceau i d'un arc, dans un repere dont Y suit le rayon du milieu : (angle du milieu, demi-largeur, y bas, y haut)"""
    a0, a1 = A["parts"][i]; h = (a1 - a0) / 2 * RAD; r0, r1 = A["r"]; f = A["fleche"]; return (a0 + a1) / 2, r1 * math.sin(h) + m, (.68 * r1 if f and a0 <= f < a1 else r0) * math.cos(h) - m, r1 + m


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont, ImageChops
    os.makedirs(dossier, exist_ok=True); q = PPP * E; POL = r"C:\Windows\Fonts"; rouge, blanc, noir, vide = (201, 24, 31, 255), (240, 240, 236, 255), (18, 18, 20, 255), (0, 0, 0, 0)

    def police(nom, pouces):
        """police dont les capitales ont la hauteur demandee"""
        f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * q * 1000 / (b[3] - b[1]))))

    class Toile:
        def __init__(s, l, h): s.l, s.h = l, h; s.im = Image.new("RGBA", (round(l * q), round(h * q)), vide); s.d = ImageDraw.Draw(s.im)

        def p(s, x, y): return (x + s.l / 2) * q, (s.h / 2 - y) * q

        def poly(s, P, coul): s.d.polygon([s.p(*v) for v in P], fill=coul)

        def lettre(s, x, y, c, f, coul, tourne):
            """capitale centree en (x, y), tournee de 'tourne' degres dans le sens horaire"""
            n = round(f.size * 1.6); g = Image.new("L", (n, n), 0); H = f.getbbox("H", anchor="ls"); ImageDraw.Draw(g).text((n / 2, n / 2 + (H[3] - H[1]) / 2), c, font=f, fill=255, anchor="ms"); g = g.rotate(-tourne, Image.BICUBIC)
            X, Y = s.p(x, y); o = (round(X - n / 2), round(Y - n / 2)); s.im.paste(Image.new("RGBA", g.size, coul), o, g)

        def en_arc(s, t, f, coul, c, r, t0, t1, milieu, sens=1):
            """texte pose sur un arc de centre c (repere de la toile) et de rayon r au milieu des lettres, entre les angles t0 et t1 (sens horaire si t0 > t1) ; milieu : angle du haut de la toile"""
            W = [f.getlength(z) / q for z in t]; L = abs(t0 - t1) * RAD * r; ch = (L - sum(W)) / max(len(t) - 1, 1); d = 0.0; sg = -1 if t0 > t1 else 1
            for z, w in zip(t, W):
                a = t0 + sg * (d + w / 2) / r / RAD; ph = (milieu - a) * RAD; s.lettre(c[0] + r * math.sin(ph), c[1] + r * math.cos(ph), z, f, coul, milieu - a if sg < 0 else milieu - a + 180) if z != " " else None; d += w + ch

        def garde(s, nom): s.im.resize((round(s.l * PPP), round(s.h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))

    # ---- arcs PULL & TURN et HOLD TO UNLOCK : chaque morceau est dessine dans son repere, le reste de l'arc est masque
    for A in (ARC_PULL, ARC_HOLD):
        r0, r1 = A["r"]; rm = (r0 + r1) / 2; f = police("arialbd.ttf", A["haut"])
        for i, (a0, a1) in enumerate(A["parts"]):
            m, l, y0, y1 = cadre_arc(A, i); t = Toile(2 * l, y1 - y0); c = (0.0, -(y0 + y1) / 2); pt = lambda r, a: (c[0] + r * math.sin((m - a) * RAD), c[1] + r * math.cos((m - a) * RAD))
            sec = lambda ra, rb, ta, tb: [pt(rb, ta + (tb - ta) * k / 60) for k in range(61)] + [pt(ra, tb + (ta - tb) * k / 60) for k in range(61)]
            fin = A["parts"][-1][0]; deb = A["fleche"] or A["parts"][0][1]; e = .020; de = e / rm / RAD
            t.poly(sec(r0, r1, fin, A["limite"]), rouge); t.poly(sec(r0 + e, r1 - e, fin + de, A["limite"]), blanc); t.poly(sec(r0, r1, A["limite"], deb), rouge)
            if A["fleche"]:
                b = A["fleche"]; u = pt(1.0, b); v = (u[0] - c[0], u[1] - c[1]); w = (-v[1], v[0]); t.poly([(c[0] + v[0] * x * r1 + w[0] * y * r1, c[1] + v[1] * x * r1 + w[1] * y * r1) for x, y in ((.68, -.004), (1.0, -.004), (.860, .300))], rouge)
            t.en_arc(A["blanc"], f, blanc, c, rm, *A["a_blanc"], m); t.en_arc(A["rouge"], f, rouge, c, rm, *A["a_rouge"], m)
            k = Image.new("L", t.im.size, 0); ImageDraw.Draw(k).polygon([t.p(*v) for v in [c, pt(4.0, a0 - .02), pt(4.0, m), pt(4.0, a1 + .02)]], fill=255); t.im.putalpha(ImageChops.multiply(t.im.getchannel("A"), k)); t.garde("%s_%d" % (A["nom"], i + 1))

    # ---- PUSH, grave au bout avant du levier exterieur
    t = Toile(*TAILLES["pp_push"]); f = police("ARIALN.TTF", .235); W = [f.getlength(z) / q for z in "PUSH"]; x = -(sum(W) + .06) / 2
    for z, w in zip("PUSH", W): t.lettre(x + w / 2, 0, z, f, (52, 54, 58, 255), 0); x += w + .02
    t.garde("pp_push")

    # ---- TURN TO OPEN : fleche et lettres noires, sans fond (F-HAHF) ; trace releve sur la planche, puis reduit
    t = Toile(*TAILLES["pp_turn_to_open"]); k = .0080; P = lambda x, y: ((x - 1048.5) * k, -(y - 456) * k); c = P(867, 467); f = police("arial.ttf", .165)
    t.poly([P(*v) for v in ((997, 369), (1023, 364), (1035, 393), (1043, 426), (1048, 460), (1048, 487), (1040, 514), (1057, 514), (1013, 560), (1021, 499), (1031, 511), (1036, 486), (1037, 460), (1033, 431), (1024, 408), (1012, 388))], noir)
    W = [f.getlength(z) / q for z in "TURN TO OPEN"]; r = 221 * k; L = 60 * RAD * r; ch = (L - sum(W)) / 11; d = 0.0
    for z, w in zip("TURN TO OPEN", W):
        a = -27.0 + (d + w / 2) / r / RAD; d += w + ch
        if z != " ": t.lettre(c[0] + r * math.cos(a * RAD), c[1] + r * math.sin(a * RAD), z, f, noir, -90 - a)
    t.garde("pp_turn_to_open")

    # ---- pointe rouge sous l'arc HOLD TO UNLOCK, tournee vers le bouton
    l, h = TAILLES["pp_hold_pointe"]; t = Toile(l, h); t.poly([(-l / 2 + .012, h / 2 - .012), (l / 2 - .012, h / 2 - .012), (0, -h / 2 + .012)], rouge); t.garde("pp_hold_pointe")

    # ---- placard 1 : limites d'emploi (valeurs du manuel, section 2 ; textes abreges), traits et lettres noirs sur la plaque argentee
    l, h = TAILLES["pp_limites"]; t = Toile(l, h); encre = (22, 23, 27, 255); g, gb = police("arial.ttf", .072), police("arialbd.ttf", .078); L_ = lambda P, e: t.d.line([t.p(*v) for v in P], fill=encre, width=round(e * q), joint="curve")

    def cadre(x0, y0, x1, y1, r, e): X0, Y0 = t.p(x0, y1); X1, Y1 = t.p(x1, y0); t.d.rounded_rectangle([X0, Y0, X1, Y1], radius=r * q, outline=encre, width=round(e * q))
    def ecrit(x, y, s, f=g, cale="l"): t.d.text(t.p(x, y), s, font=f, fill=encre, anchor=cale + "m")

    def ligne(x0, x1, y, a, b):
        """intitule a gauche, valeur a droite, tirets entre les deux"""
        ecrit(x0, y, a); ecrit(x1, y, b, cale="r"); u, v = x0 + g.getlength(a) / q + .05, x1 - g.getlength(b) / q - .05
        while u + .05 < v: L_([(u, y - .034), (u + .05, y - .034)], .006); u += .075

    X_, Y_ = l / 2 - .03, h / 2 - .03; cadre(-X_, -Y_, X_, Y_, .20, .008); cadre(-X_ + .05, -Y_ + .05, X_ - .05, Y_ - .05, .16, .016)
    for sg, w, T_ in ((-1, 1.80, ("FLIGHT CONDITIONS :", "DAY AND NIGHT, VFR AND IFR")), (1, 1.80, ("ICING CONDITIONS ALLOWED",))):
        x0 = sg * (X_ - .05); x1 = sg * (X_ - .05 - w); a, b = min(x0, x1), max(x0, x1); cadre(a, Y_ - .37, b, Y_ - .05, .12, .013); [ecrit((a + b) / 2, Y_ - .21 + (.052 if len(T_) == 2 else 0) - .104 * k, s, cale="m") for k, s in enumerate(T_)]
    ecrit(0, Y_ - .15, "NORMAL CATEGORY AIRPLANE", gb, "m"); ecrit(0, Y_ - .275, "COMPLY WITH PLACARDS, MARKINGS AND HANDBOOK", cale="m")
    a, b = -X_ + .14, -1.32; y = Y_ - .47; d = .1125
    for k, (s, v) in enumerate((("INVERTED FLIGHT", "PROHIBITED"), ("ACROBATIC MANEUVERS", "PROHIBITED"), ("INTENTIONAL SPINS", "PROHIBITED"), ("MAX TAKEOFF WEIGHT", "3454 kg / 7615 lb"), ("MAX LANDING WEIGHT", "3225 kg / 7110 lb"), ("LOAD FACTOR, FLAPS UP, BELOW 2984 kg / 6579 lb", "- 1.5 to + 3.8 g"), ("LOAD FACTOR, FLAPS UP, ABOVE 2984 kg / 6579 lb", "- 1.5 to + 3.5 g"), ("LOAD FACTOR, FLAPS DOWN", "0 to + 2 g"))): ligne(a, b, y - k * d, s, v)
    a, b = 1.36, X_ - .14
    for k, (s, v) in enumerate((("MANEUVERING SPEED VA", "158 KIAS"), ("MAX OPERATING SPEED VMO", "266 KIAS"), ("MAX SPEED VFE, FLAPS TAKEOFF", "178 KIAS"), ("MAX SPEED VFE, FLAPS LANDING", "122 KIAS"), ("MAX SPEED GEAR EXTENDED VLE", "178 KIAS"), ("GEAR OPERATING VLO, UP", "150 KIAS"), ("GEAR OPERATING VLO, DOWN", "178 KIAS"))): ligne(a, b, y - (k + .5) * d, s, v)
    for x in (-1.20, 1.24): L_([(x, Y_ - .43), (x, -Y_ + .13)], .009)
    C = [(-.90, -.56), (-.90, -.13), (.62, .16), (.78, .16), (.84, -.56)]; L_(C + C[:2], .016)          # enveloppe masse et centrage
    ecrit(-.05, .115, "MTOW", cale="m"); ecrit(-.03, -.485, "MLW 3225 kg / 7110 lb", cale="m"); ecrit(-1.14, .085, "3354 kg / 7394 lb"); ecrit(-.92, -.022, "23.8 %"); ecrit(1.16, .325, "3454 kg / 7615 lb", cale="r"); ecrit(.56, .225, "34.4 %", cale="r"); ecrit(1.17, .165, "34.7 %", cale="r"); ecrit(-.90, -.64, "23.8 %"); ecrit(.84, -.64, "35.3 %", cale="r")
    t.poly([(-1.17, -.30), (-1.04, -.30), (-1.04, -.265), (-.94, -.34), (-1.04, -.415), (-1.04, -.38), (-1.17, -.38)], encre); t.garde("pp_limites")


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
