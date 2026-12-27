# -*- coding: utf-8 -*-
"""Etiquettes du module cabine_parois et des commandes de teinte des hublots. TAILLES (nom : largeur, hauteur en pouces) est lue par pieces_fus_cabine_parois.py ; dessine(dossier) ecrit un PNG par nom (Python et Pillow, hors de Blender).
Textes : plaquettes 11, 12, 27 et 31 du manuel PIM TBM 960 (section 2.9) ; signes de la commande de teinte releves sur F-HAHF et N960MR. Tout est redessine.
Coordonnees des dessins : pouces, origine au centre de l'etiquette, x dans le sens de lecture, y vers le haut."""
import os, math

E, PPP = 3, 300                                      # surechantillonnage ; points par pouce
HUBLOTS = ("f1", "f2", "f3", "r1", "r2", "r3", "r4")
TAILLES = dict({"teinte_" + h: (2.62, .68) for h in HUBLOTS}, oxygene_g=(2.30, .34), oxygene_d=(2.30, .34), poids_g=(3.10, 1.05), poids_d=(3.10, 1.05), defense_fumer=(1.18, 1.18), rangee=(5.10, .30))


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); POL = r"C:\Windows\Fonts"; noir, blanc = (22, 22, 24, 255), (236, 236, 232, 255); A, B, N = "arial.ttf", "arialbd.ttf", "ARIALNB.TTF"; N = N if os.path.exists(os.path.join(POL, N)) else B

    class Toile:
        def __init__(s, nom, k=1.0): s.nom, s.q = nom, PPP * E * k; s.k = k; s.l, s.h = TAILLES[nom]; s.im = Image.new("RGBA", (round(s.l * s.q), round(s.h * s.q)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)

        def p(s, x, y): return ((x + s.l / 2) * s.q, (s.h / 2 - y) * s.q)

        def pol(s, nom, pouces): f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * s.q * 1000 / (b[3] - b[1]))))

        def fumee(s, L, ep, coul):
            """trait lisse (Catmull-Rom) qui passe par tous les points"""
            Q = [L[0]] + L + [L[-1]]; s.trait([tuple(.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for u in [i / 12 for i in range(13)]], ep, coul)

        def rond(s, x, y, r, fond=None, coul=None, ep=0.0): a, b = s.p(x - r, y + r), s.p(x + r, y - r); s.d.ellipse((*a, *b), fill=fond, outline=coul, width=max(1, round(ep * s.q)) if coul else 0)

        def boite(s, x0, y0, x1, y1, r=0.0, coul=None, ep=0.0, fond=None): a, b = s.p(x0, y1), s.p(x1, y0); s.d.rounded_rectangle((*a, *b), r * s.q, outline=coul, width=max(1, round(ep * s.q)) if coul else 0, fill=fond)

        def trait(s, L, ep, coul): L = [s.p(*c) for c in L]; s.d.line(L, fill=coul, width=max(1, round(ep * s.q)), joint="curve"); r = ep * s.q / 2; [s.d.ellipse((x - r, y - r, x + r, y + r), fill=coul) for x, y in L]

        def texte(s, x, y, t, h, coul, f=A, lmax=None):
            """capitales centrees ; y au milieu de leur hauteur ; lmax : largeur a ne pas depasser"""
            fo = s.pol(f, h); w = fo.getlength(t) / s.q; h = h if not lmax or w <= lmax else h * lmax / w; fo = s.pol(f, h); b = fo.getbbox("H", anchor="ls"); X, Y = s.p(x, y); s.d.text((X, Y + (b[3] - b[1]) / 2), t, font=fo, fill=coul, anchor="ms")

        def arc(s, t, h, cx, cy, R, demi, coul, f=A):
            """capitales reparties sur +/- demi degres en haut d'un cercle de rayon R"""
            fo = s.pol(f, h); W = [fo.getlength(c) for c in t]; esp = max(0.0, (2 * math.radians(demi) * R * s.q - sum(W)) / (len(t) - 1)); a = math.pi / 2 + (sum(W) + esp * (len(t) - 1)) / 2 / (R * s.q); b = fo.getbbox("H", anchor="ls"); hc = b[3] - b[1]; k = int(fo.size * 1.6)
            for c, w in zip(t, W):
                m = a - w / 2 / (R * s.q); a -= (w + esp) / (R * s.q)
                if c == " ": continue
                g = Image.new("RGBA", (2 * k, 2 * k), coul[:3] + (0,)); ImageDraw.Draw(g).text((k, k + hc / 2), c, font=fo, fill=coul, anchor="ms"); g = g.rotate(math.degrees(m) - 90, Image.BICUBIC); X, Y = s.p(cx + R * math.cos(m), cy + R * math.sin(m)); s.im.alpha_composite(g, (max(0, round(X - k)), max(0, round(Y - k))))

        def garde(s, *noms): i = s.im.resize((round(s.l * PPP * s.k), round(s.h * PPP * s.k)), Image.LANCZOS); [i.save(os.path.join(dossier, n + ".png")) for n in noms or (s.nom,)]

    # ---- commande de teinte des hublots : cinq points dont celui du milieu en carre, moins et plus, un peu plus bas, et le pictogramme du reglage commun
    t = Toile("teinte_f1")
    for i in (-2, -1, 1, 2): t.rond(.318 * i, .20, .098, blanc)
    t.boite(-.115, .085, .115, .315, .03, fond=blanc)
    for x in (-1.09, 1.09): t.boite(x - .180, -.040, x + .180, .040, .03, fond=blanc)
    t.boite(1.05, -.180, 1.13, .180, .03, fond=blanc); t.boite(-.27, -.295, .27, -.005, .08, blanc, .030); t.boite(-.17, -.215, .17, -.085, .04, blanc, .022); t.garde(*("teinte_" + h for h in HUBLOTS))
    # ---- trappes des masques (27) : texte noir dans un cadre fin
    t = Toile("oxygene_g"); t.boite(-1.14, -.16, 1.14, .16, .03, noir, .015); t.texte(0, 0, "OXYGEN MASKS", .155, noir, B, 2.10); t.garde("oxygene_g", "oxygene_d")
    # ---- porte-casques (31) : texte courbe autour du disque de 80 mm, dont le centre est sous l'etiquette
    t = Toile("poids_g"); t.arc("MAX WEIGHT CAPACITY 1,6 kg - 3,5 lbs", .090, 0, -1.50, 1.92, 45, noir, B); t.garde("poids_g", "poids_d")
    # ---- interdiction de fumer (11), rond de 30 mm ; tablette rangee au decollage et a l'atterrissage (12)
    t = Toile("defense_fumer"); t.rond(0, 0, .58, (238, 238, 234, 255), noir, .016); t.boite(-.36, -.16, .16, -.03, 0, fond=noir); [t.boite(x, -.16, x + w, -.03, 0, fond=noir) for x, w in ((.20, .045), (.28, .05))]
    t.fumee([(.31, .02), (.31, .10), (.27, .16), (.19, .18), (.12, .21), (.09, .28)], .024, noir); t.fumee([(.24, .02), (.23, .07), (.17, .10), (.09, .12), (.02, .17), (-.03, .24), (-.04, .31), (.01, .37)], .024, noir); t.rond(0, 0, .575, None, noir, .055); q = .53 * math.sqrt(.5); t.trait([(-q, q), (q, -q)], .055, noir); t.garde()
    t = Toile("rangee"); t.boite(-2.53, -.135, 2.53, .135, .05, noir, .015); t.texte(0, 0, "TABLE MUST BE STOWED DURING TAKE-OFF AND LANDING", .115, noir, A, 4.85); t.garde()
