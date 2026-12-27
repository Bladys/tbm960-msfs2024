# -*- coding: utf-8 -*-
"""Etiquettes et marquages du module cabine_meubles. TAILLES (nom : largeur, hauteur en pouces) est lue par pieces_fus_cabine_meubles.py ; dessine(dossier) ecrit un PNG par nom, a 300 points par pouce (Python et Pillow, hors de Blender).
Ecran : page de confort decrite par le manuel PIM TBM 960, pages 7.10.9 a 7.10.11 (temperature, ventilateur AUTO ou OFF, acces a l'eclairage d'ambiance), mise en page mesuree sur la photo Daher du meme ecran ; plaquette n. 2 : section 2.9 ; cartes HomeSafe : place, disposition et couleurs d'apres F-HAHF, texte ecrit pour ce modele. Tout est redessine, aucune photo n'est recopiee.
Coordonnees des dessins : pouces, origine au centre, x dans le sens de lecture, y vers le haut."""
import os, math

PPP, E = 300, 3                                      # finesse des images, surechantillonnage
MM = 1 / 25.4
TAILLES = dict(meu_ecran=(112 * MM, 68 * MM), meu_push=(34 * MM, 34 * MM), meu_prises_1=(1.00, 2.30), meu_prises_2=(1.00, 2.30), meu_prises_3=(1.00, 2.30), meu_carte=(5.70, 3.35), meu_cent_kg=(3.36, 1.68), meu_filet=(3.00, 1.714))


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    os.makedirs(dossier, exist_ok=True); POL = r"C:\Windows\Fonts"; q = PPP * E
    noir, blanc, gris = (22, 22, 24, 255), (236, 236, 232, 255), (128, 130, 134, 255); A, B, N = "arial.ttf", "arialbd.ttf", "ARIALNB.TTF"; N = N if os.path.exists(os.path.join(POL, N)) else B; S = "segoeui.ttf"; S = S if os.path.exists(os.path.join(POL, S)) else A; SB = "seguisb.ttf"; SB = SB if os.path.exists(os.path.join(POL, SB)) else B; cache = {}

    def pol(nom, pouces):
        """police dont les capitales ont la hauteur demandee, en pouces"""
        k = (nom, round(pouces, 4))
        if k not in cache: f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); cache[k] = ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * q * 1000 / (b[3] - b[1]))))
        return cache[k]

    class Toile:
        def __init__(s, nom, fond=(0, 0, 0, 0), taille=None): s.nom = nom; s.l, s.h = taille or TAILLES[nom]; s.im = Image.new("RGBA", (round(s.l * q), round(s.h * q)), fond); s.d = ImageDraw.Draw(s.im)
        def p(s, x, y): return ((x + s.l / 2) * q, (s.h / 2 - y) * q)
        def poly(s, L, coul): s.d.polygon([s.p(*c) for c in L], fill=coul)
        def trait(s, L, ep, coul, ferme=False):
            L = [s.p(*c) for c in L]; L = L + [L[0]] if ferme else L; s.d.line(L, fill=coul, width=max(1, round(ep * q)), joint="curve"); r = ep * q / 2
            for x, y in L: s.d.ellipse((x - r, y - r, x + r, y + r), fill=coul)
        def rond(s, x, y, r, fond=None, coul=None, ep=0.0): a, b = s.p(x - r, y + r), s.p(x + r, y - r); s.d.ellipse((*a, *b), fill=fond, outline=coul, width=max(1, round(ep * q)) if coul else 0)
        def cadre(s, x0, y0, x1, y1, r=0.0, coul=None, ep=.02, fond=None): a, b = s.p(min(x0, x1), max(y0, y1)), s.p(max(x0, x1), min(y0, y1)); s.d.rounded_rectangle((*a, *b), r * q, outline=coul, width=max(1, round(ep * q)) if coul else 0, fill=fond)
        def larg(s, t, h, f): return pol(f, h).getlength(t) / q
        def texte(s, x, y, t, h, coul=noir, ancre="m", f=A, lmax=None):
            h = h if not lmax or s.larg(t, h, f) <= lmax else h * lmax / s.larg(t, h, f); fo = pol(f, h); b = fo.getbbox("H", anchor="ls"); X_, Y_ = s.p(x, y); X_ -= fo.getlength(t) * {"l": 0, "m": .5, "r": 1}[ancre]; s.d.text((X_, Y_ + (b[3] - b[1]) / 2), t, font=fo, fill=coul, anchor="ls")
        def arc(s, cx, cy, r, a0, a1, ep, coul):
            """coul : couleur, ou fonction de l'avancement 0..1"""
            n = max(2, int(abs(a1 - a0) / 2)); P = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            for i in range(n): u, v = math.radians(a0 + (a1 - a0) * i / n), math.radians(a0 + (a1 - a0) * (i + 1.25) / n); s.poly([(cx + (r + k * ep / 2) * math.cos(t), cy + (r + k * ep / 2) * math.sin(t)) for k, t in ((-1, u), (1, u), (1, v), (-1, v))], coul(i / (n - 1)) if callable(coul) else coul)
        def garde(s): l, h = TAILLES[s.nom]; s.im.crop((0, 0, s.im.width, round(s.im.height * min(1, h / s.h)))).resize((round(l * PPP), round(h * PPP)), Image.LANCZOS).save(os.path.join(dossier, s.nom + ".png"))          # une toile plus haute que l'etiquette est coupee par le bas

    mele = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
    # ---- ecran : page CABIN COMFORT, proportions relevees sur la photo Daher n. 15 : quatre segments (deux allumes), ventilateur, AUTO et OFF, arc bleu, violet, orange et son curseur, thermometre ; ampoule et chevron : page suivante, eclairage
    t = Toile("meu_ecran", (6, 14, 30, 255)); l, h = t.l / 2, t.h / 2; W, H = t.im.size; w = (240, 244, 248, 255); g_ = (30, 40, 56, 255)
    for j in range(H):
        y = 1 - 2 * j / H; c = mele((9, 13, 22), (15, 42, 78), min(1, max(0, (1 - y) / 1.55)) ** 1.6) if y > -.60 else mele((26, 84, 146), (52, 128, 196), min(1, (-.60 - y) / .40)); t.d.line([(0, j), (W, j)], fill=(*c, 255))
    for k in range(-26, 27): t.trait([(k * .085, -.60 * h), (k * .150, -h)], .003, (120, 184, 232, 110))
    for i in range(7): y = -h * (.60 + .40 * (i / 6) ** 1.6); t.trait([(-l, y), (l, y)], .003, (120, 184, 232, 110))
    t.texte(.06, 1.045, "CABIN COMFORT", .135, w, f=S); x, y = 1.76, 1.045          # ampoule : verre, culot, filet
    t.arc(x, y + .035, .075, -50, 230, .017, w); t.trait([(x - .048, y - .022), (x - .030, y - .062), (x + .030, y - .062), (x + .048, y - .022)], .017, w); t.trait([(x - .028, y - .092), (x + .028, y - .092)], .016, w); t.trait([(x + .135, y + .085), (x + .200, y), (x + .135, y - .085)], .020, w)
    cx, cy, R, e = -.895, .070, .665, .110
    for i, (a0, a1) in enumerate(((234, 172), (160, 92), (84, 24), (12, -53))):
        t.arc(cx, cy, R, a0, a1, e, w)
        if i > 1: d = 1.25; t.arc(cx, cy, R, a0 - d, a1 + d, e - .030, (13, 27, 48, 255))
    for i in range(4):                                                                                       # quatre pales rondes en trefle
        b = math.radians(90 * i + 20); m = (cx + .172 * math.cos(b), cy + .172 * math.sin(b)); t.rond(*m, .112, w); t.poly([(cx + .03 * math.cos(b - 1.5), cy + .03 * math.sin(b - 1.5)), (m[0] + .108 * math.cos(b - 1.9), m[1] + .108 * math.sin(b - 1.9)), m, (m[0] + .06 * math.cos(b + 2.4), m[1] + .06 * math.sin(b + 2.4)), (cx + .03 * math.cos(b + 1.5), cy + .03 * math.sin(b + 1.5))], w)
    t.rond(cx, cy, .050, g_); t.rond(cx, cy, .026, w)
    t.cadre(-1.545, -.815, -.955, -.565, .035, fond=w); t.texte(-1.25, -.690, "AUTO", .100, (20, 24, 32, 255), f=B); t.cadre(-.865, -.815, -.275, -.565, .035, coul=w, ep=.016); t.texte(-.57, -.690, "OFF", .092, w, f=SB)
    cx, cy, R = .985, .110, .640; P_ = ((0, (78, 196, 222)), (.30, (62, 126, 222)), (.55, (150, 84, 196)), (.72, (226, 104, 96)), (1, (240, 132, 44)))

    def teinte(u):
        for (a, A_), (b, B_) in zip(P_[:-1], P_[1:]):
            if u <= b: return (*mele(A_, B_, (u - a) / (b - a)), 255)
        return (*P_[-1][1], 255)
    t.arc(cx, cy, R, 236, -56, .066, teinte); u = math.radians(112); t.rond(cx + R * math.cos(u), cy + R * math.sin(u), .082, w)
    t.trait([(cx, cy + .30), (cx, cy - .16)], .128, w); t.rond(cx, cy - .225, .118, w); t.trait([(cx, cy + .30), (cx, cy - .16)], .092, g_); t.rond(cx, cy - .225, .098, g_); t.trait([(cx, cy + .16), (cx, cy - .20)], .042, w); t.rond(cx, cy - .225, .070, w)
    for i in range(6): y = cy + .27 - i * .066; t.trait([(cx + .105, y), (cx + (.150 if i % 2 else .172), y)], .013, w)
    t.garde()
    # ---- pastille du panneau de table
    t = Toile("meu_push"); r = t.l / 2; t.rond(0, 0, r * .97, (150, 141, 128, 255)); t.rond(0, 0, r * .90, (206, 198, 184, 255)); t.rond(0, 0, r * .78, coul=(120, 112, 100, 255), ep=.010); t.texte(0, 0, "PUSH", .150, (58, 54, 50, 255), f=B, lmax=.92); t.garde()
    # ---- platines des prises : casque, micro, USB
    for i in (1, 2, 3):
        t = Toile("meu_prises_%d" % i); c = (208, 210, 210, 255)
        t.trait([(-.36, .74), (-.36, .82), (-.33, .87), (-.27, .87), (-.24, .82), (-.24, .74)], .014, c); t.trait([(-.365, .745), (-.365, .78)], .034, c); t.trait([(-.235, .745), (-.235, .78)], .034, c)          # casque
        t.cadre(-.325, .20, -.275, .31, .025, fond=c); t.trait([(-.355, .25), (-.35, .19), (-.30, .165), (-.25, .19), (-.245, .25)], .011, c); t.trait([(-.30, .165), (-.30, .13)], .012, c); t.trait([(-.335, .125), (-.265, .125)], .012, c)          # micro
        t.trait([(-.42, -.14), (.42, -.14)], .006, (120, 122, 122, 255)); t.texte(-.36, -.55, "5V", .058, c, f=B); t.texte(.36, -.55, "2.1A", .046, c, f=N); t.texte(0, 1.06, "PHONE", .055, c, f=N); t.texte(0, -1.02, "USB", .058, c, f=N); t.garde()
    # ---- cartes de consignes : deux cartes blanches l'une derriere l'autre, titre dans un cartouche, bandeau vert, deux vignettes [M] F-HAHF 652 ; dessins et phrases ecrits pour ce modele
    t = Toile("meu_carte", taille=(5.70, 4.00)); l, h = t.l / 2, t.h / 2; vert, enc, fond, pale = (12, 122, 78, 255), (34, 38, 42, 255), (247, 248, 248, 255), (176, 186, 184, 255); cie = (128, 198, 232, 255)
    for x0, x1, titre in ((l - 1.30, l, None), (-l, l - .62, 1)):
        t.cadre(x0, -h, x1, h, .20, fond=fond, coul=(196, 200, 202, 255), ep=.010); a, b = x0 + .14, x1 - .13; y = h - .14; t.cadre(a, y - .60, b, y, .15, coul=enc, ep=.016)
        for k in (0, 1): t.trait([(a + .06, y - .72 - .13 * k), (b - (.10 if k else .04), y - .72 - .13 * k)], .030, (150, 154, 158, 255)) if not titre else t.texte(a + .06, y - .72 - .13 * k, ("If the pilot is unable to fly the aircraft, any passenger can use HomeSafe:", "it chooses an airport, talks to air traffic control and lands without help.")[k], .062, enc, "l", A, b - a - .12)
        t.cadre(a, -h + .15, b, y - .98, .06, coul=vert, ep=.022); t.cadre(a, y - 1.24, b, y - .98, .06, fond=vert); t.cadre(a, y - 1.24, b, y - 1.12, 0, fond=vert)
        if not titre: t.texte(b - .30, y - .30, "2/2", .17, enc, f=B); continue
        x = a + .20; y_ = y - .30; t.texte(x, y_, "H", .20, enc, "l", B); x += .20; t.poly([(x - .01, y_ - .01), (x + .13, y_ + .13), (x + .27, y_ - .01)], enc); t.cadre(x + .035, y_ - .10, x + .225, y_ + .02, 0, fond=enc); t.cadre(x + .10, y_ - .10, x + .16, y_ - .02, 0, fond=fond); x += .29; t.texte(x, y_, "ME", .20, enc, "l", B); x += t.larg("ME", .20, B) + .02; t.texte(x, y_, "SAFE", .20, pale, "l", B); t.texte(b - .14, y_, "INSTRUCTIONS 1/2", .155, enc, "r", B)
        t.texte(a + .10, y - 1.11, "1. Activate the HomeSafe push-button", .110, (250, 252, 250, 255), "l", SB); t.texte(a + .12, y - 1.36, "Lift the guard on the ceiling panel, then push the button until the light comes on.", .060, enc, "l", A, b - a - .24)
        u, v = a + .42, y - 1.50; t.cadre(u, v - 1.05, u + 1.45, v, .10, fond=(232, 240, 236, 255), coul=(150, 160, 158, 255), ep=.012)          # vignette 1 : le bandeau du plafond et son bouton
        for k in range(2): t.cadre(u + .20 + k * .27, v - .42, u + .42 + k * .27, v - .22, .05, fond=enc)
        t.trait([(u + .12, v - .58), (u + 1.33, v - .50)], .020, enc); t.rond(u + 1.08, v - .30, .12, (236, 118, 36, 255), enc, .014); t.trait([(u + .48, v - .95), (u + .48, v - .62)], .050, vert); t.poly([(u + .36, v - .68), (u + .48, v - .52), (u + .60, v - .68)], vert)
        u = b - 1.95; t.cadre(u, v - 1.05, u + 1.45, v, .10, fond=cie, coul=(120, 160, 180, 255), ep=.012); t.poly([(u + .02, v - 1.00), (u + .02, v - .72), (u + .30, v - .60), (u + .55, v - .74), (u + .85, v - .56), (u + 1.10, v - .70), (u + 1.43, v - .62), (u + 1.43, v - 1.00)], (52, 78, 92, 255))          # vignette 2 : l'avion descend vers la piste
        t.cadre(a, -h + .72, b, -h + .98, 0, fond=vert); t.texte(a + .10, -h + .85, "2. Sit down and fasten your seat belt", .110, (250, 252, 250, 255), "l", SB); t.texte(a + .12, -h + .52, "After landing, wait until the propeller has stopped, then open the cabin door.", .060, enc, "l", A, b - a - .24)
        for k, L_ in ((1, ((-.26, .10), (.20, -.10))), (1, ((-.02, .15), (-.05, -.10))), (1, ((-.25, .19), (-.24, .08)))): t.trait([(u + .72 + p, v - .32 + r) for p, r in L_], .052, (28, 58, 104, 255))
    m = Image.new("L", t.im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *t.im.size), .20 * q, fill=255); t.im.putalpha(m); t.garde()
    # ---- plaquette n. 2 : cloison de la soute
    t = Toile("meu_cent_kg"); s_ = .84; T_ = lambda x, y, u, h, **k: t.texte(x * s_, y * s_, u, h * s_, noir, **dict(k, lmax=k["lmax"] * s_)); t.cadre(-1.96 * s_, -.96 * s_, 1.96 * s_, .96 * s_, .14 * s_, noir, .022, blanc); T_(-1.77, .70, "100 kg - 220 lbs MAXIMUM", .235, ancre="l", f=N, lmax=3.55)
    for y, u in ((.37, "IT IS THE PILOT'S RESPONSIBILITY TO"), (.165, "CHECK THAT ALL THE BAGGAGE IS"), (-.04, "PROPERLY SECURED"), (-.42, "FOR LOADING INSTRUCTIONS SEE"), (-.625, "\"WEIGHT AND BALANCE DATA\" IN"), (-.83, "PILOT'S OPERATING HANDBOOK")): T_(-1.73, y, u, .135, ancre="l", f=A, lmax=3.4)
    t.garde()
    # ---- limites du petit filet, panneau bas droit (section 2.9 du manuel) : schema des deux charges, repris de la 0.7.0
    t = Toile("meu_filet"); k = .857; Z = lambda L: [(x * k, y * k) for x, y in L]; tr = lambda L, e: t.trait(Z(L), e * k, noir); tx = lambda x, y, u, h, f=B, a="m", m=None: t.texte(x * k, y * k, u, h * k, noir, ancre=a, f=f, lmax=m * k if m else None)
    t.cadre(-1.73 * k, -.98 * k, 1.73 * k, .98 * k, 0, noir, .016, blanc); tx(-1.35, .82, "LOADING LIMITS FOR", .115, A, "l", 1.36); tx(.13, .82, "SMALL CARGO NET", .115, B, "l", 1.30); tr([(.13, .73), (1.43, .73)], .012)
    tr([(-.73, .70), (.35, .68), (.85, .64), (.92, .37), (1.05, .25), (1.05, -.31), (.35, -.31), (.35, -.48), (-.75, -.48)], .014); tr([(.35, .68), (.35, -.31)], .014); tr([(-.55, -.48), (-.55, .20), (.13, .20), (.13, -.48)], .030)
    for x in (-.62, -.02): t.cadre(x * k, .25 * k, (x + .27) * k, .55 * k, .06, noir, .010)
    tx(-.21, -.10, "80 Kg", .125); tx(-.21, -.27, "(176 Lbs)", .075, A); tx(.68, .23, "100 Kg", .125); tx(.68, .07, "(220 Lbs)", .075, A); tx(-1.16, .12, "FWD", .105, A); tr([(-1.02, .02), (-1.34, .02)], .012); t.poly(Z([(-1.44, .02), (-1.34, .065), (-1.34, -.025)]), noir)
    for y, u in ((-.58, "IT IS THE PILOT'S RESPONSIBILITY TO CHECK"), (-.675, "THAT ALL THE CARGO IS PROPERLY SECURED"), (-.81, "FOR LOADING INSTRUCTIONS REFER TO WEIGHT AND BALANCE"), (-.905, "SECTION OF PILOT'S OPERATING HANDBOOK")): tx(0, y, u, .062, A, "m", 2.6)
    tr([(-1.1, -.742), (1.1, -.742)], .008); t.garde()


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
