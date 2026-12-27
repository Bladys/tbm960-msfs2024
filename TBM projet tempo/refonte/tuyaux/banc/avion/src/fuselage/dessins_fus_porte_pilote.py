# -*- coding: utf-8 -*-
"""Etiquettes de la porte pilote : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes et dessins : placards 1, 19, 20, 23 et 24 du manuel PIM TBM 960 (section 2.9), redessines et abreges ; places et tailles mesurees sur les photos (voir pieces_fus_porte_pilote.py, qui lit aussi les cotes ci-dessous)."""
import os, math

PPP, E, RAD = 300, 4, math.pi / 180
PLI = (1.16, .62, .065)                                                                 # placard 1, plie sur l'arete de l'appui : largeur de chaque cote du pli, marge au bord
TAILLES = dict(pp_push=(.86, .34), pp_turn_to_open=(.90, 1.84), pp_limites_h=(9.26, PLI[0] - PLI[2] - .005), pp_limites_b=(9.26, PLI[1] - PLI[2] - .005), pp_tamis=(1.846, 1.846))
# arcs de l'interieur, dans le plan (a, y), angles en degres : 0 vers le nez, 90 vers le haut ; c centre, r rayons, t bouts, limite rouge et blanc, fleche : angle de sa base, pointe : ses rayons et sa longueur ; haut : direction du haut de l'image, boite : ses bords (x0, x1, y0, y1) comptes depuis le centre. Formes de la planche 088 (placard 23), echelle et places relevees sur n330kt_ml_pil et t980_pilote_z
ARC_PULL = dict(nom="pp_pull_turn", c=(-127.82, 6.99), r=(1.60, 2.19), t=(17.5, 107.5), haut=78.0, boite=(-1.54, 1.92, .775, 2.20), limite=72.5, fleche=107.5, pointe=(1.53, 2.295, 1.895, .68), blanc="PULL", rouge="& TURN", a_blanc=(105.9, 75.5), a_rouge=(70.6, 23.8), lettre=.295)
ARC_HOLD = dict(nom="pp_hold_to_unlock", c=(-124.80, 6.10), r=(1.10, 1.66), t=(-7.5, 172.5), haut=82.5, boite=(-1.675, 1.675, -.015, 1.675), limite=110.5, fleche=None, blanc="HOLD", rouge="TO UNLOCK", a_blanc=(165.3, 113.0), a_rouge=(103.2, 1.4), lettre=.30)


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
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

    # ---- arcs PULL & TURN et HOLD TO UNLOCK
    for A in (ARC_PULL, ARC_HOLD):
        r0, r1 = A["r"]; rm = (r0 + r1) / 2; f = police("arialbd.ttf", A["lettre"]); x0, x1, y0, y1 = A["boite"]; t = Toile(x1 - x0, y1 - y0); c = (-(x0 + x1) / 2, -(y0 + y1) / 2); m = A["haut"]; pt = lambda r, a: (c[0] + r * math.sin((m - a) * RAD), c[1] + r * math.cos((m - a) * RAD))
        sec = lambda ra, rb, ta, tb: [pt(rb, ta + (tb - ta) * k / 90) for k in range(91)] + [pt(ra, tb + (ta - tb) * k / 90) for k in range(91)]
        fin, deb = A["t"]; e = .020; de = e / rm / RAD; t.poly(sec(r0, r1, fin, A["limite"]), rouge); t.poly(sec(r0 + e, r1 - e, fin + de, A["limite"]), blanc); t.poly(sec(r0, r1, A["limite"], deb), rouge)
        if A["fleche"]:          # pointe droite, plus large que la bande des deux cotes
            u = pt(1.0, A["fleche"]); v = (u[0] - c[0], u[1] - c[1]); w = (-v[1], v[0]); a0, a1, am, lp = A["pointe"]; t.poly([(c[0] + v[0] * x + w[0] * y, c[1] + v[1] * x + w[1] * y) for x, y in ((a0, -.004), (a1, -.004), (am, lp))], rouge)
        else: t.poly([pt(r0 + .01, 73.5 + 35.4 * k / 30) for k in range(31)] + [pt(1.03, 106.65 - 30.55 * k / 30) for k in range(31)], rouge)          # base du triangle rouge, dont le reste est sur la cuvette du bouton ; ses bouts prolongent les flancs du triangle
        t.en_arc(A["blanc"], f, blanc, c, rm, *A["a_blanc"], m); t.en_arc(A["rouge"], f, rouge, c, rm, *A["a_rouge"], m); t.garde(A["nom"])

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

    # ---- tamis noir des deux anneaux du raccord d'air : toile de fils croises, bord plein
    l, h = TAILLES["pp_tamis"]; t = Toile(l, h); a, b = t.p(-l / 2, h / 2), t.p(l / 2, -h / 2); t.d.ellipse([*a, *b], fill=(13, 13, 14, 255)); fil = Image.new("RGBA", t.im.size, vide); fd = ImageDraw.Draw(fil); pas, e = .072, .026
    for k in range(-40, 41):
        for sg, c in ((1, (70, 70, 72, 255)), (-1, (92, 92, 94, 255))): fd.line([t.p(k * pas * 1.4142 - sg * 2, -2), t.p(k * pas * 1.4142 + sg * 2, 2)], fill=c, width=round(e * q))
    m = Image.new("L", t.im.size, 0); r = .895; ImageDraw.Draw(m).ellipse([*t.p(-r, r), *t.p(r, -r)], fill=255); t.im.paste(fil, (0, 0), Image.composite(fil.getchannel("A"), Image.new("L", t.im.size, 0), m)); t.garde("pp_tamis"); t.garde("pp_tamis_cadre")

    # ---- placard 1 : limites d'emploi (valeurs du manuel, section 2 ; textes abreges), traits et lettres noirs sur la plaque argentee
    l, h = TAILLES["pp_limites_h"][0], PLI[0] + PLI[1] - 2 * PLI[2] - .01; t = Toile(l, h); encre = (22, 23, 27, 255); g, gb = police("arial.ttf", .072), police("arialbd.ttf", .078); L_ = lambda P, e: t.d.line([t.p(*v) for v in P], fill=encre, width=round(e * q), joint="curve")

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
    a, b = -X_ + .14, -1.32; y = Y_ - .47; d = .118
    for k, (s, v) in enumerate((("INVERTED FLIGHT", "PROHIBITED"), ("ACROBATIC MANEUVERS", "PROHIBITED"), ("INTENTIONAL SPINS", "PROHIBITED"), ("MAX TAKEOFF WEIGHT", "3454 kg / 7615 lb"), ("MAX LANDING WEIGHT", "3225 kg / 7110 lb"), ("LOAD FACTOR, FLAPS UP, BELOW 2984 kg / 6579 lb", "- 1.5 to + 3.8 g"), ("LOAD FACTOR, FLAPS UP, ABOVE 2984 kg / 6579 lb", "- 1.5 to + 3.5 g"), ("LOAD FACTOR, FLAPS DOWN", "0 to + 2 g"))): ligne(a, b, y - k * d, s, v)
    a, b = 1.36, X_ - .14
    for k, (s, v) in enumerate((("MANEUVERING SPEED VA", "158 KIAS"), ("MAX OPERATING SPEED VMO", "266 KIAS"), ("MAX SPEED VFE, FLAPS TAKEOFF", "178 KIAS"), ("MAX SPEED VFE, FLAPS LANDING", "122 KIAS"), ("MAX SPEED GEAR EXTENDED VLE", "178 KIAS"), ("GEAR OPERATING VLO, UP", "150 KIAS"), ("GEAR OPERATING VLO, DOWN", "178 KIAS"))): ligne(a, b, y - (k + .5) * d, s, v)
    for x in (-1.20, 1.24): L_([(x, Y_ - .43), (x, -Y_ + .13)], .009); c_ = h / 2 - .77          # cotes du dessin au milieu : donnees pour une hauteur de 1,54 in
    C = [(-.90, -.56 - c_), (-.90, -.13 + c_ / 2), (.62, .16 + c_), (.78, .16 + c_), (.84, -.56 - c_)]; L_(C + C[:2], .016)          # enveloppe masse et centrage
    ecrit(-.05, .115 + c_ * .8, "MTOW", cale="m"); ecrit(-.03, -.485 - c_, "MLW 3225 kg / 7110 lb", cale="m"); ecrit(-1.14, .085 + c_ / 2, "3354 kg / 7394 lb"); ecrit(-.92, -.022 + c_ / 2, "23.8 %"); ecrit(1.16, .325 + c_, "3454 kg / 7615 lb", cale="r"); ecrit(.56, .225 + c_, "34.4 %", cale="r"); ecrit(1.17, .165 + c_, "34.7 %", cale="r"); ecrit(-.90, -.64 - c_, "23.8 %"); ecrit(.84, -.64 - c_, "35.3 %", cale="r")
    t.poly([(-1.17, -.30), (-1.04, -.30), (-1.04, -.265), (-.94, -.34), (-1.04, -.415), (-1.04, -.38), (-1.17, -.38)], encre); 
    for n, y0 in (("pp_limites_h", 0.0), ("pp_limites_b", TAILLES["pp_limites_h"][1])):          # une image de chaque cote du pli
        l, h = TAILLES[n]; u = Toile(l, h); u.im.paste(t.im, (0, -round(y0 * q))); u.garde(n)


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
