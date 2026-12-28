# -*- coding: utf-8 -*-
"""Etiquettes de la porte pilote : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Textes et dessins : placards 1, 19, 20, 23 et 24 du manuel PIM TBM 960 (section 2.9), redessines et abreges ; places et tailles mesurees sur les photos (voir pieces_fus_porte_pilote.py, qui lit aussi les cotes ci-dessous)."""
import os, math

PPP, E, RAD = 300, 4, math.pi / 180
PLI = (1.16, .62, .065)                                                                 # placard 1, plie sur l'arete de l'appui : largeur de chaque cote du pli, marge au bord
TAILLES = dict(pp_push=(.86, .34), pp_turn_to_open=(.90, 1.84), pp_limites_h=(9.26, PLI[0] - PLI[2] - .005), pp_limites_b=(9.26, PLI[1] - PLI[2] - .005), pp_tamis=(1.80, 1.80), pp_consignes=(7.32, 1.02))
# arcs de l'interieur, dans le plan (a, y), angles en degres : 0 vers le nez, 90 vers le haut ; c centre, r rayons, t bouts, limite rouge et blanc, fleche : angle de sa base, pointe : ses rayons et sa longueur ; haut : direction du haut de l'image, boite : ses bords (x0, x1, y0, y1) comptes depuis le centre. Formes de la planche 088 (placard 23), echelle et places relevees sur n330kt_ml_pil et t980_pilote_z
# PULL & TURN est descendu et recule de 13 mm (25/12) : a sa place relevee, le bord de la garniture claire en cachait la moitie depuis le siege
ARC_PULL = dict(nom="pp_pull_turn", c=(-128.32, 6.46), r=(1.60, 2.19), t=(17.5, 107.5), haut=78.0, boite=(-1.54, 1.92, .775, 2.20), limite=72.5, fleche=107.5, pointe=(1.53, 2.295, 1.895, .68), blanc="PULL", rouge="& TURN", a_blanc=(105.9, 75.5), a_rouge=(70.6, 23.8), lettre=.270)
ARC_HOLD = dict(nom="pp_hold_to_unlock", c=(-124.80, 5.97), r=(1.09, 1.57), t=(-13.0, 156.5), haut=77.0, boite=(-1.59, 1.59, -.24, 1.585), limite=105.0, fleche=None, blanc="HOLD", rouge="TO UNLOCK", a_blanc=(151.0, 108.5), a_rouge=(97.7, -4.1), lettre=.248)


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
        elif A.get("bec"): t.poly([pt(r0 + .012, 94.7 - 18.0 * k / 30) for k in range(31)] + [pt(.955, 85.7)], rouge)          # pointe rouge a plat sur la garniture, entre l'arc et la cuvette du bouton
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
    m = Image.new("L", t.im.size, 0); r = .868; ImageDraw.Draw(m).ellipse([*t.p(-r, r), *t.p(r, -r)], fill=255); t.im.paste(fil, (0, 0), Image.composite(fil.getchannel("A"), Image.new("L", t.im.size, 0), m)); t.garde("pp_tamis"); t.garde("pp_tamis_cadre")

    # ---- placard 1 : limites d'emploi (valeurs du manuel, section 2 ; textes abreges), lettres claires et grasses sur plaque gris tres fonce : moins de lignes, plus grandes, pour rester lisibles depuis le siege
    l, h = TAILLES["pp_limites_h"][0], PLI[0] + PLI[1] - 2 * PLI[2] - .01; t = Toile(l, h); encre = (226, 226, 220, 255); g, gb = police("arialbd.ttf", .098), police("arialbd.ttf", .118); L_ = lambda P, e: t.d.line([t.p(*v) for v in P], fill=encre, width=round(e * q), joint="curve")

    def cadre(x0, y0, x1, y1, r, e): X0, Y0 = t.p(x0, y1); X1, Y1 = t.p(x1, y0); t.d.rounded_rectangle([X0, Y0, X1, Y1], radius=r * q, outline=encre, width=round(e * q))
    def ecrit(x, y, s, f=g, cale="l"): t.d.text(t.p(x, y), s, font=f, fill=encre, anchor=cale + "m")

    X_, Y_ = l / 2 - .05, h / 2 - .05; cadre(-X_, -Y_, X_, Y_, .16, .018); ecrit(0, Y_ - .135, "NORMAL CATEGORY AIRPLANE  -  DAY AND NIGHT VFR AND IFR  -  ICING CONDITIONS ALLOWED", gb, "m"); L_([(-X_ + .12, Y_ - .245), (X_ - .12, Y_ - .245)], .015)
    y, d, xm = Y_ - .335, .1455, PLI[0] - PLI[2]; ym = h / 2 - xm; gp = police("arialbd.ttf", .090)          # ym : le pli de la plaque ; aucune ligne ne tombe dessus
    # disposition de la vraie plaque [manuel TBM 960, page 2.9.1] : limites a gauche, graphique de centrage au milieu, vitesses a droite
    for x0, x1, T_ in ((-X_ + .16, -1.62, (("ACROBATICS AND SPINS", "PROHIBITED"), ("MAX TAKEOFF WEIGHT", "7615 lb"), ("MAX LANDING WEIGHT", "7110 lb"), ("FLAPS UP, BELOW 6579 lb", "-1.5 / +3.8 g"), ("FLAPS UP, ABOVE 6579 lb", "-1.5 / +3.5 g"), ("FLAPS DOWN", "0 / +2 g"))),
                       (1.62, X_ - .16, (("MANEUVERING SPEED VA", "158 KIAS"), ("MAX OPERATING SPEED VMO", "266 KIAS"), ("VFE TAKEOFF", "178 KIAS"), ("VFE LANDING", "122 KIAS"), ("VLE GEAR EXTENDED", "178 KIAS"), ("VLO UP / DOWN", "150 / 178 KIAS")))):
        k = 0
        for s_, v in T_:
            z = y - k * d
            if abs(z - ym) < .075: k += (z - ym + .080) / d; z = y - k * d
            ecrit(x0, z, s_, gp); ecrit(x1, z, v, gp, "r"); k += 1
    for x in (-1.52, 1.52): L_([(x, Y_ - .29), (x, -Y_ + .08)], .015)
    gx = lambda c: -.95 + (c - 23.8) / (35.3 - 23.8) * 1.9; gy = lambda m: ym - .115 + (m - 7110) / (7615 - 7110) * .56          # % de corde, livres : les sept nombres sont ceux de la plaque
    L_([(gx(23.8), gy(7110)), (gx(23.8), gy(7394)), (gx(34.4), gy(7615)), (gx(34.7), gy(7615)), (gx(35.3), gy(7110)), (gx(23.8), gy(7110))], .016)
    pt = police("arialbd.ttf", .078); ecrit(gx(23.8) - .05, gy(7394) + .10, "7394 lb", pt, "m"); ecrit(gx(34.5), gy(7615) + .07, "7615 lb  34.4 %  34.7 %", pt, "m"); ecrit(gx(29.8), (gy(7520) + gy(7110)) / 2, "MTOW", pt, "m"); ecrit(0, -Y_ + .30, "MLW 7110 lb", pt, "m"); ecrit(gx(23.8), -Y_ + .30, "23.8 %", pt, "m"); ecrit(gx(35.3), -Y_ + .30, "35.3 %", pt, "m")
    for n, y0 in (("pp_limites_h", 0.0), ("pp_limites_b", TAILLES["pp_limites_h"][1])):          # une image de chaque cote du pli
        l, h = TAILLES[n]; u = Toile(l, h); u.im.paste(t.im, (0, -round(y0 * q))); u.garde(n)

    # ---- deux plaquettes a bouts ronds sur la moitie arriere de la bande [O N1253C, video, images 03 et 21 ; deux lignes aussi sur N964BL]. Lu : tout, sauf le mot TOOLS de la seconde ligne (illisible : suppose d'apres sa largeur, controle/mot_largeur.py) ; absentes du manuel
    l, h = TAILLES["pp_consignes"]; t = Toile(l, h)
    for y_, s_, part in ((.26, "USE OF PHONE BY PIC PROHIBITED DURING ALL AIRCRAFT OPERATIONS", .68), (-.26, "USE OF TOOLS BY PIC PROHIBITED IN FLIGHT BELOW 10,000 FEET", .53)):
        cadre(-l / 2 + .03, y_ - .22, l / 2 - .03, y_ + .22, .22, .014); f = police("arialbd.ttf", .10); f = police("arialbd.ttf", .10 * part * l * q / f.getlength(s_)); ecrit(0, y_, s_, f, "m")
    t.garde("pp_consignes")


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
